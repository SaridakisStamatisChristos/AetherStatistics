import math
import re
from importlib.resources import files

import numpy as np

from ..canonical import loads
from ..contracts import ColumnSchema
from ..data.tables import store_table
from ..errors import require
from ..rng import generator


def animation_plan(project, name, duration=2., fps=24):
    require(re.fullmatch(r"AN0[1-5]", name), "Unknown animation plan")
    config = loads(files('aetherstats').joinpath('examples', 'animations', name+'.json').read_bytes())
    count = math.ceil(duration*fps)
    require(math.isfinite(duration) and duration > 0 and type(fps) is int and 1 <= fps <= 120 and count <= 2000,
            "Timeline budget exceeded", "RESOURCE_LIMIT")
    specs = []
    if name == 'AN01':
        specs = [{'method': 'distribution.normal', 'seed': config['seed'],
                  'parameters': {'mu': float(mu), 'sigma': 1., 'x': np.linspace(-5, 5, 201).tolist()}}
                 for mu in np.linspace(-2, 2, count)]
    elif name == 'AN02':
        specs = [{'method': 'experiment.monte_carlo', 'seed': config['seed'],
                  'parameters': {'repetitions': int(n), 'generator': 'normal', 'estimator': 'mean', 'observations': 30}}
                 for n in np.maximum(2, np.ceil(np.linspace(2, 200, count))).astype(int)]
    elif name == 'AN03':
        observations = config['observations']
        for n in np.floor(np.linspace(0, len(observations), count)).astype(int):
            specs.append({'method': 'bayes.beta_binomial', 'seed': config['seed'],
                          'parameters': {'a': 2., 'b': 3., 'k': sum(observations[:n]), 'n': int(n)}})
    elif name == 'AN04':
        cols = [ColumnSchema(id='v', label='v', type='float64'), ColumnSchema(id='g', label='g', type='string')]
        tid = store_table(project, cols, [[1,'A'],[2,'A'],[3,'B'],[4,'B']], ['a','b','c','d'], source={'kind':'synthetic animation'})
        specs = [{'method':'resampling.permutation','table_id':tid,'roles':{'response':'v','group':'g'},'seed':config['seed'],
                  'parameters':{'order':['A','B'],'exact':False,'repetitions':int(n)}}
                 for n in np.maximum(1, np.ceil(np.linspace(1, 200, count))).astype(int)]
    else:
        x = np.arange(20, dtype=float)
        noise = generator(config['seed']).normal(size=20)
        cols = [ColumnSchema(id='x', label='x', type='float64'), ColumnSchema(id='y', label='y', type='float64')]
        for sigma in np.linspace(.1, 3., count):
            rows = np.column_stack([x, 1+.8*x+sigma*noise]).tolist()
            tid = store_table(project, cols, rows, [f'unit-{i}' for i in range(20)], source={'kind':'synthetic animation','noise_scale':float(sigma)})
            specs.append({'method':'regression.ols','table_id':tid,'roles':{'response':'y','predictors':['x']},'parameters':{}})
    return specs
