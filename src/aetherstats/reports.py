import csv
import io
import json
from pathlib import Path

from .canonical import canonical
from .errors import require


def display(value):
    if isinstance(value, dict) and value.get("value", 1) is None:
        return f'{value.get("state", "undefined")} ({value.get("reason", "")})'
    if isinstance(value, float):
        return f"{value:.8g}"
    return str(value)


def report(result):
    values = result["values"]
    lines = [f'# {result["method"]}', f'Analysis `{result["spec_hash"]}`',
             f'Inputs: {", ".join(result["input_hashes"]) or "declarative model"}',
             f'Status: {result["status"]}', f'Population counts: {json.dumps(result["counts"])}', ""]
    for key in ("estimate", "posterior_mean", "statistic", "df", "p", "cohen_d", "hedges_g", "eta_squared"):
        if key in values:
            lines.append(f'{key}: {display(values[key])}')
    if "interval" in values:
        ci = values["interval"]
        lines.append(f'{ci["kind"]} interval ({ci["method"]}, level {ci["level"]}): '
                     + ", ".join(display(v) for v in ci["bounds"]))
    p = values.get("p")
    if isinstance(p, (int, float)):
        alpha=values.get('alpha',1-values.get("interval", {}).get("level", .95))
        lines.append(f'{"Reject" if p < alpha else "Do not reject"} the specified null at alpha={alpha:.8g}. '
                     'This does not establish practical importance, equivalence, or causation.')
    lines += ["", "Required assumptions:"] + [f'- {a["text"]}' for a in result["assumptions"]]
    lines += ["", "Diagnostics:"] + [f'- {d["code"]}: {d["message"]}' for d in result["diagnostics"]]
    lines += ["", "References:"] + result["references"]
    lines += ["", "Full unrounded results:", "```json", json.dumps(values, indent=2, ensure_ascii=False), "```"]
    return "\n".join(lines) + "\n"


def flatten(value, prefix=""):
    if isinstance(value, dict):
        for key, v in value.items():
            yield from flatten(v, f"{prefix}.{key}" if prefix else key)
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from flatten(v, f"{prefix}[{i}]")
    else:
        yield prefix, value


def export(result, output, format="json"):
    require(format in {"json", "csv", "md"}, "Unsupported result export")
    if format == "json":
        data = canonical(result)
    elif format == "md":
        data = report(result).encode("utf-8")
    else:
        stream = io.StringIO(newline="")
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["field", "value"])
        writer.writerows(flatten(result))
        data = stream.getvalue().encode("utf-8")
    Path(output).write_bytes(data)
    return str(output)
