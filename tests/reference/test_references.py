"""Independent exact arithmetic/identities against the public production registry."""
from fractions import Fraction as Q
from math import comb, erfc, exp, sqrt

import numpy as np
import pytest

from aetherstats.sdk import analyze


def run(project, method, parameters=None, table_id=None, roles=None):
    return analyze(project, {"method": method, "parameters": parameters or {},
                             "table_id": table_id, "roles": roles or {}}).values


def test_R01(table, project):
    tid = table(["x"], [[1], [2], [3], [4]])
    r = run(project, "descriptive.summary", table_id=tid, roles={"x": "x"})
    assert r["mean"] == 2.5
    assert r["variance_sample"] == float(Q(5, 3))
    assert r["variance_population"] == 1.25
    assert r["quantiles"] == {"0.25": 1.75, "0.5": 2.5, "0.75": 3.25}
    fitted=run(project,'distribution.fit',{},tid,{'x':'x'})
    assert fitted['parameters']['mu']==2.5
    assert fitted['parameters']['sigma']==pytest.approx(sqrt(1.25),rel=1e-14)
    exponential=run(project,'distribution.fit',{'family':'exponential'},tid,{'x':'x'})
    assert exponential['parameters']['rate']==.4


def test_R02_R03_R04(project):
    normal = run(project, "distribution.normal", {"x": [0, 8]})
    assert normal["cdf"][0] == .5
    assert normal["sf"][1] == pytest.approx(erfc(8/sqrt(2))/2, rel=1e-13, abs=0)
    exponential = run(project, "distribution.exponential", {"rate": 2., "x": [1]})
    assert exponential["sf"][0] == pytest.approx(exp(-2), abs=1e-14)
    assert exponential["mean"] == .5 and exponential["variance"] == .25
    binomial = run(project, "distribution.binomial", {"n": 3, "p": .25, "x": [0, 1, 2, 3]})
    assert binomial["probability"] == pytest.approx([27/64, 27/64, 9/64, 1/64], abs=1e-15)
    poisson = run(project, "distribution.poisson", {"rate": 0., "x": [0, 1]})
    assert poisson["probability"] == [1, 0]


def test_R05(table, project):
    tid = table(["v", "g"], [[x, "A"] for x in [1, 2, 3]] + [[x, "B"] for x in [2, 4, 6]], ["float64", "string"])
    r = run(project, "inference.welch_t", {"order": ["A", "B"]}, tid, {"response": "v", "group": "g"})
    assert r["estimate"] == -2
    assert r["se"] == pytest.approx(sqrt(5/3))
    assert r["statistic"] == pytest.approx(-2/sqrt(5/3))
    assert r["df"] == pytest.approx(50/17)
    # Independent mpmath incomplete beta representation of the t tail.
    import mpmath as mp
    mp.mp.dps = 60
    df, t = mp.mpf(50)/17, -2/mp.sqrt(mp.mpf(5)/3)
    probability = mp.betainc(df/2, mp.mpf('.5'), 0, df/(df+t*t), regularized=True)
    assert r["p"] == pytest.approx(float(probability), rel=1e-12)


def test_R06(table, project):
    tid = table(["a", "b", "key"], [[3, 2, "c"], [5, 3, "a"], [7, 4, "b"]], ["float64", "float64", "string"])
    r = run(project, "inference.paired_t", {}, tid, {"x": "a", "y": "b", "key": "key"})
    assert r["estimate"] == 2 and r["df"] == 2
    assert r["statistic"] == pytest.approx(2*sqrt(3))
    assert r["p"] == pytest.approx(1-sqrt(6/7), rel=1e-12)
    one=run(project,'inference.one_sample_t',{},tid,{'x':'a'})
    assert one['estimate']==5 and one['statistic']==pytest.approx(5*sqrt(3)/2)


def test_R07_R08(project):
    assert run(project, "inference.binomial", {"k": 8, "n": 10})["p"] == 112/1024
    counts = [[10, 20], [20, 10]]
    chi = run(project, "inference.chi_square", {"counts": counts})
    assert chi["statistic"] == pytest.approx(20/3)
    assert chi["expected"] == [[15, 15], [15, 15]]
    fisher = run(project, "inference.fisher", {"counts": counts})
    expected = sum(Q(comb(30, k)**2, comb(60, 30)) for k in range(31) if comb(30, k)**2 <= comb(30, 10)**2)
    assert fisher["p"] == pytest.approx(float(expected), rel=1e-12)


def test_R09_R10(table, project):
    tid = table(["v", "g"], [[x, "A"] for x in [0, 1, 2]] + [[x, "B"] for x in [2, 3, 4]], ["float64", "string"])
    r = run(project, "inference.anova", {"order": ["A", "B"]}, tid, {"response": "v", "group": "g"})
    assert r["statistic"] == 6 and r["df"] == [1, 4] and r["eta_squared"] == .6
    for proc, expected in [("holm", [.04, .09, .09, .20]), ("bh", [.04, 4/75, 4/75, .20])]:
        r = run(project, "inference.multiplicity", {"p_values": [.01, .04, .03, .20],
                "hypothesis_ids": ["a", "b", "c", "d"], "procedure": proc})
        assert [x["adjusted_p"] for x in r["hypotheses"]] == pytest.approx(expected, abs=1e-12)
    pooled=run(project,'inference.pooled_t',{'order':['A','B']},tid,{'response':'v','group':'g'})
    assert pooled['df']==4 and pooled['statistic']==pytest.approx(-sqrt(6))
    corr_tid=table(['x','y'],[[1,3],[1,2],[2,2],[3,1]])
    spearman=run(project,'inference.spearman',{},corr_tid,{'x':'x','y':'y'})
    assert spearman['estimate']==pytest.approx(-5/6,abs=1e-14)
    assert spearman['p']==pytest.approx(1/6,abs=1e-14)


def test_R11(table, project):
    tid = table(["x", "y"], [[0, 1], [1, 3], [2, 2], [3, 4]])
    r = run(project, "regression.ols", {"predictions": [{"x": 1.5}]}, tid, {"response": "y", "predictors": ["x"]})
    assert [c["estimate"] for c in r["coefficients"]] == pytest.approx([1.3, .8], abs=1e-12)
    assert r["sse"] == pytest.approx(1.8) and r["df"] == 2
    assert r['f_test']['statistic']==pytest.approx(32/9)
    assert r['f_test']['p']==pytest.approx(.2,abs=1e-14)
    assert r['coefficients'][1]['standard_error']==pytest.approx(sqrt(.18))
    pred = r["predictions"][0]
    assert pred["mean"] == pytest.approx(2.5)
    assert np.diff(pred["observation_interval"]["bounds"])[0] > np.diff(pred["mean_interval"]["bounds"])[0]
    assert sum(r["leverage"]) == pytest.approx(2)
    assert np.dot(np.column_stack([np.ones(4), np.arange(4)]).T, r["residuals"]) == pytest.approx([0, 0], abs=1e-12)


def test_R12(table, project):
    tid = table(["x"], [[0], [.25], [1]])
    r = run(project, "descriptive.summary", {}, tid, {"x": "x"})
    assert r["mean"] == float(Q(5, 12)) and r["variance_sample"] == pytest.approx(float(Q(13, 48)))
    r = run(project, "experiment.monte_carlo", {"repetitions": 10000})
    assert abs(r["estimate"]-1/3) <= 5*sqrt(4/45/10000)
    assert r["theoretical_replicate_variance"] == 4/45


def test_R13_R14_R15(table, project):
    r = run(project, "bayes.beta_binomial")
    assert r["posterior_parameters"] == {"a": 9., "b": 6.}
    assert r["posterior_mean"] == .6 and r["posterior_variance"] == .015 and r["predictive_mean"] == 3
    r = run(project, "bayes.gamma_poisson", {"counts": [2, 4], "exposures": [1., 2.], "future_exposure": 3.})
    assert r["posterior_parameters"] == {"shape": 8., "rate": 6.}
    assert r["posterior_mean"] == pytest.approx(4/3) and r["posterior_variance"] == pytest.approx(2/9)
    assert r["predictive_mean"] == pytest.approx(4)
    tid = table(["x"], [[1], [2], [3]])
    r = run(project, "bayes.normal_mean", {}, tid, {"x": "x"})
    assert r["posterior_mean"] == pytest.approx(24/13) and r["posterior_variance"] == pytest.approx(4/13)
    assert r["predictive_variance"] == pytest.approx(17/13)
    first=run(project,'bayes.gamma_poisson',{'counts':[2],'exposures':[1.]})
    second=run(project,'bayes.gamma_poisson',{**first['posterior_parameters'],'counts':[4],'exposures':[2.]})
    assert second['posterior_parameters']=={'shape':8.,'rate':6.}
    prior_only=run(project,'bayes.beta_binomial',{'k':0,'n':0})
    assert prior_only['posterior_mean']==prior_only['prior_mean']


def test_R16(table, project):
    tid = table(["v", "g"], [[1, "A"], [2, "A"], [3, "B"], [4, "B"]], ["float64", "string"])
    r = run(project, "resampling.permutation", {"order": ["A", "B"]}, tid, {"response": "v", "group": "g"})
    assert r["p"] == 1/3 and r["completed_replicates"] == 6 and r["exceedances"] == 2
    paired_tid=table(['a','b','key'],[[1,11,'a'],[2,12,'b'],[3,13,'c']],['float64','float64','string'])
    boot=run(project,'resampling.bootstrap',{'statistic':'mean_difference','paired':True,'repetitions':100},paired_tid,{'x':'a','y':'b','key':'key'})
    assert boot['interval']['bounds']==pytest.approx([-10.,-10.],abs=1e-14)
