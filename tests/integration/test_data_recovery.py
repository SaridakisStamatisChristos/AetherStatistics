
import pytest

from aetherstats.canonical import canonical
from aetherstats.data.tables import import_table, profile_table
from aetherstats.errors import AetherStatsError
from aetherstats.sdk import analyze, open_project


def test_10k_explicit_population(project,tmp_path):
    file=tmp_path/'10k.csv'
    file.write_text('x\n'+''.join('NA\n' if i%10==0 else f'{i}\n' for i in range(10000)),encoding='utf-8')
    tid=import_table(project,file,[{'id':'x','label':'x','type':'float64'}])
    profile=profile_table(project,tid)
    assert profile['columns'][0]['valid']==9000 and profile['columns'][0]['missing']==1000
    result=analyze(project,{'method':'descriptive.summary','table_id':tid,'roles':{'x':'x'},'missing_policy':'drop_complete_cases'})
    assert result.counts['included']==9000 and len(result.counts['excluded_row_ids'])==1000


def test_shifted_empty_single_and_all_missing(table,project):
    tid=table(['x'],[[1e12+i] for i in [1,2,3,4]])
    r=analyze(project,{'method':'descriptive.summary','table_id':tid,'roles':{'x':'x'}})
    assert r.values['variance_sample']==pytest.approx(5/3,rel=1e-14)
    for rows in [[],[[None]],[[1.]]]:
        tid=table(['x'],rows)
        r=analyze(project,{'method':'descriptive.summary','table_id':tid,'roles':{'x':'x'},'missing_policy':'drop_complete_cases'})
        if rows==[[1.]]:assert r.values['variance_sample']['state']=='undefined'
        else:assert r.status=='not_estimable'


def test_atomic_crash_preserves_manifest(project,monkeypatch):
    import aetherstats.project.store as module
    before=project.manifest()
    replace=module.os.replace
    def fail_manifest(src,dst):
        if str(dst).endswith('project.json'):raise OSError('injected pre-publication failure')
        return replace(src,dst)
    monkeypatch.setattr(module.os,'replace',fail_manifest)
    with pytest.raises(OSError):project.publish('specs',{'method':'distribution.normal'})
    assert project.manifest()==before
    assert not (project.path/'.writer.lock').exists()


def test_corrupt_hash_and_future_version(project):
    oid=project.put({'value':1})
    project.object_path(oid).write_bytes(b'changed')
    with pytest.raises(AetherStatsError,match='hash mismatch'):project.get(oid)
    path=project.path/'project.json'
    original=path.read_bytes()
    value=project.manifest();value['schema_version']='2.0'
    path.write_bytes(canonical(value))
    future=path.read_bytes()
    with pytest.raises(AetherStatsError,match='Unsupported project version'):open_project(project.path)
    assert path.read_bytes()==future
    path.write_bytes(original)
