import re
from importlib.resources import files

from .canonical import loads
from .contracts import ColumnSchema
from .data.tables import store_table
from .errors import require


def list_examples():
    return [loads(p.read_bytes()) for p in files("aetherstats").joinpath("examples").iterdir()
            if p.name.endswith(".json")]


def load_example(project, example_id):
    require(re.fullmatch(r"EX(0[1-9]|1[0-6])", example_id), "Unknown initial gallery example", "NOT_FOUND")
    path = files("aetherstats").joinpath("examples", example_id+".json")
    example = loads(path.read_bytes())
    spec = dict(example["spec"])
    if "table" in example:
        table = example["table"]
        cols = [ColumnSchema.model_validate(c) for c in table["columns"]]
        tid = store_table(project, cols, table["rows"], [f"example-r{i}" for i in range(len(table["rows"]))],
                          source={"kind": "synthetic", "example_id": example_id})
        spec["table_id"] = tid
    return spec
