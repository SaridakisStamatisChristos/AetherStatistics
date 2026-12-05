import itertools

import numpy as np
from pydantic import Field
from scipy import stats
from statsmodels.regression.linear_model import OLS

from ..errors import require
from .common import Confidence, outcome, probability_value, warning


class OLSOptions(Confidence):
    intercept: bool = True
    references: dict[str, str] = Field(default_factory=dict)
    interactions: list[list[str]] = Field(default_factory=list, max_length=32)
    predictions: list[dict] = Field(default_factory=list, max_length=10000)


def design(rows, columns, p, coding=None):
    names = [c.id for c in columns]
    require(set(p.references) <= set(names), "Reference for unknown predictor")
    coding = {} if coding is None else coding
    arrays, labels = [], []
    blocks = {}
    for j, col in enumerate(columns):
        if col.type == "category":
            ref = p.references.get(col.id, col.reference)
            require(ref in col.levels, "Explicit categorical reference required", field=col.id)
            levels = [v for v in col.levels if v != ref]
            block = [(f"{col.id}[{v}]", np.array([r[j] == v for r in rows], dtype=float)) for v in levels]
            require(all(r[j] in col.levels for r in rows), "Unknown prediction category", field=col.id)
            coding[col.id] = {"levels": col.levels, "reference": ref}
        else:
            require(col.type in {"float64", "int64"}, "Predictor must be numeric or explicit category")
            require(all(not (type(r[j]) is int and abs(r[j]) > 2**53) for r in rows),
                    "Large integer would lose scientific precision")
            block = [(col.id, np.array([r[j] for r in rows], dtype=float))]
        blocks[col.id] = block
        for label, a in block:
            labels.append(label)
            arrays.append(a)
    for term in p.interactions:
        require(len(term) >= 2 and len(set(term)) == len(term) and all(t in names for t in term),
                "Invalid structured interaction")
        for combination in itertools.product(*(blocks[t] for t in term)):
            labels.append(":".join(x[0] for x in combination))
            arrays.append(np.prod([x[1] for x in combination], axis=0))
    if p.intercept:
        labels.insert(0, "intercept")
        arrays.insert(0, np.ones(len(rows)))
    require(arrays and len(set(labels)) == len(labels), "Empty or duplicate design terms")
    x = np.column_stack(arrays)
    require(np.isfinite(x).all(), "Nonfinite design")
    return x, labels, coding


def ols(data, p, seed):
    columns = data["predictor_columns"]
    n_input=len(data["response"])
    encoded=sum(max(1,len(c.levels)-1) if c.type=="category" else 1 for c in columns)+int(p.intercept)
    interaction_width=0
    by_name={c.id:c for c in columns}
    for term in p.interactions:
        require(all(name in by_name for name in term), "Unknown interaction predictor")
        interaction_width += int(np.prod([max(1,len(by_name[name].levels)-1) if by_name[name].type=='category' else 1 for name in term],dtype=object))
    require(encoded+interaction_width<=128 and n_input*(encoded+interaction_width)*64 <=512*1024**2,
            "Encoded OLS design budget exceeded", "RESOURCE_LIMIT")
    x, labels, coding = design(data["predictor_rows"], columns, p)
    y = np.asarray(data["response"], dtype=np.float64)
    n, k = x.shape
    require(n > k and n <= 1_000_000 and k <= 128, "OLS requires n>p and bounded design")
    singular = np.linalg.svd(x, compute_uv=False)
    tol = max(n, k)*np.finfo(float).eps*singular[0]
    rank = int(np.sum(singular > tol))
    require(rank == k, "Rank deficient design", "RANK_DEFICIENT")
    condition = float(singular[0]/singular[-1])
    model = OLS(y, x, hasconst=p.intercept).fit()
    require(np.isfinite(model.params).all() and np.isfinite(model.cov_params()).all(),
            "Nonfinite fit or covariance", "NUMERICAL_FAILURE")
    sse = float(np.dot(model.resid, model.resid))
    # Relative residual tolerance: response units must not determine fit status.
    response_scale = float(np.max(np.abs(y)))
    perfect = response_scale == 0 or (
        np.linalg.norm(model.resid / response_scale)
        <= np.finfo(float).eps * np.sqrt(100 * n) * np.linalg.norm(y / response_scale)
    )
    require(np.isfinite(sse) and (perfect or sse > 0),
            "Residual sum of squares outside supported floating range", "NUMERICAL_FAILURE")
    variance = sse/(n-k)
    influence = model.get_influence()
    diag = []
    if condition > 1e8:
        diag.append(warning("ILL_CONDITIONED", "Design condition exceeds 1e8; inference may be unstable.", condition=condition))
    if perfect:
        diag.append(warning("PERFECT_FIT", "Residual variance is numerically zero; inferential intervals unavailable."))
    constant = np.ptp(y) == 0
    if constant:
        diag.append(warning("CONSTANT_RESPONSE", "R-squared is undefined for constant response."))
    ci = model.conf_int(alpha=1-p.confidence)
    predictions = []
    if p.predictions:
        names = [c.id for c in columns]
        require(all(set(r) == set(names) for r in p.predictions), "Prediction columns must match fitted predictors")
        rows = [[r[name] for name in names] for r in p.predictions]
        for row in rows:
            require(all(col.type == "category" or
                        (type(row[j]) in {int, float} and np.isfinite(float(row[j])))
                        for j, col in enumerate(columns)),
                    "Prediction requires finite typed numeric values")
        xp, plabels, _ = design(rows, columns, p, coding)
        require(labels == plabels, "Prediction coding changed")
        pred = model.get_prediction(xp).summary_frame(alpha=1-p.confidence)
        numeric_bounds = {}
        for j, col in enumerate(columns):
            if col.type != "category":
                training = [r[j] for r in data["predictor_rows"]]
                numeric_bounds[j] = (min(training), max(training))
        for i, row in enumerate(rows):
            extrapolation = any(row[j] < lo or row[j] > hi for j, (lo, hi) in numeric_bounds.items())
            if extrapolation:
                diag.append(warning("EXTRAPOLATION", "Prediction outside numeric training range.", prediction=i))
            predictions.append({"input": p.predictions[i], "mean": float(pred.iloc[i]["mean"]),
                                "mean_interval": {"kind": "confidence", "level": p.confidence,
                                                  "bounds": [float(pred.iloc[i]["mean_ci_lower"]), float(pred.iloc[i]["mean_ci_upper"])]} if not perfect else None,
                                "observation_interval": {"kind": "prediction", "level": p.confidence,
                                                         "bounds": [float(pred.iloc[i]["obs_ci_lower"]), float(pred.iloc[i]["obs_ci_upper"])]} if not perfect else None,
                                "extrapolation": extrapolation})
    qq = stats.norm.ppf((np.arange(n)+.5)/n)
    values = {"design_columns": labels, "coding": coding, "rank": rank, "rank_tolerance": tol,
              "condition": condition, "coefficients": [{"term": name, "estimate": float(b),
                 "interval": {"kind": "confidence", "level": p.confidence, "bounds": list(bounds)} if not perfect else None}
                 for name, b, bounds in zip(labels, model.params, ci)],
              "covariance": model.cov_params(), "sse": sse, "df": n-k, "residual_variance": variance,
              "r_squared": float(model.rsquared) if not constant else float("nan"),
              "adjusted_r_squared": float(model.rsquared_adj) if not constant else float("nan"),
              "fitted": model.fittedvalues, "residuals": model.resid,
              "row_ids": data["row_ids"], "leverage": influence.hat_matrix_diag,
              "cooks_distance": influence.cooks_distance[0] if not perfect else np.full(n, np.nan),
              "standardized_residuals": influence.resid_studentized_internal if not perfect else np.full(n, np.nan),
              "qq_theoretical": qq, "qq_observed": np.sort(model.resid), "predictions": predictions,
              "prediction_assumptions": "Independent homoscedastic normal errors; new observations on response scale."}
    values["response"] = y
    for i,coefficient in enumerate(values['coefficients']):
        coefficient['standard_error']=float(model.bse[i]) if not perfect else None
        coefficient['statistic']=float(model.tvalues[i]) if not perfect else None
        coefficient['p']=probability_value(model.pvalues[i],positive=True) if not perfect else None
    values['f_test']=({'statistic':float(model.fvalue),'p':probability_value(model.f_pvalue,positive=True),
                       'df':[int(model.df_model),int(model.df_resid)]} if not constant and not perfect and model.df_model>0
                      else {'state':'undefined','reason':'CONSTANT_OR_PERFECT_FIT_OR_NO_MODEL_DF'})
    values["numeric_predictors"] = {col.id:[row[j] for row in data["predictor_rows"]]
                                    for j,col in enumerate(columns) if col.type in {"float64","int64"}}
    if len(columns)==1 and columns[0].type in {"float64","int64"}:
        grid=np.linspace(min(values["numeric_predictors"][columns[0].id]),max(values["numeric_predictors"][columns[0].id]),101)
        gx,_,_=design([[float(v)] for v in grid],columns,p,coding)
        bands=model.get_prediction(gx).summary_frame(alpha=1-p.confidence)
        values["fit_grid"]={"x":grid,"mean":bands['mean'].to_numpy(),
                             "mean_lower":bands['mean_ci_lower'].to_numpy() if not perfect else None,
                             "mean_upper":bands['mean_ci_upper'].to_numpy() if not perfect else None,
                             "observation_lower":bands['obs_ci_lower'].to_numpy() if not perfect else None,
                             "observation_upper":bands['obs_ci_upper'].to_numpy() if not perfect else None,
                             "predictor":columns[0].id,"confidence":p.confidence}
    return outcome(values, diag)
