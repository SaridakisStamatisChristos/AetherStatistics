"""Hash current project artifacts. Manifest excludes itself to avoid recursion."""
import json
import subprocess
from pathlib import Path

from aetherstats.canonical import sha256


def main():
    root=Path(__file__).resolve().parents[1]
    ignored={'.git','.venv','__pycache__','.pytest_cache','.mypy_cache','.ruff_cache','.hypothesis','build','wheelhouse','workspace'}
    entries=[]
    target=root/'evidence/file-manifest.json'
    for path in sorted(root.rglob('*')):
        if not path.is_file() or path==target or set(path.relative_to(root).parts)&ignored or any(p.endswith('.egg-info') for p in path.parts):continue
        data=path.read_bytes()
        entries.append({'path':path.relative_to(root).as_posix(),'bytes':len(data),'sha256':sha256(data)})
    head=subprocess.run(['git','rev-parse','--verify','HEAD'],cwd=root,capture_output=True,text=True,check=False)
    value={'schema_version':'1.0','revision':head.stdout.strip() if head.returncode==0 else 'UNBORN',
           'exclusion':'This manifest itself, local environments, caches, Git internals and temporary build/workspace files.',
           'files':entries}
    target.write_text(json.dumps(value,indent=2),encoding='utf-8')
    print(f'Manifested {len(entries)} actual files')


if __name__=='__main__':main()
