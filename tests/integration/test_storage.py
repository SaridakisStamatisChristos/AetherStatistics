import zipfile

import pytest

from aetherstats.canonical import digest, loads
from aetherstats.data.tables import import_table, load_table, transform_table
from aetherstats.errors import AetherStatsError
from aetherstats.project.bundle import pack, unpack
from aetherstats.sdk import analyze


def test_canonical_rejects_duplicate_nan():
    for value in ['{"x":1,"x":2}', '{"x":NaN}', '{"x":1e999}']:
        with pytest.raises(AetherStatsError):
            loads(value)
    assert digest({"b": 1, "a": 2}) == digest({"a": 2, "b": 1})


def test_csv_mask_and_transform(tmp_path, project):
    f = tmp_path / "data Ω.csv"
    f.write_text('s,n\n"",0\nNA,3\n"Ω,λ",4\n', encoding="utf-8-sig")
    schema = [{"id": "s", "label": "s", "type": "string"}, {"id": "n", "label": "n", "type": "int64"}]
    tid = import_table(project, f, schema)
    assert load_table(project, tid)[2] == [["", 0], [None, 3], ["Ω,λ", 4]]
    sorted_id = transform_table(project, tid, {"kind": "sort", "column": "n", "descending": True})
    assert load_table(project, sorted_id)[0]["row_ids"] == ["r000000002", "r000000001", "r000000000"]
    assert import_table(project, f, schema) == tid
    f.write_text("s,n\nx,1\n", encoding="utf-8")
    assert import_table(project, f, schema) != tid


def test_stale_writer_recovery(project):
    rev = project.manifest()["revision"]
    project.publish("specs", {"method": "distribution.normal"}, expected_revision=rev)
    with pytest.raises(AetherStatsError, match="Manifest changed"):
        project.publish("specs", {"method": "distribution.beta"}, expected_revision=rev)
    assert project.manifest()["revision"] == 1
    assert len(list((project.path / "history").glob("*.json"))) == 1


def test_archive_roundtrip(tmp_path, project, table):
    tid = table(["x"], [[1], [2], [3]])
    analyze(project, {"method": "descriptive.summary", "table_id": tid, "roles": {"x": "x"}})
    archive = tmp_path / "project.zip"
    pack(project, archive)
    new = unpack(archive, tmp_path / "clean")
    assert new.manifest() == project.manifest()
    assert new.verify()["status"] == "verified"


def test_committed_demo_fixture(tmp_path):
    import shutil
    from pathlib import Path

    from aetherstats.project.store import Project
    source=Path(__file__).parents[1]/'fixtures/demo-project'
    shutil.copytree(source,tmp_path/'demo')
    assert Project(tmp_path/'demo').verify()['status']=='verified'


@pytest.mark.parametrize("name", ["../escape", "C:/escape", "objects/CON", "objects/x.zip", "objects/x.", "objects\\x"])
def test_archive_rejects_unsafe(tmp_path, name):
    archive = tmp_path / "bad.zip"
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr(name, b"evil")
    with pytest.raises(AetherStatsError):
        unpack(archive, tmp_path / "output")
    assert not (tmp_path / "output").exists()
