
import pytest

from aetherstats.data.tables import import_table, profile_table
from aetherstats.errors import AetherStatsError
from aetherstats.sdk import analyze, export_result, replay_project


def test_import_to_replay_without_ui(project,tmp_path):
    f=tmp_path/'workflow.csv'
    f.write_text('v,x,g\n1,0,A\n2,1,A\n3,2,A\n2,3,B\n4,4,B\n6,5,B\n',encoding='utf-8')
    tid=import_table(project,f,[{'id':c,'label':c,'type':t} for c,t in [('v','float64'),('x','float64'),('g','string')]])
    assert profile_table(project,tid)['row_count']==6
    specs=[{'method':'inference.welch_t','table_id':tid,'roles':{'response':'v','group':'g'},'parameters':{'order':['A','B']}},
           {'method':'regression.ols','table_id':tid,'roles':{'response':'v','predictors':['x']}},
           {'method':'bayes.beta_binomial'},
           {'method':'resampling.bootstrap','table_id':tid,'roles':{'x':'v'},'parameters':{'repetitions':100}}]
    for spec in specs:
        result=analyze(project,spec)
        rid=project.put(result.to_dict())
        export_result(project,rid,tmp_path/(rid+'.json'))
    assert project.verify()['status']=='verified'
    assert all(r['numerical_match'] and r['exact_semantic_match'] for r in replay_project(project))
    orphan=project.put({'incomplete':True})
    with pytest.raises(AetherStatsError):export_result(project,orphan,tmp_path/'should-not-exist.json')
    assert not (tmp_path/'should-not-exist.json').exists()
