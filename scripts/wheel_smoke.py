import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--wheelhouse',required=True)
    args=p.parse_args()
    source=Path(__file__).resolve().parents[1]
    house=Path(args.wheelhouse).resolve()
    wheels=list((source/'dist').glob('aetherstatistics-*.whl'))
    assert len(wheels)==1,'Build exactly one package wheel first'
    with tempfile.TemporaryDirectory(prefix='aether clean wheel Ω ') as temp:
        root=Path(temp)
        subprocess.run([sys.executable,'-m','venv',str(root/'env')],check=True)
        python=root/'env'/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
        subprocess.run([str(python),'-m','pip','install','--no-index','--find-links',str(house),
                        '--only-binary=:all:','--require-hashes','-r',str(source/'requirements.lock')],check=True)
        subprocess.run([str(python),'-m','pip','install','--no-index','--no-deps',str(wheels[0])],check=True)
        env={**os.environ,'PYTHONIOENCODING':'utf-8'}
        env.pop('PYTHONPATH',None)
        subprocess.run([str(python),str(source/'scripts/offline_smoke.py')],cwd=root,env=env,check=True)
        program="""import sys,aetherstats; from importlib.resources import files
assert 'fastapi' not in sys.modules
assert 'site-packages' in aetherstats.__file__
assert len([p for p in files('aetherstats').joinpath('examples').iterdir() if p.name.endswith('.json')])==16
assert files('aetherstats').joinpath('web','app.js').is_file()
assert files('aetherstats').joinpath('schemas','AnalysisSpec.json').is_file()
print(aetherstats.__file__)
"""
        subprocess.run([str(python),'-c',program],cwd=root,env=env,check=True)
        clean={**env,'PATH':''}
        doctor=subprocess.run([str(python),'-m','aetherstats','doctor','--json'],cwd=root,env=clean,
                              capture_output=True,text=True,check=True)
        result=json.loads(doctor.stdout)
        assert not result['optional']['ffmpeg'] and not result['optional']['pymc']
        print(json.dumps({'wheel_install':'PASS','python':result['python'],'offline_smoke':'PASS',
                          'outside_checkout':True,'optional_backends_absent':True}))


if __name__=='__main__':main()
