import stat
import time
import zipfile

import pytest
from fastapi.testclient import TestClient

from aetherstats.api.app import create_app
from aetherstats.api.jobs import Jobs
from aetherstats.canonical import canonical
from aetherstats.errors import AetherStatsError
from aetherstats.project.bundle import unpack
from aetherstats.sdk import create_project


def test_zip_case_and_symlink(tmp_path):
    for name in ['collision','symlink']:
        archive=tmp_path/(name+'.zip')
        with zipfile.ZipFile(archive,'w') as z:
            if name=='collision':
                z.writestr('project.json',b'{}')
                z.writestr('PROJECT.JSON',b'{}')
            else:
                i=zipfile.ZipInfo('project.json');i.create_system=3;i.external_attr=(stat.S_IFLNK|0o777)<<16
                z.writestr(i,b'/etc/passwd')
        with pytest.raises(AetherStatsError):unpack(archive,tmp_path/name)
        assert not (tmp_path/name).exists()


def test_worker_death_and_restart(tmp_path):
    project=create_project(tmp_path/'p')
    jobs=Jobs(tmp_path)
    try:
        job=jobs.submit(project,'test',{'method':'experiment.monte_carlo','parameters':{'repetitions':100000}})
        jid=job['id']
        for _ in range(100):
            with jobs.lock:
                process=jobs.runtime.get(jid,{}).get('process')
            if process is not None:break
            time.sleep(.02)
        assert process is not None
        process.terminate();process.join(timeout=3)
        for _ in range(100):
            if jobs.get(jid)['state']=='failed':break
            time.sleep(.02)
        assert jobs.get(jid)['state']=='failed'
        assert project.manifest()['results']==[]
    finally:jobs.close()
    stale={'id':'a'*32,'state':'running','completed':2,'planned':10,'project_id':'test','spec':{}}
    (tmp_path/'jobs'/('a'*32+'.json')).write_bytes(canonical(stale))
    jobs=Jobs(tmp_path)
    try:assert jobs.get('a'*32)['state']=='interrupted'
    finally:jobs.close()


def test_api_duplicate_json_and_resource_bound(tmp_path,monkeypatch):
    import aetherstats.api.app as module
    monkeypatch.setattr(module,'MAX_BYTES',1024)
    with TestClient(create_app(tmp_path,origin='http://testserver')) as client:
        client.headers['X-Aether-Token']=client.get('/api/v1/session').json()['token']
        assert client.post('/api/v1/projects',content='{"title":"A","title":"B"}',headers={'Content-Type':'application/json'}).status_code==400
        assert client.post('/api/v1/projects',content='{"title":NaN}',headers={'Content-Type':'application/json'}).status_code==400
        assert client.post('/api/v1/projects',content=b'x',headers={'Content-Length':str(2*1024*1024)}).status_code==413
        assert client.get('/api/v1/projects/../objects').status_code in {404,422}
