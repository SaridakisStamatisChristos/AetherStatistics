"""Focused acceptance checks not implied by the earlier aggregate green matrix."""
import json
from math import erfc, sqrt

import numpy as np
import pytest
from scipy.integrate import quad

from aetherstats.cli import execute, parser
from aetherstats.data import tables
from aetherstats.errors import AetherStatsError
from aetherstats.registry import build_registry
from aetherstats.rng import generator
from aetherstats.sdk import analyze


def run(method, parameters=None, project=None, table_id=None, roles=None):
    return analyze(project, {'method': method, 'parameters': parameters or {},
                             'table_id': table_id, 'roles': roles or {}}, publish=False)


def test_registry_version_and_cli_sdk_identity(project, tmp_path):
    registry = build_registry()
    with pytest.raises(AetherStatsError, match='Unsupported method version'):
        registry.get('distribution.normal', '2.0')
    spec = {'method': 'distribution.normal', 'parameters': {'sample_size': 7}, 'seed': 123}
    path = tmp_path / 'spec.json'
    path.write_text(json.dumps(spec), encoding='utf-8')
    actual = execute(parser().parse_args(['analyze', str(project.path), str(path)]))['result']
    assert actual['semantic_id'] == analyze(project, spec, publish=False).semantic_id


def test_single_cell_identity_and_filter_preserves_rows(project, tmp_path):
    path = tmp_path / 'data.csv'
    schema = [{'id': 'x', 'label': 'x', 'type': 'int64'}]
    path.write_text('x\n1\n2\n3\n', encoding='utf-8')
    a = tables.import_table(project, path, schema)
    assert tables.import_table(project, path, schema) == a
    path.write_text('x\n1\n4\n3\n', encoding='utf-8')
    b = tables.import_table(project, path, schema)
    assert a != b
    subset = tables.transform_table(project, b, {'kind': 'filter', 'column': 'x', 'operator': 'gt', 'value': 2})
    data, _, rows = tables.load_table(project, subset)
    assert data['row_ids'] == ['r000000001', 'r000000002'] and rows == [[4], [3]]


@pytest.mark.parametrize('kind,value', [('float64', 'inf'), ('float64', 'NaN'), ('int64', str(2**63))])
def test_explicit_import_rejects_bad_values(project, tmp_path, kind, value):
    path = tmp_path / 'invalid.csv'
    path.write_text('x\n' + value + '\n', encoding='utf-8')
    before = project.manifest()
    with pytest.raises(AetherStatsError):
        tables.import_table(project, path, [{'id': 'x', 'label': 'x', 'type': kind}])
    assert project.manifest() == before


def test_file_budget_checked_before_read(project, tmp_path, monkeypatch):
    path = tmp_path / 'large.csv'
    path.write_text('x\n123456789\n', encoding='utf-8')
    monkeypatch.setattr(tables, 'MAX_BYTES', 4)
    with pytest.raises(AetherStatsError, match='Input file too large'):
        tables.import_table(project, path, [{'id': 'x', 'label': 'x', 'type': 'int64'}])


def test_rng_reordering_and_boundaries():
    expected = {i: generator(123, 'monte_carlo', i).random(7) for i in [0, 1, 7, 64]}
    for i in [64, 0, 7, 1]:
        assert np.array_equal(generator(123, 'monte_carlo', i).random(7), expected[i])
    for seed, stage, replicate in [(-1, 'sample', 0), (2**64, 'sample', 0), (0, 'unknown', 0),
                                   (0, 'sample', -1), (0, 'sample', 2**32)]:
        with pytest.raises(AetherStatsError):
            generator(seed, stage, replicate)


def test_continuous_tail_and_singular_moments():
    v = run('distribution.normal', {'interval': [8, 9], 'x': [8, 9]}).values
    expected = (erfc(8/sqrt(2)) - erfc(9/sqrt(2))) / 2
    assert v['interval_probability'] == pytest.approx(expected, rel=1e-12, abs=0)
    def density(x):
        return run('distribution.uniform', {'x': [x]}).values['probability'][0]
    assert quad(density, 0, 1)[0] == pytest.approx(1, abs=1e-7)
    v = run('distribution.beta', {'a': .5, 'b': .5, 'x': [0, .5, 1]}).values
    assert v['probability_states'] == ['singular_endpoint', 'finite', 'singular_endpoint']
    v = run('distribution.student_t', {'df': .5}).values
    assert isinstance(v['mean'], dict) and isinstance(v['variance'], dict)


def test_discrete_quantile_and_interval():
    v = run('distribution.binomial', {'n': 3, 'p': .25, 'x': [0, 1, 2, 3],
                                     'q': [.1, .6, .9, .99], 'sample_size': 50, 'interval': [1, 2]}).values
    assert sum(v['probability']) == pytest.approx(1, abs=1e-12)
    assert v['interval_probability'] == pytest.approx(36/64, abs=1e-12)
    for q, x in zip(v['q'], v['quantiles']):
        assert (v['cdf'][int(x)-1] if x else 0) < q <= v['cdf'][int(x)]
    assert all(0 <= x <= 3 and type(x) is int for x in v['samples'])
    empty = run('distribution.binomial', {'n': 3, 'interval': [1, 2],
                                         'lower_inclusive': False, 'upper_inclusive': False})
    assert empty.values['interval_probability'] == 0


def test_predictive_mass_with_tail_and_interval_type():
    for method in ('bayes.beta_binomial', 'bayes.gamma_poisson'):
        v = run(method).values
        assert sum(v['predictive']['y']) + v['predictive']['omitted_mass'] == pytest.approx(1, abs=1e-12)
        assert v['interval']['kind'] == 'credible'
    for method, params in [('bayes.beta_binomial', {'a': 0}), ('bayes.gamma_poisson', {'exposures': [0], 'counts': [1]})]:
        with pytest.raises(AetherStatsError):
            run(method, params)
