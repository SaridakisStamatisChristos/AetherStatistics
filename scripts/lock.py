"""Freeze installed dependency closure and published wheel hashes (acquisition only)."""
import importlib.metadata as md
import json
from pathlib import Path
from urllib.request import urlopen

from packaging.requirements import Requirement

RUNTIME = ['numpy', 'scipy', 'pandas', 'statsmodels', 'matplotlib', 'pydantic', 'fastapi',
           'uvicorn', 'python-multipart', 'threadpoolctl']
DEV = ['pytest', 'hypothesis', 'httpx', 'ruff', 'mypy', 'build', 'playwright', 'psutil',
       'pip-licenses', 'mpmath', 'setuptools', 'wheel', 'pyyaml']


def closure(roots):
    found, pending = {}, list(roots)
    while pending:
        name = pending.pop().lower().replace('_', '-')
        if name in found:
            continue
        dist = md.distribution(name)
        found[name] = dist.version
        for raw in dist.requires or []:
            req = Requirement(raw)
            if req.marker is None or req.marker.evaluate():
                pending.append(req.name)
    return found


def main():
    hashes = {}
    for output, roots in [('requirements.lock', RUNTIME), ('requirements-dev.lock', RUNTIME+DEV)]:
        deps = closure(roots)
        lines = ['# Exact versions; SHA-256 from PyPI release metadata. Wheel-only installation.\n']
        for name, version in sorted(deps.items()):
            key = name+'=='+version
            if key not in hashes:
                with urlopen(f'https://pypi.org/pypi/{name}/{version}/json', timeout=30) as response:
                    info = json.load(response)
                hashes[key] = sorted({f['digests']['sha256'] for f in info['urls']
                                      if f['packagetype'] == 'bdist_wheel' and not f.get('yanked')})
            if not hashes[key]:
                raise RuntimeError('No published wheels for '+key)
            lines.append(key+' \\\n'+''.join('    --hash=sha256:'+h+(' \\\n' if i < len(hashes[key])-1 else '\n')
                                         for i, h in enumerate(hashes[key])))
        Path(output).write_text(''.join(lines), encoding='utf-8')
    Path('locks/published-wheel-hashes.json').write_text(json.dumps(hashes, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
