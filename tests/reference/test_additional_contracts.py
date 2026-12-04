import numpy as np
import pytest

from aetherstats.registry import build_registry
from aetherstats.sdk import analyze


@pytest.mark.parametrize('family',list(build_registry().methods.keys()))
def test_every_registered_schema_has_explicit_boundary(family):
    m=build_registry().get(family)
    assert m.parameters.model_json_schema()['additionalProperties'] is False
    assert m.roles is not None and m.reference.startswith('https://')


@pytest.mark.parametrize('family,params',[
    ('normal',{}),('uniform',{}),('exponential',{}),('student_t',{}),('chi_square',{}),('f',{}),('beta',{}),('gamma',{})])
def test_all_continuous_cdf_quantile_monotonic(family,params):
    q=np.linspace(.000001,.999999,101).tolist()
    a=analyze(None,{'method':'distribution.'+family,'parameters':{**params,'q':q}},publish=False).values
    b=analyze(None,{'method':'distribution.'+family,'parameters':{**params,'x':a['quantiles']}},publish=False).values
    assert np.all(np.diff(b['cdf'])>=0)
    assert b['cdf']==pytest.approx(q,abs=1e-10,rel=1e-9)


@pytest.mark.parametrize('family,params',[
    ('bernoulli',{'p':0.}),('bernoulli',{'p':1.}),('binomial',{'n':0,'p':.5}),
    ('binomial',{'n':3,'p':0.}),('binomial',{'n':3,'p':1.}),('poisson',{'rate':0.})])
def test_degenerate_discrete_and_floor(family,params):
    a=analyze(None,{'method':'distribution.'+family,'parameters':{**params,'x':[0.,1.,2.,3.],'q':[0.,.5,1.],'sample_size':20}},publish=False).values
    assert sum(a['probability'])==pytest.approx(1,abs=1e-15)
    assert len(set(a['samples']))==1
    b=analyze(None,{'method':'distribution.'+family,'parameters':{**params,'x':[.5,1.5,2.5]}},publish=False).values
    assert b['cdf']==a['cdf'][:3] and b['probability']==[0.,0.,0.]


def test_rng_no_global_mutation_and_event_boundary():
    np.random.seed(123)
    before=np.random.get_state()
    a=analyze(None,{'method':'distribution.normal','seed':1,'parameters':{'sample_size':20}},publish=False)
    b=analyze(None,{'method':'distribution.normal','seed':2,'parameters':{'sample_size':20}},publish=False)
    after=np.random.get_state()
    assert np.array_equal(before[1],after[1]) and before[2:]==after[2:]
    assert a.values['samples']!=b.values['samples'] and a.values['probability']==b.values['probability']
    r=analyze(None,{'method':'experiment.monte_carlo','parameters':{'estimator':'event_probability','threshold':-1.,'repetitions':100}},publish=False)
    assert r.values['estimate']==0 and r.values['event_interval']['bounds'][1]>0
