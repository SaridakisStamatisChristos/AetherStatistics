import numpy as np
from hypothesis import given, settings
from hypothesis import strategies as st

from aetherstats.rng import generator
from aetherstats.sdk import analyze


@given(st.integers(0, 2**64-1), st.integers(0, 100))
@settings(max_examples=30, derandomize=True)
def test_rng_identity(seed, rep):
    assert np.array_equal(generator(seed, "bootstrap", rep).random(10), generator(seed, "bootstrap", rep).random(10))
    assert not np.array_equal(generator(seed, "bootstrap", rep).random(10), generator(seed, "bootstrap", rep+1).random(10))


@given(st.floats(-100, 100, allow_nan=False, allow_infinity=False), st.floats(.01, 100, allow_nan=False))
@settings(max_examples=25, derandomize=True)
def test_normal_roundtrip(mu, sigma):
    q = [.000001, .01, .5, .99, .999999]
    r = analyze(None, {"method": "distribution.normal", "parameters": {"mu": mu, "sigma": sigma, "q": q}}, publish=False)
    s = analyze(None, {"method": "distribution.normal", "parameters": {"mu": mu, "sigma": sigma, "x": r.values["quantiles"]}}, publish=False)
    assert np.allclose(s.values["cdf"], q, atol=1e-12, rtol=1e-10)


def test_mc_batch_invariance():
    results = [analyze(None, {"method": "experiment.monte_carlo", "parameters": {"repetitions": 64, "batch_size": b}}, publish=False).values
               for b in [1, 7, 64]]
    assert results[0] == results[1] == results[2]


def test_rng_golden_locked_version():
    import json
    from pathlib import Path
    fixture=json.loads((Path(__file__).parents[1]/'reference/rng-golden.json').read_text(encoding='utf-8'))
    assert fixture['numpy']==np.__version__
    for stage,raw in fixture['raw_uint64'].items():
        assert generator(fixture['seed'],stage).bit_generator.random_raw(5).tolist()==raw
