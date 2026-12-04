
import numpy as np
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from aetherstats.errors import AetherStatsError
from aetherstats.methods.descriptive import SummaryOptions, summary
from aetherstats.sdk import analyze, run_sweep


@given(st.lists(st.integers(-10000,10000),min_size=2,max_size=30), st.integers(-100000,100000))
@settings(max_examples=30,derandomize=True)
def test_summary_translation_permutation(xs,shift):
    a=summary({'x':xs},SummaryOptions(),0)['values']
    b=summary({'x':[x+shift for x in reversed(xs)]},SummaryOptions(),0)['values']
    assert b['mean'] == pytest.approx(a['mean']+shift,abs=1e-10)
    assert b['variance_sample'] == pytest.approx(a['variance_sample'],rel=1e-12,abs=1e-10)


def test_welch_sign_scale_and_constant(table,project):
    tid=table(['v','g'],[[1,'A'],[2,'A'],[3,'A'],[2,'B'],[4,'B'],[6,'B']],['float64','string'])
    def run(order):
        return analyze(project,{'method':'inference.welch_t','table_id':tid,'roles':{'response':'v','group':'g'},'parameters':{'order':order}}).values
    a,b=run(['A','B']),run(['B','A'])
    assert a['estimate']==-b['estimate'] and a['p']==b['p']
    assert a['interval']['bounds'] == pytest.approx([-b['interval']['bounds'][1],-b['interval']['bounds'][0]])


def test_paired_long_alignment_and_losses(table,project):
    rows=[[4,'B','b'],[3,'A','a'],[2,'B','a'],[6,'A','b'],[8,'A','c'],[5,'B','c'],[10,'A','unmatched']]
    tid=table(['v','g','key'],rows,['float64','string','string'])
    spec={'method':'inference.paired_t','table_id':tid,'roles':{'response':'v','group':'g','key':'key'},'parameters':{'order':['A','B']}}
    with pytest.raises(AetherStatsError,match='Unmatched'):
        analyze(project,spec)
    spec['parameters']['pairing']='inner'
    result=analyze(project,spec)
    assert result.values['estimate']==2 and result.counts['included_pairs']==3
    assert result.counts['excluded_row_ids']==['r6']
    assert result.values['statistic']==pytest.approx(2*np.sqrt(3))


def test_rank_deficiency_and_unseen_category(table,project):
    tid=table(['x','z','y'],[[0,0,1],[1,1,3],[2,2,2],[3,3,4]])
    spec={'method':'regression.ols','table_id':tid,'roles':{'response':'y','predictors':['x','z']}}
    with pytest.raises(AetherStatsError,match='Rank deficient'):
        analyze(project,spec)
    tid=table(['g','y'],[['A',1],['A',3],['B',2],['B',4]],['category','float64'],g={'levels':['A','B'],'reference':'A'})
    spec={'method':'regression.ols','table_id':tid,'roles':{'response':'y','predictors':['g']},'parameters':{'predictions':[{'g':'C'}]}}
    with pytest.raises(AetherStatsError,match='Unknown prediction category'):
        analyze(project,spec)


def test_sweep_cap_and_replay(project):
    with pytest.raises(AetherStatsError):
        run_sweep(project,{'method':'distribution.normal'},{'mu':list(range(257))})
    rows=run_sweep(project,{'method':'distribution.normal','parameters':{'sample_size':10}},{'mu':[0.,1.]})
    results=[project.get(row['result_id']) for row in rows]
    assert np.array(results[1]['values']['samples'])-np.array(results[0]['values']['samples']) == pytest.approx(np.ones(10))


def test_grouped_empty_level_and_covariance(table,project):
    tid=table(['v','g'],[[1,'A'],[2,'A'],[3,'B'],[4,'B']],['float64','category'],g={'levels':['A','B','C'],'reference':'A'})
    r=analyze(project,{'method':'descriptive.grouped','table_id':tid,'roles':{'response':'v','group':'g'},'parameters':{'order':['A','B','C']}})
    assert r.values['groups'][2]['count']==0 and r.values['groups'][2]['status']=='not_estimable'
    tid=table(['x','y'],[[1,2],[2,4],[3,6],[4,8]])
    r=analyze(project,{'method':'descriptive.covariance','table_id':tid,'roles':{'columns':['x','y']}})
    cov=np.array(r.values['covariance'])
    assert np.array_equal(cov,cov.T) and min(np.linalg.eigvalsh(cov)) >= -1e-12
    assert r.values['pearson'][0][1] == pytest.approx(1)


def test_bootstrap_invalid_strict_and_random_permutation(table,project):
    tid=table(['x','y','k'],[[1,1,'a'],[2,2,'b'],[3,3,'c']],['float64','float64','string'])
    r=analyze(project,{'method':'resampling.bootstrap','table_id':tid,'roles':{'x':'x','y':'y','key':'k'},'parameters':{'statistic':'pearson','repetitions':100}})
    assert r.status=='not_estimable' and r.values['invalid_replicates']>0
    tid=table(['v','g'],[[1,'A'],[2,'A'],[3,'B'],[4,'B']],['float64','string'])
    r=analyze(project,{'method':'resampling.permutation','table_id':tid,'roles':{'response':'v','group':'g'},'parameters':{'order':['A','B'],'exact':False,'repetitions':99}})
    assert r.values['p']>=1/100
