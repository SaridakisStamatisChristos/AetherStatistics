"""Cross-provider, scale and resource-oriented checks for the follow-up repair."""
import numpy as np
import pytest
from scipy import stats

from aetherstats.experiments.runner import MonteCarloOptions, monte_carlo
from aetherstats.methods.resampling import PermutationOptions, permutation
from aetherstats.rng import generator
from aetherstats.sdk import analyze


@pytest.mark.parametrize("scale,shift", [(1., 0.), (1e-18, 0.), (1., 1e12)])
def test_exact_permutation_is_unit_invariant(scale, shift):
    a = [shift+scale*x for x in [1., 2.]]
    b = [shift+scale*x for x in [3., 4.]]
    result = permutation({"x": a, "y": b}, PermutationOptions(), 2026)["values"]
    assert result["completed_replicates"] == 6
    assert result["exceedances"] == 2
    assert result["p"] == pytest.approx(1/3)


@pytest.mark.parametrize("family,dist,kwargs", [
    ("uniform", stats.uniform(), {}),
    ("normal", stats.norm(2.3, 4.5), {"mu": 2.3, "sigma": 4.5}),
    ("exponential", stats.expon(scale=1/3), {"rate": 3.}),
])
def test_fast_mc_matches_locked_scipy_stream(family, dist, kwargs):
    options = MonteCarloOptions(generator=family, estimator="mean", observations=17,
                                repetitions=31, **kwargs)
    actual = monte_carlo({}, options, 1234)["values"]["replicates"]
    expected = [float(np.mean(dist.rvs(size=17, random_state=generator(1234, "monte_carlo", i))))
                for i in range(31)]
    assert np.asarray(actual).tobytes() == np.asarray(expected).tobytes()


def test_bayes_sufficient_statistic_likelihood(project, table):
    x = [1., 3., 2., 4.]
    tid = table(["x"], [[v] for v in x])
    result = analyze(project, {"method": "bayes.normal_mean", "table_id": tid, "roles": {"x": "x"}})
    likelihood = result.values["likelihood"]
    expected = [float(np.sum(stats.norm(loc=g, scale=1).logpdf(x))) for g in likelihood["x"]]
    assert likelihood["log_y"] == pytest.approx(expected, rel=1e-12, abs=1e-12)
    result = analyze(project, {"method": "bayes.gamma_poisson",
                              "parameters": {"counts": [2, 4], "exposures": [1., 2.]}})
    likelihood = result.values["likelihood"]
    expected = [stats.poisson.logpmf(2, g)+stats.poisson.logpmf(4, 2*g) for g in likelihood["x"]]
    assert likelihood["log_y"] == pytest.approx(expected, rel=1e-12, abs=1e-12)
