from typing import Literal

from pydantic import Field

from ..contracts import AnalysisSpec, Contract


class NewProject(Contract):
    title:str=Field(min_length=1,max_length=256)


class ProjectView(Contract):
    id:str
    schema_version:Literal['1.0']='1.0'
    title:str
    revision:int
    tables:list[str]
    specs:list[str]
    results:list[str]


class RunRequest(Contract):
    project_id:str=Field(pattern=r'^[a-f0-9]{32}$')
    spec:AnalysisSpec


class JobView(Contract):
    id:str
    project_id:str
    spec:dict
    operation:Literal['analysis','animation']='analysis'
    state:Literal['queued','running','cancelling','cancelled','failed','succeeded','interrupted']
    completed:int=Field(ge=0)
    planned:int=Field(ge=1)
    result_id:str|None=None
    download:str|None=None
    artifact_sha256:str|None=None
    error:dict|None=None
