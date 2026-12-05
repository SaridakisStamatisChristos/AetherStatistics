import itertools
from typing import Literal

import numpy as np
from pydantic import Field
from scipy import stats

from ..errors import AetherStatsError, require
from ..rng import generator
from .common import Confidence, Count, array, outcome, unavailable, warning


class BootstrapOptions(Confidence):
    repetitions: Count = Field(default=1000, ge=2, le=100000)
    batch_size: Count = Field(default=64, ge=1, le=4096)
    statistic: Literal["mean", "mean_difference", "pearson"] = "mean"
    interval_method: Literal["percentile", "basic"] = "percentile"
    paired: bool = False
    order: list[str] = Field(default_factory=list, max_length=2)


class PermutationOptions(Confidence):
    repetitions: Count = Field(default=1000, ge=1, le=100000)
    batch_size: Count = Field(default=64, ge=1, le=4096)
    exact: bool = True
    design: Literal["independent_exchangeable"] = "independent_exchangeable"
    order: list[str] = Field(default_factory=list, max_length=2)


def check_cancel(data, completed, planned):
    progress = data.get("_progress")
    if progress is not None:
        progress(completed, planned)
    event = data.get("_cancel")
    if event is not None and event.is_set():
        raise AetherStatsError("CANCELLED", "Job cancelled between bounded chunks",
                               context={"completed": completed, "planned": planned})


def bootstrap(data, p, seed):
    x = array(data, minimum=2)
    y = array(data, "y", 2) if p.statistic != "mean" else None
    require((len(x)+(len(y) if y is not None else 0))*p.repetitions<=100_000_000,
            'Bootstrap work budget exceeded','RESOURCE_LIMIT')
    require(len(x)*8*(p.batch_size+4) <= 512*1024**2, "Resampling memory budget", "RESOURCE_LIMIT")
    if p.paired or p.statistic == "pearson":
        require(y is not None and len(x) == len(y), "Joint resampling requires aligned pairs")
    def stat(a, b):
        if p.statistic == "mean":
            return float(a.mean())
        if p.statistic == "mean_difference":
            return float(a.mean()-b.mean())
        return float(stats.pearsonr(a, b).statistic) if a.var() > 0 and b.var() > 0 else float("nan")
    observed = stat(x, y)
    if not np.isfinite(observed):
        return unavailable("INVALID_OBSERVED_STATISTIC")
    values, invalid = [], 0
    for i in range(p.repetitions):
        if i % p.batch_size == 0:
            check_cancel(data, i, p.repetitions)
        rng = generator(seed, "bootstrap", i)
        ids = rng.integers(len(x), size=len(x))
        if y is not None:
            yi = ids if p.paired or p.statistic == "pearson" else rng.integers(len(y), size=len(y))
            b = y[yi]
        else:
            b = None
        value = stat(x[ids], b)
        invalid += not np.isfinite(value)
        values.append(value)
    check_cancel(data, p.repetitions, p.repetitions)
    if invalid:
        return unavailable("INVALID_BOOTSTRAP_REPLICATES", invalid_replicates=invalid,
                           completed_replicates=p.repetitions, planned_replicates=p.repetitions)
    alpha = (1-p.confidence)/2
    lower, upper = np.quantile(values, [alpha, 1-alpha], method="linear")
    if p.interval_method == "basic":
        lower, upper = 2*observed-upper, 2*observed-lower
    diags = [warning("DEGENERATE_BOOTSTRAP", "Bootstrap statistic is constant.")] if np.ptp(values) == 0 else []
    return outcome({"estimate": observed, "interval": {"kind": "confidence", "method": p.interval_method + " bootstrap (linear quantiles)",
                    "level": p.confidence, "bounds": [lower, upper]}, "replicates": values,
                    "completed_replicates": p.repetitions, "invalid_replicates": 0,
                    "resampling_unit": "joint pairs" if p.paired or p.statistic == "pearson" else "independent observations"}, diags)


def permutation(data, p, seed):
    a, b = array(data, "x", 1), array(data, "y", 1)
    x, n = np.concatenate([a, b]), len(a)
    # Work in centered units: translation must not affect randomization ties.
    x = x - x[0]
    require(np.isfinite(x).all(), "Permutation range exceeds float64", "NUMERICAL_FAILURE")
    observed = float(x[:n].mean()-x[n:].mean())
    total = bounded_combinations(len(x),n,100000) if p.exact else p.repetitions
    require(not p.exact or total <= 100000, "Exact permutation assignment budget exceeded", "RESOURCE_LIMIT")
    count = total if p.exact else p.repetitions
    require(len(x)*count<=100_000_000,'Permutation work budget exceeded','RESOURCE_LIMIT')
    values, exceed = [], 0
    assignments = itertools.combinations(range(len(x)), n) if p.exact else range(count)
    tolerance = 100*np.finfo(float).eps*max(abs(observed), float(np.max(np.abs(x))))
    for i, ids in enumerate(assignments):
        if i % p.batch_size == 0:
            check_cancel(data, i, count)
        ids = np.asarray(ids if p.exact else generator(seed, "permutation", i).choice(len(x), n, replace=False), dtype=int)
        mask = np.ones(len(x), dtype=bool)
        mask[ids] = False
        value = float(x[ids].mean()-x[mask].mean())
        exceed += int(abs(value) >= abs(observed)-tolerance)
        values.append(value)
    check_cancel(data, count, count)
    return outcome({"estimate": observed, "p": exceed/count if p.exact else (exceed+1)/(count+1),
                    "replicates": values, "completed_replicates": count, "exceedances": exceed,
                    "test_convention": "exact all assignments" if p.exact else "random plus-one correction",
                    "alternative": "two-sided absolute mean difference, ties included",
                    "resolution": 1/count if p.exact else 1/(count+1)})


def bounded_combinations(n,k,limit):
    """Stop as soon as the exact monotonically increasing count exceeds budget."""
    k=min(k,n-k)
    result=1
    for i in range(1,k+1):
        result=result*(n-k+i)//i
        if result>limit:
            return limit+1
    return result
