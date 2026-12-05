import csv
import io
import math
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from ..canonical import canonical, sha256
from ..contracts import ColumnSchema
from ..errors import AetherStatsError, require

MAX_BYTES = 100 * 1024**2
MAX_ROWS = 1_000_000
MAX_COLS = 128
MAX_MEMORY = 512 * 1024**2


def parse_cell(text, col, decimal="."):
    try:
        if col.type == "float64":
            value = float(text.replace(decimal, ".") if decimal != "." else text)
            require(math.isfinite(value), "Nonfinite input", "INVALID_DATA", col.id)
            return value
        if col.type == "int64":
            require(text.strip() == text and text.lstrip("+-").isascii() and
                    text.lstrip("+-").isdigit(), "Invalid integer", "INVALID_DATA", col.id)
            value = int(text)
            require(-(2**63) <= value < 2**63, "Integer outside int64", "INVALID_DATA", col.id)
            return value
        if col.type == "bool":
            require(text in {"true", "false"}, "Boolean requires true/false", "INVALID_DATA", col.id)
            return text == "true"
        if col.type == "datetime_utc":
            timestamp = datetime.fromisoformat(text)
            require(timestamp.tzinfo is not None, "Datetime timezone required", "INVALID_DATA", col.id)
            return timestamp.astimezone(UTC).isoformat()
        if col.type == "category":
            require(text in col.levels, "Unknown categorical level", "INVALID_DATA", col.id)
        require(len(text) <= 100_000, "Cell size limit", "RESOURCE_LIMIT")
        return text
    except (ValueError, OverflowError) as e:
        raise AetherStatsError("INVALID_DATA", "Cell does not match declared type", field=col.id) from e


def schema_columns(schema):
    require(isinstance(schema, list) and 0 < len(schema) <= MAX_COLS, "Invalid schema dimensions")
    try:
        cols = [c if isinstance(c, ColumnSchema) else ColumnSchema.model_validate(c) for c in schema]
    except ValidationError as e:
        raise AetherStatsError('INVALID_SCHEMA','Column schema failed validation') from e
    require(len({c.id for c in cols}) == len(cols), "Duplicate column IDs")
    require(len({c.source_name or c.label for c in cols}) == len(cols), "Duplicate source names")
    return cols


def store_table(project, cols, rows, row_ids, *, source=None, ancestry=None):
    require(len(rows)*(len(cols)*64+128) <= MAX_MEMORY, "Estimated table memory budget", "RESOURCE_LIMIT")
    require(len(rows) == len(row_ids) <= MAX_ROWS and len(set(row_ids)) == len(row_ids),
            "Row ID count/uniqueness mismatch")
    out = io.StringIO(newline="")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow([c.id for c in cols])
    mask = []
    for row in rows:
        require(len(row) == len(cols), "Row width mismatch")
        for value, col in zip(row, cols):
            if value is None:
                require(col.nullable, "Missing required cell", "INVALID_DATA", col.id)
                continue
            if col.type in {"float64", "int64"}:
                require(type(value) in ({int, float} if col.type == "float64" else {int}),
                        "Typed numeric payload expected", "INVALID_DATA", col.id)
            elif col.type == "bool":
                require(type(value) is bool, "Typed Boolean payload expected", "INVALID_DATA", col.id)
            else:
                require(isinstance(value, str), "Typed text payload expected", "INVALID_DATA", col.id)
            parse_cell(str(value).lower() if type(value) is bool else str(value), col)
        mask.append([v is not None for v in row])
        writer.writerow(["" if v is None else (str(v).lower() if type(v) is bool else v) for v in row])
    payload = out.getvalue().encode("utf-8")
    require(len(payload) <= MAX_BYTES, "Table size limit", "RESOURCE_LIMIT")
    value = {"schema_version": "1.0", "columns": [c.to_dict() for c in cols],
             "row_count": len(rows), "row_ids": row_ids, "payload": project.put_bytes(payload),
             "validity": project.put_bytes(canonical(mask)), "source": source or {}, "ancestry": ancestry or []}
    return project.publish("tables", value)


def import_table(project, file, schema, *, delimiter=",", decimal=".", missing_tokens=None,
                 retain_original=False):
    require(len(delimiter) == 1 and decimal in {".", ","} and delimiter != decimal,
            "Invalid delimiter/decimal convention")
    path = Path(file)
    require(path.is_file(),'Input CSV not found','NOT_FOUND')
    require(path.stat().st_size <= MAX_BYTES, "Input file too large", "RESOURCE_LIMIT")
    data = path.read_bytes()
    cols = schema_columns(schema)
    tokens = ["NA", "N/A", "NULL"] if missing_tokens is None else missing_tokens
    require(isinstance(tokens, list) and all(isinstance(x, str) for x in tokens), "Invalid missing tokens")
    try:
        reader = csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""), delimiter=delimiter, strict=True)
        header = next(reader)
        require(len(set(header)) == len(header), "Duplicate CSV headers", "INVALID_DATA")
        require(header == [c.source_name or c.label for c in cols], "Headers do not match explicit schema",
                "INVALID_DATA")
        rows = []
        for i, row in enumerate(reader):
            require(i < MAX_ROWS and len(row) <= MAX_COLS, "CSV shape limit", "RESOURCE_LIMIT")
            require(len(data)*3+(i+1)*(len(cols)*64+128) <= MAX_MEMORY,
                    "Estimated import memory budget", "RESOURCE_LIMIT")
            require(len(row) == len(cols), "CSV row width mismatch", "INVALID_DATA")
            values: list[Any] = []
            for text, col in zip(row, cols):
                if text in tokens:
                    require(col.nullable, "Missing value in nonnullable column", "INVALID_DATA", col.id)
                    values.append(None)
                else:
                    values.append(parse_cell(text, col, decimal))
            rows.append(values)
    except (UnicodeError, csv.Error, StopIteration) as e:
        raise AetherStatsError("INVALID_DATA", "Malformed UTF-8 CSV") from e
    source = {"sha256": sha256(data), "media_type": "text/csv", "delimiter": delimiter,
              "decimal": decimal, "missing_tokens": tokens}
    if retain_original:
        source["original"] = project.put_bytes(data)
    return store_table(project, cols, rows, [f"r{i:09d}" for i in range(len(rows))], source=source)


def load_table(project, table_id):
    table = project.get(table_id)
    require(set(table) == {"schema_version", "columns", "row_count", "row_ids", "payload",
                           "validity", "source", "ancestry"} and table["schema_version"] == "1.0",
            "Invalid table schema", "INVALID_DATA")
    cols = schema_columns(table["columns"])
    if "original" in table["source"]:
        project.get_bytes(table["source"]["original"])
    require(type(table["row_count"]) is int and 0 <= table["row_count"] <= MAX_ROWS,
            "Table shape limit", "RESOURCE_LIMIT")
    require(table["row_count"]*(len(cols)*64+128) <= MAX_MEMORY, "Estimated table memory budget", "RESOURCE_LIMIT")
    mask = project.get(table["validity"])
    reader = csv.reader(io.StringIO(project.get_bytes(table["payload"]).decode("utf-8"), newline=""))
    require(next(reader) == [c.id for c in cols], "Table header mismatch", "INVALID_DATA")
    ids = table["row_ids"]
    require(isinstance(mask, list) and isinstance(ids, list)
            and len(mask) == len(ids) == table["row_count"]
            and all(isinstance(x, str) and 0 < len(x) <= 128 for x in ids)
            and len(set(ids)) == len(ids), "Row metadata mismatch")
    rows = []
    for i, row in enumerate(reader):
        require(i < table["row_count"], "Table contains extra rows", "INVALID_DATA")
        valid = mask[i]
        require(isinstance(valid, list), "Validity row must be an array", "INVALID_DATA")
        require(len(row) == len(cols) == len(valid) and all(type(x) is bool for x in valid),
                "Validity shape mismatch")
        values = []
        for text, ok, col in zip(row, valid, cols):
            require(ok or col.nullable, "Invalid null in required column")
            values.append(parse_cell(text, col) if ok else None)
        rows.append(values)
    require(len(rows) == table["row_count"], "Table contains missing rows", "INVALID_DATA")
    return table, cols, rows


def profile_table(project, table_id):
    t, cols, rows = load_table(project, table_id)
    result = []
    for i, col in enumerate(cols):
        vals = [r[i] for r in rows if r[i] is not None]
        item = {"column": col.to_dict(), "valid": len(vals), "missing": len(rows) - len(vals)}
        if vals and col.type in {"float64", "int64"}:
            item.update(min=min(vals), max=max(vals))
        if col.type in {"category", "bool"}:
            levels = col.levels if col.type == "category" else [False, True]
            counts = Counter(vals)
            item["counts"] = [{"level": x, "count": counts[x]} for x in levels]
        result.append(item)
    return {"table_id": table_id, "row_count": t["row_count"], "columns": result}


def transform_table(project, table_id, operation):
    t, cols, rows = load_table(project, table_id)
    require(isinstance(operation, dict) and operation.get("kind") in {"select", "filter", "sort", "complete_cases", "assign_group"},
            "Unsupported structured transform")
    kind = operation["kind"]
    allowed = {"select": {"kind", "columns"}, "filter": {"kind", "column", "operator", "value"},
               "sort": {"kind", "column", "descending"}, "complete_cases": {"kind", "columns"},
               "assign_group":{"kind","column","assignments"}}[kind]
    require(set(operation) <= allowed, "Unknown transform field")
    names = [c.id for c in cols]
    pairs = list(zip(t["row_ids"], rows))
    if kind=='assign_group':
        col=ColumnSchema.model_validate(operation.get('column'))
        require(col.type=='category' and col.id not in names,'New categorical column required')
        assignments=operation.get('assignments')
        require(isinstance(assignments,dict) and set(assignments)==set(t['row_ids']) and
                all(v in col.levels for v in assignments.values()),'Declare a valid group for every row ID')
        return store_table(project,[*cols,col],[row+[assignments[rid]] for rid,row in pairs],t['row_ids'],
                           source=t['source'],ancestry=[*t['ancestry'],{'parent':table_id,'operation':operation}])
    if kind in {"filter", "sort"}:
        require(operation.get("column") in names, "Unknown transform column")
        j = names.index(operation["column"])
        if kind == "sort":
            descending = operation.get("descending", False)
            require(type(descending) is bool, "descending must be boolean")
            pairs.sort(key=lambda z: (z[1][j] is None, z[1][j]), reverse=descending)
        else:
            op = operation.get("operator")
            require(op in {"eq", "ne", "lt", "le", "gt", "ge"}, "Unsupported comparison")
            value = operation.get("value")
            if value is not None:
                text = str(value).lower() if type(value) is bool else str(value)
                value = parse_cell(text, cols[j])
            def keep(v):
                if op == "eq":
                    return v == value
                if op == "ne":
                    return v != value
                if v is None or value is None:
                    return False
                return {"lt": lambda: v < value, "le": lambda: v <= value,
                        "gt": lambda: v > value, "ge": lambda: v >= value}[op]()
            pairs = [p for p in pairs if keep(p[1][j])]
    else:
        selected = operation.get("columns")
        require(isinstance(selected, list) and len(selected) > 0 and len(set(selected)) == len(selected)
                and all(x in names for x in selected), "Unknown or duplicated columns")
        indices = [names.index(x) for x in selected]
        if kind == "complete_cases":
            pairs = [p for p in pairs if all(p[1][j] is not None for j in indices)]
        else:
            cols = [cols[j] for j in indices]
            pairs = [(rid, [row[j] for j in indices]) for rid, row in pairs]
    return store_table(project, cols, [r for _, r in pairs], [rid for rid, _ in pairs],
                       source=t["source"], ancestry=[*t["ancestry"], {"parent": table_id, "operation": operation}])


def export_table(project,table_id,output,*,spreadsheet_safe=False):
    t,cols,rows=load_table(project,table_id)
    output=Path(output)
    out=io.StringIO(newline='')
    writer=csv.writer(out,lineterminator='\n')
    writer.writerow([c.id for c in cols])
    for row in rows:
        values=[]
        for value,col in zip(row,cols):
            if value is None:
                values.append('')
            elif spreadsheet_safe and col.type in {'string','category'} and value.startswith(('=','+','-','@','\t','\r')):
                values.append("'"+value)
            else:
                values.append(str(value).lower() if type(value) is bool else value)
        writer.writerow(values)
    payload=out.getvalue().encode('utf-8')
    output.write_bytes(payload)
    metadata={'schema_version':'1.0','source_table_id':table_id,'representation':'spreadsheet-safe escaped strings' if spreadsheet_safe else 'canonical raw CSV',
              'columns':[c.to_dict() for c in cols],'row_ids':t['row_ids'],'validity':[[v is not None for v in row] for row in rows],
              'sha256':sha256(payload),'missing_policy':'Companion validity mask distinguishes missing from empty string.'}
    output.with_suffix(output.suffix+'.schema.json').write_bytes(canonical(metadata))
    return metadata
