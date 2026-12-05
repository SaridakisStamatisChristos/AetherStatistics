"""Exercise the native installer twice and the browser against its installed wheel."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from aetherstats.gallery import load_example
from aetherstats.sdk import analyze, create_project


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--wheelhouse',required=True)
    args=parser.parse_args()
    source=Path(__file__).resolve().parents[1]
    house=Path(args.wheelhouse).resolve()
    wheels=list((source/'dist').glob('aetherstatistics-*.whl'))
    assert len(wheels)==1
    target=house/wheels[0].name
    if target.resolve()!=wheels[0].resolve():
        shutil.copyfile(wheels[0],target)
    with tempfile.TemporaryDirectory(prefix='aether native installer Ω ') as temp:
        root=Path(temp)
        project=create_project(root/'preserved project')
        analyze(project,load_example(project,'EX05'))
        before=(project.path/'project.json').read_bytes()
        environment=root/'application environment'
        if os.name=='nt':
            shell=shutil.which('pwsh') or shutil.which('powershell')
            assert shell,'PowerShell required for Windows installer'
            install=[shell,'-NoProfile','-File',str(source/'install.ps1'),'-Wheelhouse',str(house),
                     '-PythonExe',sys.executable,'-EnvironmentPath',str(environment)]
            python=environment/'Scripts/python.exe'
            wrapper=[shell,'-NoProfile','-File',str(source/'aetherstats.ps1'),'doctor','--json']
        else:
            install=['bash',str(source/'install.sh'),'--wheelhouse',str(house),'--python',sys.executable,
                     '--environment',str(environment)]
            python=environment/'bin/python'
            wrapper=['bash',str(source/'aetherstats.sh'),'doctor','--json']
        env={**os.environ,'PYTHONIOENCODING':'utf-8','PIP_NO_INDEX':'1'}
        env.pop('PYTHONPATH',None)
        for _ in range(2):
            subprocess.run(install,cwd=root,env=env,check=True)
            assert (project.path/'project.json').read_bytes()==before
            assert project.verify()['status']=='verified'
        env['AETHERSTATS_ENV']=str(environment)
        doctor=subprocess.run(wrapper,cwd=root,env=env,capture_output=True,text=True,encoding='utf-8',check=True)
        assert json.loads(doctor.stdout)['scientific_ready']
        subprocess.run([str(python),str(source/'scripts/offline_smoke.py')],cwd=root,env=env,check=True)
        env['AETHERSTATS_TEST_PYTHON']=str(python)
        subprocess.run([sys.executable,'-m','pytest','tests/e2e','-q',
                        '--junitxml=evidence/runs/native-wheel-browser.xml'],cwd=source,env=env,check=True)
        print('Native installer, idempotence, preservation, wrapper and wheel-backed browser: PASS')


if __name__=='__main__':main()
