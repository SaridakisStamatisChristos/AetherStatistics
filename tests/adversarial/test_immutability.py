import pytest

from aetherstats.sdk import analyze, validate_spec


def test_nested_contract_immutability_and_mutable_copy():
    spec,_,_=validate_spec({'method':'distribution.normal','parameters':{'x':[0.,1.]}})
    with pytest.raises(TypeError):spec.parameters['x'].append(2.)
    with pytest.raises(TypeError):spec.parameters.update({'mu':2.})
    result=analyze(None,spec,publish=False)
    with pytest.raises(TypeError):result.values['cdf'][0]=0.
    with pytest.raises(TypeError):result.provenance['rng']['seed']=99
    copy=result.to_dict()
    copy['values']['cdf'][0]=0.
    assert result.values['cdf'][0]==.5
