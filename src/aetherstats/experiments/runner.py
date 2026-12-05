from typing import Literal

import numpy as np
from pydantic import Field
from scipy import stats

from ..contracts import Contract
from ..errors import require
from ..methods.common import Count, Finite, Positive, outcome, warning
from ..methods.resampling import check_cancel
from ..rng import generator


class MonteCarloOptions(Contract):
    generator: Literal["uniform", "normal", "exponential"] = "uniform"
    estimator: Literal["mean", "variance", "event_probability", "u_squared"] = "u_squared"
    observations: Count = Field(default=1, ge=1, le=1000000)
    repetitions: Count = Field(default=1000, ge=2, le=100000)
    batch_size: Count = Field(default=64, ge=1, le=4096)
    mu: Finite = 0.0
    sigma: Positive = 1.0
    rate: Positive = 1.0
    threshold: Finite = .5


def monte_carlo(data, p, seed):
    require(p.observations * p.repetitions <= 100_000_000 and p.observations*8*4 <= 512*1024**2,
            "Experiment work/memory budget exceeded", "RESOURCE_LIMIT")
    require(p.estimator != "variance" or p.observations >= 2, "Sample variance requires n>=2")
    require(p.estimator != "u_squared" or p.generator == "uniform", "U squared requires Uniform(0,1)")
    dist = {"uniform": lambda: stats.uniform(), "normal": lambda: stats.norm(p.mu, p.sigma),
            "exponential": lambda: stats.expon(scale=1/p.rate)}[p.generator]()
    values, checkpoints = [], []
    mean, m2 = 0.0, 0.0
    for i in range(p.repetitions):
        if i % p.batch_size == 0:
            check_cancel(data, i, p.repetitions)
        rng = generator(seed, "monte_carlo", i)
        # Match SciPy's locked-provider sampling transformations without
        # reconstructing its distribution argument machinery per replicate.
        if p.generator == "uniform":
            draws = rng.uniform(size=p.observations)
        elif p.generator == "normal":
            draws = rng.standard_normal(p.observations)*p.sigma+p.mu
        else:
            draws = rng.standard_exponential(p.observations)*(1/p.rate)
        value = float(np.mean(draws**2) if p.estimator == "u_squared" else
                      np.mean(draws <= p.threshold) if p.estimator == "event_probability" else
                      np.var(draws, ddof=1) if p.estimator == "variance" else np.mean(draws))
        values.append(value)
        delta = value-mean
        mean += delta/(i+1)
        m2 += delta*(value-mean)
        # Checkpoints depend on replicate identity, never scheduling batch size.
        if (i+1) % max(1, p.repetitions//100) == 0 or i+1 == p.repetitions:
            checkpoints.append({"completed": i+1, "mean": mean,
                                "mcse": np.sqrt(m2/i/(i+1)) if i else None})
    check_cancel(data, p.repetitions, p.repetitions)
    target = float(1/3 if p.estimator == "u_squared" else dist.cdf(p.threshold) if p.estimator == "event_probability"
                   else dist.var() if p.estimator == "variance" else dist.mean())
    theoretical_variance = (4/45/p.observations if p.estimator == "u_squared" else
                            target*(1-target)/p.observations if p.estimator == "event_probability" else
                            float(dist.var())/p.observations if p.estimator == "mean" else None)
    result = {"estimate": mean, "replicate_variance": m2/(p.repetitions-1),
              "mcse": np.sqrt(m2/(p.repetitions-1)/p.repetitions), "analytic_target": target,
              "theoretical_replicate_variance": theoretical_variance, "replicates": values,
              "completed_replicates": p.repetitions, "observations_per_replicate": p.observations,
              "actual_draw_count": p.repetitions*p.observations, "checkpoints": checkpoints,
              "plan": "fixed; no adaptive optional stopping", "uncertainty_kind": "Monte Carlo error, not model uncertainty"}
    diags = []
    if p.estimator == "event_probability":
        successes = round(sum(values)*p.observations)
        ci = stats.binomtest(successes, p.observations*p.repetitions).proportion_ci(method="wilson")
        result["event_interval"] = {"kind": "Monte Carlo confidence", "method": "Wilson", "level": .95,
                                    "bounds": [ci.low, ci.high]}
        if successes in {0, p.observations*p.repetitions}:
            diags.append(warning("BOUNDARY_EVENT", "Plug-in SE is zero at boundary; use Wilson interval."))
    return outcome(result, diags)
