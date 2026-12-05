from collections import Counter

import numpy as np
from pydantic import Field
from scipy import stats

from .common import Contract, array, outcome, unavailable, warning


class SummaryOptions(Contract):
    quantiles: list[float] = Field(default_factory=lambda: [0.25, 0.5, 0.75], max_length=1000)


def summary(data, p, seed):
    from ..errors import require
    require(all(0 <= q <= 1 for q in p.quantiles), "Quantiles must be probabilities")
    x = array(data)
    n = len(x)
    if not n:
        return unavailable("EMPTY_SAMPLE", count=0)
    mean = float(np.mean(x))
    centered = x - mean
    ss = float(np.dot(centered, centered))
    median = float(np.median(x))
    mad = float(np.median(np.abs(x - median)))
    values = {"count": n, "mean": mean, "median": median, "variance_population": ss / n,
              "variance_sample": ss / (n - 1) if n > 1 else float("nan"),
              "sd_population": np.sqrt(ss / n), "sd_sample": np.sqrt(ss / (n - 1)) if n > 1 else float("nan"),
              "se": np.sqrt(ss / (n - 1) / n) if n > 1 else float("nan"),
              "min": float(x.min()), "max": float(x.max()), "mad_raw": mad,
              "mad_normal_consistent": mad / stats.norm.ppf(0.75),
              "quantiles": {str(q): float(np.quantile(x, q, method="linear")) for q in p.quantiles},
              "quantile_method": "Hyndman-Fan type 7 (linear)",
              "iqr": float(np.quantile(x, .75) - np.quantile(x, .25)),
              "skew_unbiased": float(stats.skew(x, bias=False)) if n >= 3 and ss > 0 else float("nan"),
              "excess_kurtosis_unbiased": float(stats.kurtosis(x, bias=False)) if n >= 4 and ss > 0 else float("nan")}
    # Chart views are bounded; all estimates above use the entire eligible sample.
    order = np.argsort(x, kind="stable")
    chosen = np.unique(np.linspace(0, n-1, min(n, 10000), dtype=int))
    row_ids=data.get('row_ids')
    values.update(ecdf_x=x[order[chosen]], ecdf_y=(chosen+1)/n,
                  observations=x[chosen], observation_row_ids=[row_ids[i] if row_ids is not None else str(i) for i in chosen],
                  displayed_count=len(chosen), full_count=n, outlier_policy="No observations removed",
                  box={"q1": float(np.quantile(x,.25)), "median": median, "q3": float(np.quantile(x,.75)),
                       "min": float(x.min()), "max": float(x.max())})
    hist, edges = np.histogram(x, bins="auto", density=True)
    values.update(histogram_density=hist, bin_edges=edges)
    if ss > 0 and n >= 2:
        # KDE is presentation only, with an explicit named bandwidth. No inference uses it.
        kde = stats.gaussian_kde(x, bw_method="scott")
        support = np.linspace(x.min()-3*kde.factor*np.std(x,ddof=1),x.max()+3*kde.factor*np.std(x,ddof=1),201)
        values["violin"]={"x":support,"density":kde(support),"bandwidth":"Scott","domain":"data range plus three bandwidths"}
    return outcome(values, [warning("CONSTANT_SAMPLE", "Higher standardized moments undefined.")] if ss == 0 else [])


def frequencies(data, p, seed):
    values = data["x"]
    levels = data.get("levels", list(dict.fromkeys(values)))
    counts = Counter(values)
    return outcome({"denominator": len(values), "frequencies":
                    [{"level": v, "count": counts[v]} for v in levels]})


def covariance(data, p, seed):
    x = np.asarray(data["matrix"], dtype=np.float64)
    from ..errors import require
    require(x.ndim == 2 and x.shape[0] >= 2 and np.isfinite(x).all(), "Invalid common-row matrix")
    cov = np.atleast_2d(np.cov(x, rowvar=False, ddof=1))
    sd = np.sqrt(np.diag(cov))
    with np.errstate(divide="ignore", invalid="ignore"):
        corr = cov / np.outer(sd, sd)
    ranks = np.apply_along_axis(stats.rankdata,0,x)
    with np.errstate(divide="ignore", invalid="ignore"):
        spearman = np.atleast_2d(np.corrcoef(ranks,rowvar=False))
    return outcome({"covariance": cov, "pearson": corr, "spearman":spearman, "columns": data["matrix_columns"],
                    "count": len(x), "sample_policy": "common complete rows", "ddof": 1})


class GroupSummaryOptions(SummaryOptions):
    order: list[str] = Field(min_length=1, max_length=128)


def grouped(data,p,seed):
    groups=[]
    for label,values in zip(p.order,data["groups"]):
        result=summary({"x":values},p,seed)
        groups.append({"group":label,"count":len(values),**result})
    return outcome({"groups":groups,"group_order":p.order,"population_policy":"Declared complete cases; empty groups retained"})
