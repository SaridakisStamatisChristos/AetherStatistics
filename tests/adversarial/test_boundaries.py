import pytest

from aetherstats.errors import AetherStatsError
from aetherstats.methods.resampling import bounded_combinations
from aetherstats.registry import build_registry
from aetherstats.sdk import analyze


@pytest.mark.parametrize("method,params", [
    ("distribution.normal", {"sigma": 0.}), ("distribution.gamma", {"rate": -1.}),
    ("distribution.beta", {"a": float("nan")}), ("distribution.binomial", {"n": True}),
    ("distribution.binomial", {"n": 2.5}), ("distribution.binomial", {"p": 1.1}),
    ("distribution.uniform", {"a": 2., "b": 1.}), ("distribution.normal", {"interval": [2., 1.]}),
    ("distribution.poisson", {"rate": -1.}), ("distribution.normal", {"unknown": 1}),
    ("inference.binomial", {"k": 3, "n": 2}), ("inference.binomial", {"k": -1, "n": 10}),
    ("inference.fisher", {"counts": [[0, 0], [1, 2]]}),
    ("inference.chi_square", {"counts": [[1, 2], [3]]}),
    ("inference.multiplicity", {"p_values": [.1, .2], "hypothesis_ids": ["a", "a"]}),
    ("bayes.gamma_poisson", {"counts": [1], "exposures": []}),
    ("bayes.beta_binomial", {"k": 5, "n": 4}),
    ("experiment.monte_carlo", {"observations": 1000000, "repetitions": 100000}),
    ("experiment.monte_carlo", {"estimator": "variance", "observations": 1}),
    ("unknown", {})])
def test_invalid_requests(method, params):
    with pytest.raises(AetherStatsError):
        analyze(None, {"method": method, "parameters": params}, publish=False)


def test_registry_duplicate():
    r = build_registry()
    with pytest.raises(AetherStatsError):
        r.register(next(iter(r.methods.values())))
    assert bounded_combinations(4,2,100000)==6
    assert bounded_combinations(1_000_000,500000,100000)==100001
    extreme=analyze(None,{'method':'inference.chi_square','parameters':{'counts':[[500000000,0],[0,500000000]]}},publish=False)
    assert extreme.values['p']['state']=='underflow' and extreme.status=='warning'


def test_constant_and_missing(table, project):
    tid = table(["x"], [[2], [2], [2]])
    assert analyze(project, {"method": "inference.one_sample_t", "table_id": tid, "roles": {"x": "x"}}).status == "not_estimable"
    tid = table(["x"], [[None], [1], [2]])
    spec = {"method": "inference.one_sample_t", "table_id": tid, "roles": {"x": "x"}}
    with pytest.raises(AetherStatsError):
        analyze(project, spec)
    result = analyze(project, {**spec, "missing_policy": "drop_complete_cases"})
    assert result.counts["included"] == 2 and result.counts["excluded_row_ids"] == ["r0"]


def test_large_integer_rejected(table, project):
    tid = table(["x"], [[2**53+1], [2**53+2]], ["int64"])
    with pytest.raises(AetherStatsError):
        analyze(project, {"method": "descriptive.summary", "table_id": tid, "roles": {"x": "x"}})
