import numpy as np
from pydantic import Field
from scipy import special, stats

from ..errors import require
from .common import Confidence, Count, Finite, Positive, array, outcome


class BetaBinomial(Confidence):
    a: Positive = 2.0
    b: Positive = 3.0
    k: Count = 7
    n: Count = 10
    future_trials: Count = Field(default=5, le=10000)


class GammaPoisson(Confidence):
    shape: Positive = 2.0
    rate: Positive = 3.0
    counts: list[Count] = Field(default_factory=list, max_length=100000)
    exposures: list[Positive] = Field(default_factory=list, max_length=100000)
    future_exposure: Positive = 1.0


class NormalMean(Confidence):
    prior_mean: Finite = 0.0
    prior_variance: Positive = 4.0
    observation_variance: Positive = 1.0


def curve(dist, discrete=False, maximum=None):
    if discrete:
        high = min(9999, int(dist.ppf(1-1e-8))) if maximum is None else maximum
        x = np.arange(high+1)
        return {"x": x, "y": dist.pmf(x), "discrete": True, "omitted_mass": float(dist.sf(high))}
    lo, hi = dist.ppf([.001, .999])
    x = np.linspace(lo, hi, 201)
    return {"x": x, "y": dist.pdf(x), "discrete": False}


def bayes_result(prior, posterior, predictive, parameters, p, likelihood):
    alpha = (1-p.confidence)/2
    return outcome({"posterior_parameters": parameters,
                    "prior_mean": float(prior.mean()), "prior_variance": float(prior.var()),
                    "posterior_mean": float(posterior.mean()), "posterior_variance": float(posterior.var()),
                    "interval": {"kind": "credible", "method": "equal-tail conjugate", "level": p.confidence,
                                 "bounds": list(posterior.ppf([alpha, 1-alpha]))},
                    "predictive_mean": float(predictive.mean()), "predictive_variance": float(predictive.var()),
                    "prior": curve(prior), "posterior": curve(posterior),
                    "predictive": curve(predictive, hasattr(predictive.dist, "pmf")),
                    "likelihood": likelihood,
                    "interpretation": "Credible intervals describe posterior probability conditional on the prior and model; confidence intervals use a repeated-sampling construction."})


def beta_binomial(data, p, seed):
    require(p.k <= p.n, "Success count exceeds trials")
    a, b = p.a+p.k, p.b+p.n-p.k
    prior, posterior = stats.beta(p.a, p.b), stats.beta(a, b)
    grid = np.linspace(.001, .999, 201)
    likelihood = {"x": grid, "log_y": stats.binom.logpmf(p.k, p.n, grid), "label": "Binomial likelihood (not a density over p)"}
    return bayes_result(prior, posterior, stats.betabinom(p.future_trials, a, b), {"a": a, "b": b}, p, likelihood)


def gamma_poisson(data, p, seed):
    require(len(p.counts) == len(p.exposures), "Count/exposure lengths differ")
    shape, rate = p.shape+sum(p.counts), p.rate+sum(p.exposures)
    posterior = stats.gamma(shape, scale=1/rate)
    prior = stats.gamma(p.shape, scale=1/p.rate)
    pred = stats.nbinom(shape, rate/(rate+p.future_exposure))
    lo, hi = posterior.ppf([.001, .999])
    require(np.isfinite([lo, hi]).all() and 0 < lo < hi,
            "Posterior likelihood domain exceeds supported range", "NUMERICAL_FAILURE")
    grid = np.linspace(lo, hi, 201)
    # Sufficient statistics eliminate an observations-by-grid allocation.
    if p.counts:
        counts = np.asarray(p.counts, dtype=float)
        exposures = np.asarray(p.exposures, dtype=float)
        constant = float(np.dot(counts, np.log(exposures)) - np.sum(special.gammaln(counts+1)))
        log_y = constant + float(counts.sum())*np.log(grid) - float(exposures.sum())*grid
    else:
        log_y = np.zeros(201)
    require(np.isfinite(log_y).all(), "Likelihood exceeds supported range", "NUMERICAL_FAILURE")
    return bayes_result(prior, posterior, pred, {"shape": shape, "rate": rate}, p,
                        {"x": grid, "log_y": log_y, "label": "Poisson likelihood with declared exposures"})


def normal_mean(data, p, seed):
    x = array(data)
    precision = 1/p.prior_variance + len(x)/p.observation_variance
    variance = 1/precision
    mean = variance*(p.prior_mean/p.prior_variance + float(x.sum())/p.observation_variance)
    prior, posterior = stats.norm(p.prior_mean, np.sqrt(p.prior_variance)), stats.norm(mean, np.sqrt(variance))
    predictive = stats.norm(mean, np.sqrt(variance+p.observation_variance))
    grid = np.linspace(posterior.ppf(.001), posterior.ppf(.999), 201)
    if len(x):
        sample_mean = float(x.mean())
        centered = x-sample_mean
        ss = float(np.dot(centered, centered))
        log_y = (-len(x)/2*(np.log(2*np.pi)+np.log(p.observation_variance))
                 - (ss+len(x)*(sample_mean-grid)**2)/(2*p.observation_variance))
    else:
        log_y = np.zeros(201)
    require(np.isfinite(log_y).all(), "Likelihood exceeds supported range", "NUMERICAL_FAILURE")
    return bayes_result(prior, posterior, predictive, {"mean": mean, "variance": variance}, p,
                        {"x": grid, "log_y": log_y, "label": "Normal likelihood; known observation variance"})
