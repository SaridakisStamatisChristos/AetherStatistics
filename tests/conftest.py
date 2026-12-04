
import pytest

from aetherstats.contracts import ColumnSchema
from aetherstats.data.tables import store_table
from aetherstats.sdk import create_project


@pytest.fixture
def project(tmp_path):
    return create_project(tmp_path / "project with spaces Ω", "Synthetic verification")


@pytest.fixture
def table(project):
    def create(columns, rows, types=None, **options):
        types = types or ["float64"] * len(columns)
        schema = [ColumnSchema(id=c, label=c, type=t, **options.get(c, {})) for c, t in zip(columns, types)]
        return store_table(project, schema, rows, [f"r{i}" for i in range(len(rows))])
    return create
