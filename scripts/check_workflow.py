"""Parse the actual workflow before submitting it to GitHub."""
from pathlib import Path

import yaml


def main():
    value=yaml.safe_load(Path('.github/workflows/ci.yml').read_text(encoding='utf-8'))
    assert isinstance(value,dict) and {'on','jobs'}<=value.keys()
    assert set(value['on'])=={'push','pull_request','workflow_dispatch'}
    for name,job in value['jobs'].items():
        assert isinstance(job.get('steps'),list),name
        for step in job['steps']:
            if 'run' in step:
                assert isinstance(step['run'],str),step
    print('Workflow YAML and command strings: PASS')


if __name__=='__main__':main()
