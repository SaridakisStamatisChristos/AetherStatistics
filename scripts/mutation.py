"""Run targeted source mutants in isolated copies. Never modify the working source."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

MUTANTS = [
    ('rate-scale','methods/distributions.py','stats.expon(scale=1 / p.rate)','stats.expon(scale=p.rate)','test_R02_R03_R04'),
    ('welch-df','methods/tests.py','v1*v1/(n1-1)+v2*v2/(n2-1)','v1*v1/n1+v2*v2/n2','test_R05'),
    ('group-sign','methods/tests.py','difference = float(a.mean() - b.mean())','difference = float(b.mean() - a.mean())','test_R05'),
    ('variance-ddof','methods/descriptive.py','ss / (n - 1) if n > 1','ss / n if n > 1','test_R01'),
    ('pair-alignment','sdk.py','if role in result:', 'if role in result and role != "y":','test_R06'),
]


def main():
    reports=[]
    for name,file,before,after,test in MUTANTS:
        with tempfile.TemporaryDirectory(prefix='aether-mutant-') as temp:
            root=Path(temp)
            shutil.copytree('src',root/'src',ignore=shutil.ignore_patterns('__pycache__','*.egg-info'))
            shutil.copytree('tests',root/'tests',ignore=shutil.ignore_patterns('__pycache__'))
            shutil.copy('pyproject.toml',root/'pyproject.toml')
            path=root/'src/aetherstats'/file
            original=path.read_text(encoding='utf-8')
            if before not in original:
                raise RuntimeError('Mutation premise no longer matches source: '+name)
            path.write_text(original.replace(before,after,1),encoding='utf-8')
            env={**os.environ,'PYTHONPATH':str(root/'src'),'PYTHONIOENCODING':'utf-8'}
            run=subprocess.run([sys.executable,'-m','pytest','tests/reference/test_references.py::'+test,'-q'],
                               cwd=root,env=env,capture_output=True,text=True,encoding='utf-8',timeout=60,check=False)
            killed=run.returncode==1 and 'FAILED' in run.stdout
            reports.append({'id':name,'killed':killed,'command':run.args,'output':run.stdout,'exit_code':run.returncode})
            if not killed:
                raise RuntimeError('Mutant survived or test could not execute: '+name+'\n'+run.stdout+run.stderr)
    Path('evidence/runs/mutations.json').write_text(json.dumps(reports,indent=2),encoding='utf-8')
    print(f'{len(reports)}/{len(reports)} targeted scientific mutants killed')


if __name__=='__main__':
    main()
