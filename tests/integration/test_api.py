import time

from fastapi.testclient import TestClient

from aetherstats.api.app import create_app
from aetherstats.sdk import analyze, open_project


def test_real_process_http_sdk_parity(tmp_path):
    with TestClient(create_app(tmp_path, origin="http://testserver")) as client:
        token = client.get('/api/v1/session').json()['token']
        client.headers['X-Aether-Token'] = token
        assert client.get('/api/v1/health').json() == {'liveness': 'ok'}
        pid = client.post('/api/v1/projects', json={'title': 'HTTP project'}).json()['id']
        spec = {'method': 'distribution.normal', 'parameters': {'x': [0., 8.], 'sample_size': 20}}
        response = client.post('/api/v1/analyses/run', json={'project_id': pid, 'spec': spec})
        assert response.status_code == 200, response.text
        jid = response.json()['id']
        for _ in range(300):
            job = client.get('/api/v1/jobs/'+jid).json()
            if job['state'] in {'succeeded', 'failed'}:
                break
            time.sleep(.05)
        assert job['state'] == 'succeeded', job
        result = client.get('/api/v1/results/'+job['result_id'], params={'project_id': pid}).json()
        direct = analyze(open_project(tmp_path/'projects'/pid), spec, publish=False)
        assert result['semantic_id'] == direct.semantic_id
        assert client.post('/api/v1/jobs/'+jid+'/cancel').status_code == 409
        assert client.get('/api/v1/projects', headers={'X-Aether-Token': ''}).status_code == 403
        assert client.get('/api/v1/health', headers={'Origin': 'http://evil.example'}).status_code == 403
        assert client.get('/api/v1/health', headers={'Host': 'evil.example'}).status_code == 403
        bad={'method':'distribution.uniform','parameters':{'a':2.,'b':1.}}
        assert client.post('/api/v1/analyses/validate',json=bad).status_code==422
        assert client.post('/api/v1/analyses/run',json={'project_id':pid,'spec':bad}).status_code==422


def test_cancel_before_publication(tmp_path):
    with TestClient(create_app(tmp_path, origin="http://testserver")) as client:
        client.headers['X-Aether-Token'] = client.get('/api/v1/session').json()['token']
        pid = client.post('/api/v1/projects', json={'title': 'Cancellation'}).json()['id']
        response = client.post('/api/v1/experiments/run', json={'project_id': pid,
                   'spec': {'method': 'experiment.monte_carlo', 'parameters': {'repetitions': 100000}}})
        jid = response.json()['id']
        assert client.post('/api/v1/jobs/'+jid+'/cancel').status_code == 200
        for _ in range(100):
            job = client.get('/api/v1/jobs/'+jid).json()
            if job['state'] == 'cancelled':
                break
            time.sleep(.05)
        assert job['state'] == 'cancelled'
        assert client.post('/api/v1/jobs/'+jid+'/cancel').status_code == 200
        assert client.get('/api/v1/projects/'+pid).json()['results'] == []


def test_scheduled_animation_is_stored_and_seekable(tmp_path):
    with TestClient(create_app(tmp_path,origin='http://testserver')) as client:
        client.headers['X-Aether-Token']=client.get('/api/v1/session').json()['token']
        pid=client.post('/api/v1/projects',json={'title':'Timeline'}).json()['id']
        specs=client.post('/api/v1/animation-plans/AN03/prepare',json={'project_id':pid,'duration':.1,'fps':24}).json()['specs']
        response=client.post('/api/v1/animations/run',json={'project_id':pid,'settings':{
            'specs':specs,'format':'png','duration':.1,'fps':24,'width':640,'height':480}})
        assert response.status_code==200,response.text
        jid=response.json()['id']
        for _ in range(300):
            job=client.get('/api/v1/jobs/'+jid).json()
            if job['state'] in {'failed','succeeded'}:break
            time.sleep(.05)
        assert job['state']=='succeeded',job
        assert job['completed']==job['planned']==3
        first=client.get(f'/api/v1/jobs/{jid}/frames/0').json()
        again=client.get(f'/api/v1/jobs/{jid}/frames/0').json()
        assert first==again and first['series'][1]['label']=='Posterior'
        assert client.get(job['download']).status_code==200
        assert client.get(f'/api/v1/jobs/{jid}/frames/3').status_code==422
