"""Frozen external-oracle evidence is mandatory without a runtime R dependency."""
import hashlib
import json
from pathlib import Path

from scripts.check_r_oracle import main as verify


def test_frozen_base_r_references():
    root=Path(__file__).parents[1]/'fixtures'
    provenance=json.loads((root/'r-4.3.3.provenance.json').read_text(encoding='utf-8'))
    path=root/'r-4.3.3.csv'
    assert hashlib.sha256(path.read_bytes()).hexdigest()==provenance['data_sha256']
    script=Path(__file__).with_name('oracle.R')
    assert hashlib.sha256(script.read_bytes()).hexdigest()==provenance['source_script_sha256']
    verify(path)
