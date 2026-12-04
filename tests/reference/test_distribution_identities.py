import math

import mpmath as mp
import numpy as np
import pytest

from aetherstats.sdk import analyze


@pytest.mark.parametrize('family,params,mean,variance',[
    ('uniform',{'a':2.,'b':5.},3.5,.75), ('gamma',{'shape':2.,'rate':3.},2/3,2/9),
    ('beta',{'a':2.,'b':3.},.4,.04), ('chi_square',{'df':4.},4.,8.),
    ('student_t',{'df':5.,'location':2.,'scale':3.},2.,15.), ('f',{'df1':5.,'df2':10.},1.25,1.3541666666666667)])
def test_moment_identities(family,params,mean,variance):
    r=analyze(None,{'method':'distribution.'+family,'parameters':params},publish=False).values
    assert r['mean'] == pytest.approx(mean,rel=1e-12)
    assert r['variance'] == pytest.approx(variance,rel=1e-12)


@pytest.mark.parametrize('family,params,support,density',[
    ('normal',{},(-8,8),lambda x: mp.exp(-x*x/2)/mp.sqrt(2*mp.pi)),
    ('exponential',{'rate':2.},(0,20),lambda x: 2*mp.exp(-2*x)),
    ('gamma',{'shape':2.,'rate':3.},(0,20),lambda x: 9*x*mp.exp(-3*x)),
    ('beta',{'a':2.,'b':3.},(0,1),lambda x:12*x*(1-x)**2),
    ('chi_square',{'df':4.},(0,100),lambda x:x*mp.exp(-x/2)/4),
    ('student_t',{'df':5.},(-100,100),lambda x:mp.gamma(3)/(mp.sqrt(5*mp.pi)*mp.gamma(mp.mpf('2.5')))*(1+x*x/5)**-3),
    ('f',{'df1':2.,'df2':4.},(0,10000),lambda x:(1+x/2)**-3),
    ('uniform',{'a':2.,'b':5.},(2,5),lambda x:mp.mpf(1)/3)])
def test_density_against_independent_formulas(family,params,support,density):
    mp.mp.dps=50
    xs=np.linspace(support[0]+.01,support[1]-.01,11).tolist()
    r=analyze(None,{'method':'distribution.'+family,'parameters':{**params,'x':xs}},publish=False).values
    assert r['probability'] == pytest.approx([float(density(mp.mpf(x))) for x in xs],rel=1e-11,abs=1e-300)
    mass=float(mp.quad(density,[support[0],(support[0]+support[1])/2,support[1]]))
    assert abs(mass-1)<1e-7


def test_discrete_inclusivity_and_underflow():
    r=analyze(None,{'method':'distribution.binomial','parameters':{'n':3,'p':.25,'interval':[1.,2.]}},publish=False)
    assert r.values['interval_probability'] == pytest.approx(36/64)
    r=analyze(None,{'method':'distribution.normal','parameters':{'interval':[8.,9.]}},publish=False)
    expected=(math.erfc(8/math.sqrt(2))-math.erfc(9/math.sqrt(2)))/2
    assert r.values['interval_probability'] == pytest.approx(expected,rel=1e-13,abs=0)
    r=analyze(None,{'method':'distribution.beta','parameters':{'a':.5,'b':.5,'x':[0.,1.]}},publish=False)
    assert all(v['state']=='positive_infinity' for v in r.values['probability'])
