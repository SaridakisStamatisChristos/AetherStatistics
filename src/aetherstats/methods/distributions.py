import math
from typing import Any, Literal

import numpy as np
from pydantic import Field, create_model
from scipy import stats

from ..errors import require
from ..rng import generator
from .common import Contract, Count, Finite, Positive, Probability, array, outcome, unavailable, warning


class Query(Contract):
    x: list[Finite] = Field(default_factory=list, max_length=10000)
    q: list[Probability] = Field(default_factory=list, max_length=10000)
    sample_size: Count = Field(default=0, le=100000)
    interval: list[Finite] | None = Field(default=None, min_length=2, max_length=2)
    lower_inclusive: bool = True
    upper_inclusive: bool = True
    points: Count = Field(default=201, ge=2, le=10000)


DEFINITIONS: dict[str, Any] = {
    "normal": ({"mu": (Finite, 0.0), "sigma": (Positive, 1.0)}, lambda p: stats.norm(p.mu, p.sigma)),
    "uniform": ({"a": (Finite, 0.0), "b": (Finite, 1.0)}, lambda p: stats.uniform(p.a, p.b - p.a)),
    "exponential": ({"rate": (Positive, 1.0)}, lambda p: stats.expon(scale=1 / p.rate)),
    "student_t": ({"df": (Positive, 5.0), "location": (Finite, 0.0), "scale": (Positive, 1.0)},
                  lambda p: stats.t(p.df, loc=p.location, scale=p.scale)),
    "chi_square": ({"df": (Positive, 2.0)}, lambda p: stats.chi2(p.df)),
    "f": ({"df1": (Positive, 5.0), "df2": (Positive, 10.0)}, lambda p: stats.f(p.df1, p.df2)),
    "beta": ({"a": (Positive, 2.0), "b": (Positive, 3.0)}, lambda p: stats.beta(p.a, p.b)),
    "gamma": ({"shape": (Positive, 2.0), "rate": (Positive, 1.0)}, lambda p: stats.gamma(p.shape, scale=1/p.rate)),
    "bernoulli": ({"p": (Probability, .5)}, lambda p: stats.bernoulli(p.p)),
    "binomial": ({"n": (Count, 10), "p": (Probability, .5)}, lambda p: stats.binom(p.n, p.p)),
    "poisson": ({"rate": (Finite, Field(default=1.0, ge=0))}, lambda p: stats.poisson(p.rate)),
}
MODELS = {name: create_model(name.title() + "Query", __base__=Query, **definition[0])
          for name, definition in DEFINITIONS.items()}
DISCRETE = {"bernoulli", "binomial", "poisson"}


def provider(family, p):
    if family == "uniform":
        require(p.a < p.b, "Uniform requires a < b", field="b")
    dist = DEFINITIONS[family][1](p)
    require(np.isfinite(dist.cdf(0)), "Parameters exceed supported numerical regime")
    return dist


def interval_probability(dist, lower, upper, discrete, lower_inclusive=True, upper_inclusive=True):
    require(lower <= upper, "Interval bounds reversed", field="interval")
    if discrete:
        lo = math.ceil(lower) if lower_inclusive else math.floor(lower) + 1
        hi = math.floor(upper) if upper_inclusive else math.ceil(upper) - 1
        if lo > hi:
            return 0.0
        lowarg, higharg = lo - 1, hi
    else:
        lowarg, higharg = lower, upper
    if dist.cdf(lowarg) > .5:
        return float(dist.sf(lowarg) - dist.sf(higharg))
    return float(dist.cdf(higharg) - dist.cdf(lowarg))


def adapter(family):
    def run(data, p, seed):
        dist = provider(family, p)
        discrete = family in DISCRETE
        if p.x:
            x = np.array(p.x, dtype=float)
        elif discrete:
            low, high = dist.ppf([1e-5, 1 - 1e-5])
            low = int(max(0, low))
            high = int(max(low, min(high, low + p.points - 1)))
            x = np.arange(low, high + 1, dtype=np.int64)
        else:
            lo, hi = dist.ppf([.001, .999])
            require(np.isfinite([lo, hi]).all(), "Plot domain exceeds numerical regime")
            x = np.linspace(lo, hi, p.points)
        pm = dist.pmf(x) if discrete else dist.pdf(x)
        logs = dist.logpmf(x) if discrete else dist.logpdf(x)
        quantiles = []
        for q in p.q:
            quantiles.append(float(dist.support()[0] if discrete and q == 0 else dist.ppf(q)))
        with np.errstate(all="ignore"):
            mean, variance = dist.stats(moments="mv")
        if family == "student_t":
            if p.df <= 1:
                mean, variance = float("nan"), float("nan")
            elif p.df <= 2:
                variance = float("inf")
        diagnostics = []
        if not np.isfinite([mean, variance]).all():
            diagnostics.append(warning("MOMENT_UNDEFINED", "Some model moments are infinite or undefined."))
        samples = dist.rvs(size=p.sample_size, random_state=generator(seed)) if p.sample_size else np.array([])
        values = {"family": family, "discrete": discrete, "x": x, "probability": pm,
                  "probability_kind": "PMF" if discrete else "PDF", "cdf": dist.cdf(x), "sf": dist.sf(x),
                  "log_probability": logs, "logcdf": dist.logcdf(x), "logsf": dist.logsf(x),
                  "probability_states": ["underflow" if probability == 0 and np.isfinite(logp) else
                                         "impossible" if probability == 0 and np.isneginf(logp) else
                                         "singular_endpoint" if np.isposinf(probability) else "finite"
                                         for probability,logp in zip(pm,logs)],
                  "q": p.q, "quantiles": quantiles, "mean": float(mean), "variance": float(variance),
                  "support": list(dist.support()), "samples": samples,
                  "sample_dtype": str(samples.dtype), "density_unit": "dimensionless" if discrete else "inverse x",
                  "omitted_mass": float(dist.cdf(float(x.min())-1) + dist.sf(float(x.max()))) if discrete else
                                        float(dist.cdf(float(x.min())) + dist.sf(float(x.max())))}
        if p.interval is not None:
            values["interval_probability"] = interval_probability(dist, p.interval[0], p.interval[1], discrete,
                                                                  p.lower_inclusive, p.upper_inclusive)
            values['query_interval']={'bounds':p.interval,'lower_inclusive':p.lower_inclusive,'upper_inclusive':p.upper_inclusive}
        return outcome(values, diagnostics)
    return run


class FitOptions(Contract):
    family: Literal["normal", "exponential"] = "normal"
    bins: list[Finite] | None = Field(default=None, min_length=2, max_length=1000)


def fit(data, p, seed):
    x = array(data, minimum=1)
    if p.family == "normal":
        params = {"mu": float(x.mean()), "sigma": float(x.std(ddof=0))}
        if params["sigma"] == 0:
            return unavailable("DEGENERATE_MLE", parameters=params)
        dist = stats.norm(params["mu"], params["sigma"])
    else:
        require(np.all(x >= 0), "Exponential observations must be nonnegative")
        if x.sum() <= 0:
            return unavailable("DEGENERATE_MLE")
        params = {"rate": float(len(x) / x.sum()), "location": 0.0}
        dist = stats.expon(scale=1 / params["rate"])
    if p.bins is not None:
        require(all(a < b for a, b in zip(p.bins, p.bins[1:])), "Histogram bins must increase")
        require(p.bins[0] <= x.min() and p.bins[-1] >= x.max(), "Bins must cover observations")
    hist, edges = np.histogram(x, bins=p.bins if p.bins is not None else "auto", density=True)
    order = np.sort(x)
    probs = (np.arange(len(x)) + .5) / len(x)
    return outcome({"parameters": params, "estimator": "maximum likelihood", "parameter_uncertainty": "not estimated",
                    "histogram_density": hist, "bin_edges": edges, "ecdf_x": order,
                    "ecdf_y": np.arange(1, len(x)+1)/len(x), "qq_theoretical": dist.ppf(probs),
                    "qq_observed": order, "gof": "Fitted-parameter GOF deferred; no uncalibrated p-value."})
