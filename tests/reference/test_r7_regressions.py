"""Independent regressions for the R7 takeover findings."""
from math import erf, sqrt

import pytest

from aetherstats.errors import AetherStatsError
from aetherstats.sdk import analyze


@pytest.mark.parametrize("bounds", [[0., 1.], [-1., 1.], [0.], [8., 9.]])
def test_actual_continuous_domain_mass(bounds):
    result = analyze(None, {"method": "distribution.normal",
                           "parameters": {"x": bounds}}, publish=False)
    expected = 1 - (erf(max(bounds)/sqrt(2)) - erf(min(bounds)/sqrt(2)))/2
    assert result.values["omitted_mass"] == pytest.approx(expected, abs=1e-14)


def test_ols_response_units_do_not_suppress_inference(project, table):
    def fit(scale):
        tid = table(["x", "y"], [[x, y*scale] for x, y in enumerate([1., 3., 2., 4.])])
        return analyze(project, {"method": "regression.ols", "table_id": tid,
                                 "roles": {"response": "y", "predictors": ["x"]},
                                 "parameters": {"predictions": [{"x": 1.5}, {"x": 4.0}]}})

    standard, small = fit(1.), fit(1e-12)
    assert all(d["code"] != "PERFECT_FIT" for d in small.diagnostics)
    for left, right in zip(standard.values["coefficients"], small.values["coefficients"]):
        assert right["estimate"] / 1e-12 == pytest.approx(left["estimate"])
        assert right["statistic"] == pytest.approx(left["statistic"])
        assert right["p"] == pytest.approx(left["p"])
        assert [x/1e-12 for x in right["interval"]["bounds"]] == pytest.approx(left["interval"]["bounds"])
    assert [p["extrapolation"] for p in small.values["predictions"]] == [False, True]


def test_prediction_numeric_types(project, table):
    tid = table(["x", "y"], [[0., 1.], [1., 3.], [2., 2.], [3., 4.]])
    with pytest.raises(AetherStatsError):
        analyze(project, {"method": "regression.ols", "table_id": tid,
                          "roles": {"response": "y", "predictors": ["x"]},
                          "parameters": {"predictions": [{"x": "1.5"}]}})


def test_one_declared_descriptive_group(project, table):
    tid = table(["x", "g"], [[1., "A"], [2., "A"], [3., "A"]], ["float64", "string"])
    result = analyze(project, {"method": "descriptive.grouped", "table_id": tid,
                               "roles": {"response": "x", "group": "g"},
                               "parameters": {"order": ["A"]}})
    assert len(result.values["groups"]) == 1
    assert result.values["groups"][0]["values"]["mean"] == 2.
