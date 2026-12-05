"""One validated computational path shared by SDK, CLI and local HTTP workers."""
import importlib.metadata
import math
import os
import platform
import time
from typing import Any

from pydantic import ValidationError
from threadpoolctl import threadpool_limits

from .canonical import digest, numerical
from .contracts import AnalysisResult, AnalysisSpec
from .data.tables import import_table, load_table, profile_table, transform_table
from .errors import AetherStatsError, require
from .project.store import Project
from .registry import build_registry

__all__ = [
    "analyze",
    "build_plot",
    "compare_results",
    "create_project",
    "exchange_export",
    "exchange_import",
    "export_result",
    "import_table",
    "list_methods",
    "open_project",
    "profile_table",
    "replay_project",
    "run_experiment",
    "transform_table",
    "validate_spec",
    "verify_project",
]


def create_project(path, title="Untitled project"):
    return Project.create(path, title)


def open_project(path):
    return Project(path)


def list_methods():
    return [m.to_dict() for m in build_registry().methods.values()]


def validate_spec(spec):
    try:
        spec = spec if isinstance(spec, AnalysisSpec) else AnalysisSpec.model_validate(spec)
        method, params = build_registry().validate(spec)
        return spec, method, params
    except ValidationError as e:
        raise AetherStatsError("INVALID_SPEC", "Analysis specification failed validation",
                               context={"fields": [list(x["loc"]) for x in e.errors()]}) from e


def scientific_data(project, spec, method, params):
    if spec.table_id is None:
        require(not method.roles or spec.method == "bayes.normal_mean", "This method requires a table snapshot")
        return {"x": []}, {"included": 0, "excluded": 0, "excluded_row_ids": []}
    require(project is not None, "Project handle required for table analysis")
    table, cols, rows = load_table(project, spec.table_id)
    names = [c.id for c in cols]
    roles = spec.roles
    allowed = set(method.roles)
    paired_long = spec.method == "inference.paired_t" and set(roles) == {"response", "group", "key"}
    if paired_long:
        allowed = {"response", "group", "key"}
    if spec.method == "resampling.bootstrap":
        allowed |= {"y", "key"}
        require(params.statistic=='mean' or 'y' in roles,'Bootstrap statistic requires y role')
        require(not(params.paired or params.statistic=='pearson') or 'key' in roles,'Joint bootstrap requires explicit key')
    require(set(roles) <= allowed and (paired_long or all(role in roles for role in method.roles)), "Unknown or missing input role")
    selected: list[str] = []
    for value in roles.values():
        items = [value] if isinstance(value, str) else value
        require(isinstance(items, list) and all(x in names for x in items), "Unknown column in role")
        selected.extend(items)
    indices = sorted({names.index(name) for name in selected})
    ids = table["row_ids"]
    if spec.row_ids is not None:
        require(len(set(spec.row_ids)) == len(spec.row_ids) and set(spec.row_ids) <= set(ids), "Unknown or duplicated row selection")
        selected_ids = set(spec.row_ids)
        pairs = [(rid, row) for rid, row in zip(ids, rows) if rid in selected_ids]
    else:
        pairs = list(zip(ids, rows))
    missing = [rid for rid, row in pairs if any(row[j] is None for j in indices)]
    require(not missing or spec.missing_policy == "drop_complete_cases", "Selected rows contain missing values",
            "MISSING_DATA")
    missing_ids = set(missing)
    included = [(rid, row) for rid, row in pairs if rid not in missing_ids]
    counts = {"input_rows": len(rows), "selected": len(pairs), "included": len(included),
              "excluded": len(missing), "excluded_row_ids": missing}
    result: dict[str, Any] = {"row_ids": [rid for rid, _ in included]}
    def values(role, numeric=True):
        name = roles[role]
        require(isinstance(name, str), "Role requires one column", field=role)
        j = names.index(name)
        col = cols[j]
        if numeric:
            require(col.type in {"float64", "int64"}, "Numeric role cannot silently convert categories/bools", field=role)
        vals = [row[j] for _, row in included]
        if numeric and col.type == "int64":
            require(all(abs(v) <= 2**53 for v in vals), "int64 to float64 would lose precision", "PRECISION_LOSS")
        return vals
    if paired_long:
        order = params.order
        require(len(order) == 2 and len(set(order)) == 2, "Declare two paired group labels")
        j_response, j_group, j_key = (names.index(roles[x]) for x in ("response", "group", "key"))
        require(cols[j_response].type in {"float64", "int64"}, "Paired response must be numeric")
        pair_groups: dict[str, dict] = {g: {} for g in order}
        # Alignment is based on all selected keys; missingness is resolved jointly after alignment.
        for rid, row in pairs:
            g, key = row[j_group], row[j_key]
            require(g in pair_groups and key is not None, "Missing/unknown paired group or key")
            require(key not in pair_groups[g], "Duplicate paired key within group", "DUPLICATE_PAIR")
            pair_groups[g][key] = (rid, row[j_response])
        left, right = pair_groups[order[0]], pair_groups[order[1]]
        unmatched = set(left) ^ set(right)
        require(not unmatched or params.pairing == "inner", "Unmatched paired keys", "UNMATCHED_PAIR")
        common = sorted(set(left) & set(right), key=str)
        complete = [k for k in common if left[k][1] is not None and right[k][1] is not None]
        require(len(complete) == len(common) or spec.missing_policy == "drop_complete_cases", "Missing paired response", "MISSING_DATA")
        a = [left[k][1] for k in complete]
        b = [right[k][1] for k in complete]
        require(all(not(type(v) is int and abs(v)>2**53) for v in a+b), "Paired integer precision loss")
        result.update(x=a, y=b, pair_keys=complete, row_ids=[left[k][0] for k in complete])
        kept = {left[k][0] for k in complete} | {right[k][0] for k in complete}
        excluded = [rid for rid, _ in pairs if rid not in kept]
        counts.update(included=2*len(complete), included_pairs=len(complete), excluded=len(excluded),
                      excluded_row_ids=excluded, unmatched_keys=[str(k) for k in sorted(unmatched,key=str)])
    elif "group" in roles:
        response, group = values("response"), values("group", False)
        order = getattr(params, "order", [])
        require(order and len(order) == len(set(order)) and set(group) <= set(order), "Explicit group order must cover all observed groups")
        groups = [[x for x, g in zip(response, group) if g == level] for level in order]
        require(len(groups) >= (1 if spec.method == "descriptive.grouped" else 2), "Not enough declared groups")
        if spec.method not in {"inference.anova", "descriptive.grouped"}:
            require(len(groups) == 2, "This method requires exactly two groups")
        result.update(groups=groups, x=groups[0])
        if len(groups) > 1:
            result["y"] = groups[1]
    elif "predictors" in roles:
        predictors = roles["predictors"]
        require(isinstance(predictors, list) and 0 < len(predictors) <= 64 and len(set(predictors)) == len(predictors),
                "Predictors must be a nonempty unique list")
        require(roles["response"] not in predictors, "Response cannot also be predictor")
        result.update(response=values("response"), predictor_columns=[cols[names.index(x)] for x in predictors],
                      predictor_rows=[[row[names.index(x)] for x in predictors] for _, row in included])
    elif "columns" in roles:
        selected = roles["columns"]
        require(isinstance(selected, list) and selected, "Matrix columns required")
        require(all(cols[names.index(x)].type in {"float64", "int64"} for x in selected), "Matrix requires numeric columns")
        matrix = [[row[names.index(x)] for x in selected] for _, row in included]
        require(all(not(type(v) is int and abs(v)>2**53) for row in matrix for v in row), "Integer precision loss")
        result.update(matrix=matrix, matrix_columns=selected)
    else:
        for role in ("x", "y"):
            if role in roles:
                result[role] = values(role, spec.method != "descriptive.frequencies")
        if spec.method == "descriptive.frequencies":
            col = cols[names.index(roles["x"])]
            result["levels"] = col.levels if col.type == "category" else list(dict.fromkeys(result["x"]))
        if "key" in roles:
            keys = values("key", False)
            require(len(set(keys)) == len(keys), "Duplicate paired key", "DUPLICATE_PAIR")
            # Wide paired columns share explicit unique row keys; sort makes alignment visible/deterministic.
            order = sorted(range(len(keys)), key=lambda i: str(keys[i]))
            for role in ("x", "y", "row_ids"):
                if role in result:
                    result[role] = [result[role][i] for i in order]
        elif spec.method == "resampling.bootstrap" and (params.paired or params.statistic == "pearson"):
            raise AetherStatsError("INVALID_PARAMETER", "Joint bootstrap requires explicit paired key role")
    result["units"] = {role: cols[names.index(v)].unit for role, v in roles.items() if isinstance(v, str)}
    return result, counts


def analyze(project, spec, *, publish=True, cancel=None, progress=None):
    spec, method, params = validate_spec(spec)
    data, counts = scientific_data(project, spec, method, params)
    data.update(_cancel=cancel, _progress=progress)
    start = time.perf_counter()
    try:
        with threadpool_limits(limits=1):
            raw = method.run(data, params, spec.seed)
    except (ValueError, OverflowError, FloatingPointError) as e:
        raise AetherStatsError('NUMERICAL_FAILURE','Input exceeds the supported numerical regime or shape') from e
    def has_nonfinite(v):
        if hasattr(v,'tolist'):
            return has_nonfinite(v.tolist())
        if isinstance(v,dict):
            return any(has_nonfinite(x) for x in v.values())
        if isinstance(v,(list,tuple)):
            return any(has_nonfinite(x) for x in v)
        return isinstance(v,float) and not math.isfinite(v)
    if has_nonfinite(raw['values']) and not raw['diagnostics']:
        from .methods.common import warning
        raw['diagnostics'].append(warning('NONFINITE_FIELDS','Some mathematical fields are undefined, infinite, or outside floating range; explicit states are retained.'))
        if raw['status']=='ok':
            raw['status']='warning'
    values = numerical(raw["values"])
    if 'p' in values and hasattr(params,'confidence'):
        values['confidence']=params.confidence
        values['alpha']=1-params.confidence
    values["input_units"] = data.get("units", {})
    core = {"schema_version": "1.0", "spec_hash": digest(spec.to_dict()),
            "input_hashes": [spec.table_id] if spec.table_id else [], "method": method.id,
            "method_version": method.version, "status": raw["status"], "values": values,
            "diagnostics": raw["diagnostics"], "counts": counts,
            "assumptions": [{"state": "required", "text": text} for text in method.assumptions],
            "references": [method.reference]}
    versions = {name: importlib.metadata.version(name) for name in ("numpy", "scipy", "pandas", "statsmodels")}
    provenance = {"dependencies": versions, "python": platform.python_version(), "platform": platform.system(),
                  "thread_limit": 1, "blas_environment": {k: os.environ.get(k) for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")},
                  "rng": {"bit_generator": "PCG64", "policy": "SeedSequence(root, spawn_key=(numeric_stage, replicate))", "seed": spec.seed},
                  "elapsed_seconds_observed": time.perf_counter()-start}
    result = AnalysisResult(**core, provenance=provenance, semantic_id=digest(core))
    if publish:
        require(project is not None, "Project required to publish results")
        project.publish("specs", spec.to_dict())
        project.publish("results", result.to_dict())
    return result


def run_experiment(project, spec, **kwargs):
    require(spec.get("method", "").startswith(("experiment.", "resampling.")), "Expected an experiment method")
    return analyze(project, spec, **kwargs)


def run_sweep(project, spec, grid, *, cancel=None, progress=None):
    """Bounded explicit Cartesian sweep. Common streams isolate parameter changes."""
    import itertools
    import math
    require(isinstance(grid, dict) and 0 < len(grid) <= 8 and
            all(isinstance(v, list) and v for v in grid.values()), "Sweep requires bounded nonempty axes")
    require(math.prod(len(v) for v in grid.values()) <= 256, "Sweep cell budget exceeded", "RESOURCE_LIMIT")
    _, method, _ = validate_spec(spec)
    require(set(grid) <= set(method.parameters.model_fields), "Unknown sweep parameter")
    rows: list[dict] = []
    for cell, values in enumerate(itertools.product(*grid.values())):
        if cancel is not None and cancel.is_set():
            raise AetherStatsError("CANCELLED", "Sweep cancelled; completed cells remain immutable",
                                   context={"completed_cells": len(rows)})
        parameters = {**spec.get("parameters", {}), **dict(zip(grid, values))}
        result = analyze(project, {**spec, "parameters": parameters}, cancel=cancel)
        rows.append({"cell": cell, "parameters": dict(zip(grid, values)), "result_id": project.put(result.to_dict()),
                     "semantic_id": result.semantic_id, "stream_policy": "common seed; per-replicate numeric stages"})
        if progress:
            progress(cell+1, math.prod(len(v) for v in grid.values()))
    return rows


def verify_project(project):
    return project.verify()


def build_plot(result, **kwargs):
    from .render.spec import build_plot as build
    return build(result, **kwargs)


def export_result(project, result_id, output, format="json"):
    from .reports import export
    require(result_id in project.manifest()['results'],'Only published complete results may be exported','NOT_FOUND')
    return export(project.get(result_id), output, format)


def exchange_export(project, object_id, output, format="table-v1"):
    from .exchange.envelope import export
    return export(project, object_id, output, format)


def exchange_import(project, source):
    from .exchange.envelope import import_envelope
    return import_envelope(project, source)


def compare_results(project, ids):
    require(len(ids) <= 100, "Comparison limit", "RESOURCE_LIMIT")
    return [{"result_id": i, "method": r["method"], "inputs": r["input_hashes"], "counts": r["counts"],
             "status": r["status"], "values": r["values"], "assumptions": r["assumptions"],
             "diagnostics": r["diagnostics"]} for i in ids for r in [project.get(i)]]


def replay_project(project):
    project.verify()
    reports = []
    for rid in list(project.manifest()["results"]):
        old = project.get(rid)
        new = analyze(project, project.get(old["spec_hash"]), publish=False)
        reports.append({"original_result": rid, "original_semantic_id": old["semantic_id"],
                        "replay_semantic_id": new.semantic_id, "exact_semantic_match": old["semantic_id"] == new.semantic_id,
                        "environment_match": old["provenance"]["dependencies"] == new.provenance["dependencies"],
                        "numerical_match": compare_numerical(old['values'],new.values),
                        "comparison_tolerance":{'atol':1e-10,'rtol':1e-8,'integers_and_states':'exact'},
                        "classification": "separate replay attempt"})
    return reports


def compare_numerical(left,right,atol=1e-10,rtol=1e-8):
    if type(left) is int or type(right) is int:
        return type(left) is type(right) and left==right
    if isinstance(left,float) and isinstance(right,float):
        return math.isclose(left,right,abs_tol=atol,rel_tol=rtol)
    if isinstance(left,dict) and isinstance(right,dict):
        return set(left)==set(right) and all(compare_numerical(left[k],right[k],atol,rtol) for k in left)
    if isinstance(left,list) and isinstance(right,list):
        return len(left)==len(right) and all(compare_numerical(a,b,atol,rtol) for a,b in zip(left,right))
    return type(left) is type(right) and left==right
