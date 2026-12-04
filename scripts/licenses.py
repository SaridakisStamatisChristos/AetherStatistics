import importlib.metadata as md
import json
import shutil
from pathlib import Path

from lock import RUNTIME, closure

REVIEWED_EXPRESSIONS={'cycler':'BSD-3-Clause','kiwisolver':'BSD-3-Clause','matplotlib':'LicenseRef-Matplotlib (permissive; retained text)',
                      'scipy':'BSD-3-Clause (with retained bundled notices)','patsy':'BSD-2-Clause (with retained bundled notices)',
                      'contourpy':'BSD-3-Clause'}


def main():
    packages = []
    for name, version in sorted(closure(RUNTIME).items()):
        d = md.distribution(name)
        license_files = []
        for f in d.files or []:
            parts = Path(f).parts
            if (any(p.endswith('.dist-info') for p in parts) and any(p.lower() in {'licenses', 'license'} for p in parts)) or Path(f).name.lower().startswith(('license', 'copying', 'notice')):
                src = Path(d.locate_file(f))
                if not src.is_file():
                    continue
                rel = Path(*[p for p in parts if not p.endswith('.dist-info') and p not in {'.', '..'}])
                target = Path('docs/third-party-licenses')/name/rel
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, target)
                license_files.append(str(target).replace('\\', '/'))
        packages.append({'name': name, 'version': version, 'source': f'https://pypi.org/project/{name}/{version}/',
                         'license_expression': d.metadata.get('License-Expression'), 'license_metadata': d.metadata.get('License'),
                         'reviewed_expression':REVIEWED_EXPRESSIONS.get(name,d.metadata.get('License-Expression') or d.metadata.get('License')),
                         'license_files': license_files})
    Path('evidence/sbom.json').write_text(json.dumps({'format': 'aether.dependency.inventory.v1', 'packages': packages}, indent=2), encoding='utf-8')
    lines = ['# Third-party notices', '', 'Runtime dependencies only. Actual installed license texts are retained under docs/third-party-licenses.',
             'Wheel SHA-256 values are in requirements.lock. No FFmpeg, R, browser binary or sibling engine is redistributed.', '', '|Package|Version|Declared license|Text files|', '|---|---|---|---|']
    for p in packages:
        label = (p['reviewed_expression'] or 'REVIEW REQUIRED').split('\n')[0][:140]
        lines.append(f'|{p["name"]}|{p["version"]}|{label}|{len(p["license_files"])}|')
    Path('THIRD_PARTY_NOTICES.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
