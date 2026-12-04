import math
from typing import Annotated, Literal

import numpy as np
from pydantic import Field, StrictInt

from ..contracts import Contract
from ..errors import require

Finite = Annotated[float, Field(allow_inf_nan=False)]
Positive = Annotated[float, Field(gt=0, allow_inf_nan=False)]
Probability = Annotated[float, Field(ge=0, le=1, allow_inf_nan=False)]
Count = Annotated[StrictInt, Field(ge=0, le=1_000_000_000)]


class Empty(Contract):
    pass


class Confidence(Contract):
    confidence: float = Field(default=0.95, ge=0.5, le=0.9999)


class TestOptions(Confidence):
    alternative: Literal["two-sided", "less", "greater"] = "two-sided"


def array(data, name="x", minimum=0):
    require(name in data, f"Input role {name} is required", field=name)
    a = np.asarray(data[name], dtype=np.float64)
    require(a.ndim == 1 and len(a) >= minimum and len(a) <= 1_000_000,
            f"{name} requires at least {minimum} observations", field=name)
    require(np.isfinite(a).all(), "Nonfinite scientific input", field=name)
    return a


def warning(code, message, **context):
    return {"code": code, "severity": "warning", "message": message, "context": context}


def outcome(values, diagnostics=None, status="ok"):
    diags = diagnostics or []
    def underflow(value):
        if isinstance(value,dict):
            return value.get('state')=='underflow' or any(underflow(v) for v in value.values())
        if isinstance(value,(list,tuple)):
            return any(underflow(v) for v in value)
        return isinstance(value,str) and value=='underflow'
    if underflow(values):
        diags=[*diags,warning('TAIL_UNDERFLOW','A positive tail is unrepresentable by the provider; it is not reported as exact zero.')]
    return {"values": values, "diagnostics": diags,
            "status": "warning" if diags and status == "ok" else status}


def unavailable(reason, **values):
    return outcome({**values, "estimate": {"value": None, "state": "undefined", "reason": reason}},
                   [warning(reason, "The requested estimate is not estimable for these observations.")],
                   "not_estimable")


def t_interval(estimate, se, df, p):
    from scipy.stats import t
    alpha = 1 - p.confidence
    if p.alternative == "two-sided":
        delta = t.ppf(1 - alpha / 2, df) * se
        bounds = [estimate - delta, estimate + delta]
    elif p.alternative == "greater":
        bounds = [estimate - t.ppf(p.confidence, df) * se, math.inf]
    else:
        bounds = [-math.inf, estimate + t.ppf(p.confidence, df) * se]
    return {"kind": "confidence", "method": "Student t", "level": p.confidence, "bounds": bounds}


def t_pvalue(statistic, df, alternative):
    from scipy.stats import t
    if alternative == "two-sided":
        value=float(2 * t.sf(abs(statistic), df))
    else:
        value=float(t.sf(statistic, df) if alternative == "greater" else t.cdf(statistic, df))
    return probability_value(value,positive=True)


def probability_value(value,positive=False):
    if value==0 and positive:
        return {'value':None,'state':'underflow','reason':'PROVIDER_TAIL_UNREPRESENTABLE'}
    return float(value)
