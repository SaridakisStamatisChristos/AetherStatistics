import math
from typing import Literal

import numpy as np
from pydantic import Field
from scipy import special, stats
from statsmodels.stats.multitest import multipletests

from ..errors import require
from .common import (
    Count,
    Finite,
    Probability,
    TestOptions,
    array,
    outcome,
    probability_value,
    t_interval,
    t_pvalue,
    unavailable,
    warning,
)


class MeanOptions(TestOptions):
    mu0: Finite = 0.0


class GroupOptions(TestOptions):
    order: list[str] = Field(default_factory=list, max_length=128)


class PairOptions(MeanOptions):
    pairing: Literal["strict", "inner"] = "strict"
    order: list[str] = Field(default_factory=list, max_length=2)


def one_sample(data, p, seed):
    x = array(data, minimum=2)
    mean, sd = float(x.mean()), float(x.std(ddof=1))
    require(math.isfinite(mean) and math.isfinite(sd),'Sample moments exceed float64 range','NUMERICAL_FAILURE')
    require(sd>0 or np.ptp(x)==0,'Variance underflow; explicitly rescale observations','NUMERICAL_FAILURE')
    if sd == 0:
        return unavailable("ZERO_VARIANCE", mean=mean, count=len(x))
    se, df = sd / np.sqrt(len(x)), len(x) - 1
    statistic = (mean - p.mu0) / se
    return outcome({"estimate": mean, "null": p.mu0, "se": se, "df": df, "statistic": statistic,
                    "p": t_pvalue(statistic, df, p.alternative), "alternative": p.alternative,
                    "interval": t_interval(mean, se, df, p), "effect_scale": "mean"})


def paired(data, p, seed):
    a, b = array(data, "x", 2), array(data, "y", 2)
    require(len(a) == len(b), "Paired lengths mismatch")
    result = one_sample({"x": a-b}, p, seed)
    result["values"]["direction"] = "A - B (aligned by explicit key)"
    return result


def independent(pooled=False):
    def run(data, p, seed):
        a, b = array(data, "x", 2), array(data, "y", 2)
        n1, n2 = len(a), len(b)
        s1, s2 = float(a.var(ddof=1)), float(b.var(ddof=1))
        difference = float(a.mean() - b.mean())
        require(all(math.isfinite(v) for v in [s1,s2,difference]),'Sample moments exceed float64 range','NUMERICAL_FAILURE')
        require((s1>0 or np.ptp(a)==0) and (s2>0 or np.ptp(b)==0),'Variance underflow; rescale observations','NUMERICAL_FAILURE')
        sp2 = ((n1-1)*s1 + (n2-1)*s2)/(n1+n2-2)
        if s1 + s2 == 0:
            return unavailable("ZERO_VARIANCE", difference=difference)
        v1, v2 = s1/n1, s2/n2
        se = math.sqrt(sp2*(1/n1+1/n2) if pooled else v1+v2)
        df = n1+n2-2 if pooled else (v1+v2)**2/(v1*v1/(n1-1)+v2*v2/(n2-1))
        t = difference/se
        d = difference/math.sqrt(sp2)
        dfg = n1+n2-2
        j = float(np.exp(special.gammaln(dfg/2)-.5*np.log(dfg/2)-special.gammaln((dfg-1)/2)))
        diags = [] if s1 > 0 and s2 > 0 else [warning("ONE_CONSTANT_GROUP", "One group has zero sample variance.")]
        return outcome({"estimate": difference, "se": se, "statistic": t, "df": df,
                        "p": t_pvalue(t, df, p.alternative), "alternative": p.alternative,
                        "interval": t_interval(difference, se, df, p), "group_order": p.order,
                        "group_counts": [n1, n2], "cohen_d": d, "hedges_g": d*j,
                        "standardized_denominator": "pooled sample SD", "hedges_correction": "exact gamma ratio",
                        "standardized_interval": "not estimated", "effect_scale": "mean(A) - mean(B)",
                        "variance_assumption": "equal (explicit pooled)" if pooled else "unequal (Welch)"}, diags)
    return run


class BinomialOptions(TestOptions):
    k: Count
    n: Count = Field(ge=1)
    p0: Probability = .5
    interval_method: Literal["clopper_pearson", "wilson"] = "clopper_pearson"


def binomial(data, p, seed):
    require(p.k <= p.n, "Success count exceeds trials", field="k")
    test = stats.binomtest(p.k, p.n, p.p0, alternative=p.alternative)
    interval = test.proportion_ci(p.confidence, method="exact" if p.interval_method == "clopper_pearson" else "wilson")
    return outcome({"estimate": p.k/p.n, "p": probability_value(test.pvalue,positive=0<p.p0<1), "alternative": p.alternative,
                    "null": p.p0, "successes": p.k, "trials": p.n,
                    "interval": {"kind": "confidence", "method": p.interval_method,
                                 "level": p.confidence, "bounds": [interval.low, interval.high]},
                    "test_convention": "exact probability ordering (two-sided); CP equal-tail interval is conservative"})


class ContingencyOptions(TestOptions):
    counts: list[list[Count]] = Field(min_length=2, max_length=128)
    correction: bool = False


def contingency(fisher=False):
    def run(data, p, seed):
        require(all(len(r) == len(p.counts[0]) for r in p.counts) and len(p.counts[0]) >= 2,
                "Contingency table must be rectangular")
        x = np.asarray(p.counts, dtype=np.int64)
        require(x.sum() <= 1_000_000_000 and np.all(x.sum(axis=0) > 0) and np.all(x.sum(axis=1) > 0),
                "Zero marginal or count budget exceeded")
        if fisher:
            require(x.shape == (2, 2), "Fisher requires 2 x 2")
            test = stats.fisher_exact(x, alternative=p.alternative)
            return outcome({"estimate": float(test.statistic), "p": probability_value(test.pvalue,positive=True),
                            "odds_ratio_convention": "sample (unconditional cross-product), not conditional estimate",
                            "test_convention": "fixed margins; exact probability ordering", "alternative": p.alternative})
        require(p.alternative == "two-sided", "Chi-square does not support directional alternative")
        test = stats.chi2_contingency(x, correction=p.correction)
        diags = [warning("LOW_EXPECTED_COUNT", "Asymptotic approximation may be poor; consider Fisher for 2x2.")]
        return outcome({"statistic": test.statistic, "p": probability_value(test.pvalue,positive=True), "df": test.dof,
                        "expected": test.expected_freq, "correction": p.correction,
                        "test_convention": "asymptotic Pearson chi-square"}, diags if (test.expected_freq < 5).any() else [])
    return run


class AnovaOptions(GroupOptions):
    pass


def anova(data, p, seed):
    groups = [np.asarray(g, dtype=float) for g in data["groups"]]
    require(len(groups) >= 2 and all(len(g) >= 2 for g in groups), "ANOVA requires two or more groups with n>=2")
    n = sum(map(len, groups))
    grand = sum(float(g.sum()) for g in groups)/n
    ssb = sum(len(g)*(float(g.mean())-grand)**2 for g in groups)
    ssw = sum(float(np.dot(g-g.mean(), g-g.mean())) for g in groups)
    require(math.isfinite(ssb) and math.isfinite(ssw),'ANOVA sums exceed float64 range','NUMERICAL_FAILURE')
    if ssw == 0:
        return unavailable("ZERO_WITHIN_VARIANCE", ssb=ssb, ssw=ssw)
    df1, df2 = len(groups)-1, n-len(groups)
    f = (ssb/df1)/(ssw/df2)
    return outcome({"statistic": f, "df": [df1, df2], "p": probability_value(stats.f.sf(f, df1, df2),positive=True),
                    "ssb": ssb, "ssw": ssw, "eta_squared": ssb/(ssb+ssw), "group_order": p.order,
                    "effect_scale": "proportion of total sample variation"})


class CorrelationOptions(TestOptions):
    pass


def correlation(spearman=False):
    def run(data, p, seed):
        x, y = array(data, "x", 3), array(data, "y", 3)
        require(len(x) == len(y), "Correlation requires aligned rows")
        if x.var() == 0 or y.var() == 0:
            return unavailable("CONSTANT_VARIABLE")
        test = (stats.spearmanr if spearman else stats.pearsonr)(x, y, alternative=p.alternative)
        diags = [warning("APPROXIMATE_SMALL_SAMPLE", "Spearman uses average tie ranks and an asymptotic p-value; small samples need caution.")] if spearman else []
        values = {"estimate": float(test.statistic), "p": float(test.pvalue), "alternative": p.alternative,
                  "interpretation": "Association does not establish causation.",
                  "p_method": "asymptotic t approximation, average ranks for ties" if spearman else "exact beta null, iid bivariate normal"}
        ids=np.unique(np.linspace(0,len(x)-1,min(len(x),10000),dtype=int))
        row_ids=data.get('row_ids')
        values['scatter']={'x':x[ids],'y':y[ids],'row_ids':[row_ids[i] if row_ids is not None else str(i) for i in ids],
                           'full_count':len(x),'displayed_count':len(ids),
                           'marginal_mean':[float(x.mean()),float(y.mean())],
                           'marginal_sample_sd':[float(x.std(ddof=1)),float(y.std(ddof=1))]}
        if not spearman:
            ci = test.confidence_interval(p.confidence)
            values["interval"] = {"kind": "confidence", "method": "Fisher z", "level": p.confidence,
                                  "bounds": [ci.low, ci.high]}
        return outcome(values, diags)
    return run


class MultiplicityOptions(TestOptions):
    p_values: list[Probability] = Field(min_length=1, max_length=100000)
    hypothesis_ids: list[str] = Field(min_length=1, max_length=100000)
    procedure: Literal["holm", "bh"] = "holm"


def multiplicity(data, p, seed):
    require(len(p.p_values) == len(p.hypothesis_ids) == len(set(p.hypothesis_ids)),
            "Declare one unique hypothesis ID for each p-value")
    adjusted = multipletests(p.p_values, method="holm" if p.procedure == "holm" else "fdr_bh")[1]
    return outcome({"hypotheses": [{"id": i, "raw_p": raw, "adjusted_p": float(adj)}
                                   for i, raw, adj in zip(p.hypothesis_ids, p.p_values, adjusted)],
                    "family": "complete declared family", "procedure": p.procedure,
                    "limitation": "BH controls FDR under independence or suitable positive dependence; not arbitrary dependence."
                    if p.procedure == "bh" else "Holm controls family-wise error."})
