from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StrictInt, model_validator


def immutable(*args,**kwargs):
    raise TypeError('Contract values are immutable; create a new revision')


class FrozenDict(dict):
    __setitem__=__delitem__=clear=pop=popitem=setdefault=update=__ior__=immutable


class FrozenList(list):
    __setitem__=__delitem__=append=clear=extend=insert=pop=remove=reverse=sort=__iadd__=__imul__=immutable


def freeze(value):
    if isinstance(value,dict):
        return FrozenDict({k:freeze(v) for k,v in value.items()})
    if isinstance(value,list):
        return FrozenList(freeze(v) for v in value)
    return value


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, allow_inf_nan=False, strict=True)

    def to_dict(self):
        return self.model_dump(mode="json")

    @model_validator(mode='after')
    def immutable_fields(self):
        for field in type(self).model_fields:
            object.__setattr__(self,field,freeze(getattr(self,field)))
        return self


class ColumnSchema(Contract):
    id: str = Field(pattern=r"^[A-Za-z][A-Za-z0-9_]{0,63}$")
    label: str = Field(min_length=1, max_length=256)
    type: Literal["float64", "int64", "bool", "category", "string", "datetime_utc"]
    nullable: bool = True
    unit: str | None = Field(default=None, max_length=128)
    levels: list[str] = Field(default_factory=list, max_length=10000)
    reference: str | None = None
    source_name: str | None = None

    @model_validator(mode="after")
    def categories(self):
        if len(set(self.levels)) != len(self.levels):
            raise ValueError("Duplicate category levels")
        if self.reference is not None and self.reference not in self.levels:
            raise ValueError("Reference must be a declared level")
        return self


class AnalysisSpec(Contract):
    schema_version: Literal["1.0"] = "1.0"
    method: str = Field(min_length=1, max_length=80)
    method_version: Literal["1.0"] = "1.0"
    table_id: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")
    roles: dict[str, str | list[str]] = Field(default_factory=dict)
    parameters: dict = Field(default_factory=dict)
    row_ids: list[str] | None = None
    observation_unit: str = Field(default="independent observation", min_length=1, max_length=256)
    missing_policy: Literal["error", "drop_complete_cases"] = "error"
    seed: Annotated[StrictInt, Field(ge=0, le=2**64 - 1)] = 2026


class AnalysisResult(Contract):
    schema_version: Literal["1.0"] = "1.0"
    spec_hash: str
    input_hashes: list[str]
    method: str
    method_version: str = "1.0"
    status: Literal["ok", "warning", "not_estimable"]
    values: dict
    diagnostics: list[dict]
    counts: dict
    assumptions: list[dict]
    references: list[str]
    provenance: dict
    semantic_id: str
