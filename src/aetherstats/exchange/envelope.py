from pathlib import Path

from ..canonical import canonical, digest, read_json, sha256
from ..contracts import ColumnSchema
from ..data.tables import load_table, store_table
from ..errors import require


def export(project, object_id, output, format="table-v1"):
    output = Path(output)
    require(not output.exists(), "Exchange destination exists", "CONFLICT")
    if format == "table-v1":
        t, cols, rows = load_table(project, object_id)
        body = {"columns": [c.to_dict() for c in cols], "rows": rows, "row_ids": t["row_ids"],
                "validity": [[v is not None for v in row] for row in rows]}
        schema = "aether.exchange.table.v1"
    else:
        require(format == "result-v1", "Unknown exchange format")
        require(object_id in project.manifest()["results"], "Unknown published result")
        body = project.get(object_id)
        schema = "aether.exchange.result.v1"
    payload = canonical(body)
    envelope = {"schema": schema, "source_system": "AetherStatistics", "source_version": "0.1.0",
                "original_identifier": object_id, "payload": "payload.json", "sha256": sha256(payload),
                "shape": [len(body["rows"]), len(body["columns"])] if format == "table-v1" else None}
    output.mkdir(parents=True)
    (output / "payload.json").write_bytes(payload)
    (output / "manifest.json").write_bytes(canonical(envelope))
    return envelope


def import_envelope(project, source):
    source = Path(source)
    e = read_json(source / "manifest.json")
    require(set(e) == {"schema", "source_system", "source_version", "original_identifier", "payload", "sha256", "shape"},
            "Unknown exchange envelope fields")
    require(e["schema"] in {"aether.exchange.table.v1", "aether.exchange.result.v1"},
            "Unsupported exchange version", "UNSUPPORTED_VERSION")
    require(e["payload"] == "payload.json" and not (source/"payload.json").is_symlink(), "Unsafe relative payload", "UNSAFE_PATH")
    require((source/"payload.json").stat().st_size <= 100*1024**2, "Exchange payload limit", "RESOURCE_LIMIT")
    data = (source/"payload.json").read_bytes()
    require(sha256(data) == e["sha256"], "Exchange hash mismatch", "HASH_MISMATCH")
    body = read_json(source/"payload.json")
    if e["schema"] == "aether.exchange.table.v1":
        require(set(body) == {"columns", "rows", "row_ids", "validity"}, "Unknown exchange table fields")
        require(e["shape"] == [len(body["rows"]), len(body["columns"])], "Exchange shape mismatch")
        require(body["validity"] == [[v is not None for v in row] for row in body["rows"]], "Exchange validity mismatch")
        cols = [ColumnSchema.model_validate(c) for c in body["columns"]]
        return store_table(project, cols, body["rows"], body["row_ids"], source={"exchange": e})
    # Foreign result envelopes are retained as evidence, never advertised as a local executed analysis.
    from ..contracts import AnalysisResult
    result = AnalysisResult.model_validate(body)
    core = {k: v for k, v in body.items() if k not in {"semantic_id", "provenance"}}
    require(digest(core) == result.semantic_id, "Imported result semantic hash mismatch", "HASH_MISMATCH")
    return project.put({"schema": "aether.imported.result.v1", "envelope": e, "result": body})
