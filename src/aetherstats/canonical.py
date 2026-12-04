"""Semantic JSON: sorted UTF-8 keys, Python shortest roundtrip floats, no NaN."""
import hashlib
import json
import math
from pathlib import Path

from .errors import AetherStatsError, require


def canonical(value) -> bytes:
    try:
        return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                          allow_nan=False).encode("utf-8")
    except (ValueError, TypeError) as e:
        raise AetherStatsError("INVALID_JSON", "Expected finite semantic JSON") from e


def digest(value) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def loads(data: str | bytes):
    def pairs(items):
        result = {}
        for k, v in items:
            require(k not in result, "Duplicate JSON object key", "INVALID_JSON")
            result[k] = v
        return result

    def reject(value):
        raise AetherStatsError("INVALID_JSON", "Nonfinite JSON token is forbidden")

    require(len(data) <= 100 * 1024**2, "JSON size limit", "RESOURCE_LIMIT")
    try:
        value = json.loads(data, object_pairs_hook=pairs, parse_constant=reject)
        def depth(v, n=0):
            require(n <= 32, "JSON nesting limit", "RESOURCE_LIMIT")
            if isinstance(v, dict):
                for k, x in v.items():
                    require(len(k) <= 1024, "JSON key too long")
                    depth(x, n + 1)
            elif isinstance(v, list):
                for x in v:
                    depth(x, n + 1)
            elif isinstance(v, str):
                require(len(v) <= 1_000_000, "JSON string too long", "RESOURCE_LIMIT")
            elif isinstance(v, float):
                require(math.isfinite(v), "Nonfinite number", "INVALID_JSON")
        depth(value)
        return value
    except (ValueError, RecursionError, UnicodeError) as e:
        raise AetherStatsError("INVALID_JSON", "Malformed JSON") from e


def read_json(path):
    return loads(Path(path).read_bytes())


def numerical(value, reason="UNDEFINED"):
    """Explicit mathematical sentinels. Never turn undefined into a finite zero."""
    if hasattr(value, "tolist"):
        return numerical(value.tolist(), reason)
    if isinstance(value, dict):
        return {k: numerical(v, reason) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [numerical(v, reason) for v in value]
    if isinstance(value, float) and not math.isfinite(value):
        return {"value": None, "state": "undefined" if math.isnan(value) else
                ("positive_infinity" if value > 0 else "negative_infinity"), "reason": reason}
    return value
