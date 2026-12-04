import hmac
import io
import re
import secrets
import tempfile
import uuid
from contextlib import asynccontextmanager
from importlib.resources import files
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError

from ..canonical import digest, loads
from ..contracts import AnalysisResult, AnalysisSpec
from ..data.tables import MAX_BYTES, import_table, load_table, profile_table
from ..errors import AetherStatsError, require
from ..project.bundle import pack, unpack
from ..project.store import Project
from ..registry import build_registry
from ..render.spec import PlotSpec
from ..sdk import list_methods, validate_spec
from .jobs import Jobs
from .models import JobView, NewProject, ProjectView, RunRequest


def create_app(workspace="workspace", origin="http://127.0.0.1:8772"):
    root = Path(workspace).resolve()
    root.mkdir(parents=True, exist_ok=True)
    projects = root / "projects"
    projects.mkdir(exist_ok=True)
    downloads = root / "downloads"
    downloads.mkdir(exist_ok=True)
    token = secrets.token_urlsafe(32)

    @asynccontextmanager
    async def lifespan(app):
        app.state.jobs = Jobs(root)
        yield
        app.state.jobs.close()

    app = FastAPI(title="AetherStatistics local workstation", version="1.0", lifespan=lifespan,
                  docs_url=None, redoc_url=None,
                  telemetry={"tracing": False, "metrics": False, "logs": False,
                             "operation_spans": False, "auto_configure": False})
    app.state.token = token
    host = origin.split("://", 1)[1]

    @app.middleware("http")
    async def security(request, call_next):
        error = None
        if request.headers.get("host") != host:
            error = "Invalid Host"
        if request.headers.get("origin") not in {None, origin}:
            error = "Invalid Origin"
        if request.headers.get("sec-fetch-site") == "cross-site":
            error = "Cross-site request rejected"
        public = {"/api/v1/session", "/api/v1/health", "/api/v1/capabilities", "/api/v1/methods"}
        if (request.url.path.startswith("/api/") and request.url.path not in public
                and not hmac.compare_digest(request.headers.get("x-aether-token", ""), token)):
            error = "Session token required"
        if error:
            return JSONResponse({"error": {"code": "FORBIDDEN", "message": error, "details": {}}}, status_code=403)
        length = request.headers.get("content-length")
        if length and (not length.isdigit() or int(length) > MAX_BYTES+1024*1024):
            return JSONResponse({"error": {"code": "RESOURCE_LIMIT", "message": "Request too large"}}, status_code=413)
        if request.method in {"POST", "PUT", "PATCH"}:
            chunks, received = [], 0
            json_body=request.headers.get('content-type','').split(';',1)[0]=='application/json'
            limit=8*1024**2 if json_body else MAX_BYTES+1024*1024
            async for chunk in request.stream():
                received += len(chunk)
                if received > limit:
                    return JSONResponse({"error": {"code": "RESOURCE_LIMIT", "message": "Streaming request too large"}}, status_code=413)
                chunks.append(chunk)
            # Starlette's cached Request body is replayed to the multipart/JSON parser.
            request._body = b"".join(chunks)
            if json_body and request._body:
                try:
                    loads(request._body)
                except AetherStatsError as e:
                    return JSONResponse(e.to_dict(),status_code=400)
        response = await call_next(request)
        response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' blob: data:; connect-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.exception_handler(AetherStatsError)
    async def known_error(request, e):
        status = {"NOT_FOUND": 404, "CONFLICT": 409, "STALE_REVISION": 409,
                  "RESOURCE_LIMIT": 413, "INVALID_JSON": 400, "MISSING_CAPABILITY": 503}.get(e.code, 422)
        return JSONResponse(e.to_dict(), status_code=status)

    @app.exception_handler(RequestValidationError)
    @app.exception_handler(ValidationError)
    async def validation_error(request, e):
        return JSONResponse({"error": {"code": "INVALID_PARAMETER", "message": "Request schema validation failed",
                                       "details": {"fields": [list(x["loc"]) for x in e.errors()]}}}, status_code=422)

    @app.exception_handler(Exception)
    async def unexpected(request, e):
        return JSONResponse({"error": {"code": "INTERNAL_ERROR", "message": "Local operation failed; no result published"}}, status_code=500)

    def project(pid):
        require(re.fullmatch(r"[a-f0-9]{32}", pid or ""), "Unknown project", "NOT_FOUND")
        require((projects / pid / "project.json").is_file(), "Unknown project", "NOT_FOUND")
        return Project(projects / pid)

    async def body(request):
        raw = await request.body()
        require(len(raw) <= 8*1024**2, "JSON request limit", "RESOURCE_LIMIT")
        return loads(raw)

    @app.get("/api/v1/session")
    def session():
        return {"token": token}

    @app.get("/api/v1/health")
    def health():
        return {"liveness": "ok"}

    @app.get("/api/v1/capabilities")
    def capabilities():
        from ..cli import doctor
        return doctor()

    @app.get("/api/v1/methods")
    def methods():
        return list_methods()

    @app.get("/api/v1/methods/{method_id}")
    def method(method_id):
        return build_registry().get(method_id).to_dict()

    @app.get("/api/v1/projects",response_model=list[ProjectView])
    def project_list():
        return [{"id": p.name, **Project(p).manifest()} for p in projects.iterdir() if (p / "project.json").is_file()]

    @app.post("/api/v1/projects",response_model=ProjectView)
    async def new_project(payload:NewProject):
        pid = uuid.uuid4().hex
        p = Project.create(projects / pid, payload.title)
        return {"id": pid, **p.manifest()}

    @app.get("/api/v1/projects/{pid}",response_model=ProjectView)
    def get_project(pid):
        return {"id": pid, **project(pid).manifest()}

    @app.post("/api/v1/projects/{pid}/save")
    async def save_project(pid, request: Request):
        b = await body(request)
        require(set(b) == {"expected_revision"} and type(b["expected_revision"]) is int, "Expected revision required")
        p = project(pid)
        require(p.manifest()["revision"] == b["expected_revision"], "Stale revision", "STALE_REVISION")
        return p.verify()

    @app.post("/api/v1/tables/import")
    async def table_import(file: Annotated[UploadFile, File()], project_id: str = Form(), declared_schema: str = Form(alias="schema"),
                           delimiter: str = Form(","), decimal: str = Form("."), missing_tokens: str = Form('["NA","N/A","NULL"]')):
        p = project(project_id)
        data = await file.read(MAX_BYTES+1)
        require(len(data) <= MAX_BYTES, "Upload size limit", "RESOURCE_LIMIT")
        with tempfile.TemporaryDirectory(dir=root) as temp:
            path = Path(temp) / "upload.csv"
            path.write_bytes(data)
            tid = import_table(p, path, loads(declared_schema), delimiter=delimiter, decimal=decimal, missing_tokens=loads(missing_tokens))
        return {"table_id": tid, "profile": profile_table(p, tid)}

    @app.post("/api/v1/tables/preview")
    async def csv_preview(file: Annotated[UploadFile, File()], delimiter: str = Form(",")):
        import csv
        import math
        require(len(delimiter) == 1, "Delimiter must be one character")
        raw = await file.read(MAX_BYTES+1)
        require(len(raw) <= MAX_BYTES, "Upload size limit", "RESOURCE_LIMIT")
        try:
            reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), delimiter=delimiter, strict=True)
            headers = next(reader)
            require(len(headers) <= 128 and len(headers) == len(set(headers)), "Duplicate or excessive headers")
            preview = []
            for i, row in enumerate(reader):
                if i == 100:
                    break
                require(len(row) == len(headers), "CSV row width mismatch")
                preview.append(row)
            proposed = []
            for j, label in enumerate(headers):
                values = [r[j] for r in preview if r[j] not in {"NA", "N/A", "NULL"}]
                numeric = bool(values)
                for v in values:
                    try:
                        numeric = numeric and math.isfinite(float(v))
                    except ValueError:
                        numeric = False
                proposed.append({"id": f"c{j+1}", "label": label, "source_name": label,
                                 "type": "float64" if numeric else "string", "nullable": True})
            return {"proposed_schema": proposed, "preview": preview,
                    "notice": "Suggestion from at most 100 rows. Explicitly review and accept; full import is strict. Empty string is preserved unless added to missing tokens."}
        except (UnicodeError, csv.Error, StopIteration) as e:
            raise AetherStatsError("INVALID_DATA", "Malformed UTF-8 CSV") from e

    @app.get("/api/v1/tables/{tid}/profile")
    def profile(tid, project_id: str):
        return profile_table(project(project_id), tid)

    @app.get("/api/v1/tables/{tid}")
    def table_preview(tid, project_id: str, offset: int = 0):
        require(offset >= 0, "Negative row offset")
        t, cols, rows = load_table(project(project_id), tid)
        return {"columns": [c.to_dict() for c in cols], "rows": rows[offset:offset+100],
                "row_ids": t["row_ids"][offset:offset+100], "row_count": len(rows)}

    @app.post("/api/v1/tables/{tid}/transform")
    async def table_transform(tid, request: Request):
        from ..data.tables import transform_table
        b = await body(request)
        require(set(b) == {"project_id", "operation"}, "Transform requires project and operation")
        new_id = transform_table(project(b["project_id"]), tid, b["operation"])
        return {"table_id": new_id}

    @app.post('/api/v1/tables/{tid}/export')
    async def export_table_route(tid,request:Request):
        import zipfile

        from ..data.tables import export_table
        b=await body(request)
        require(set(b)=={'project_id','spreadsheet_safe'} and type(b['spreadsheet_safe']) is bool,'Table export options')
        name=uuid.uuid4().hex
        p=downloads/(name+'.csv')
        export_table(project(b['project_id']),tid,p,spreadsheet_safe=b['spreadsheet_safe'])
        archive=downloads/(name+'.zip')
        with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
            z.write(p,p.name)
            metadata=p.with_suffix(p.suffix+'.schema.json')
            z.write(metadata,metadata.name)
        return {'download':'/api/v1/downloads/'+archive.name}

    @app.post("/api/v1/analyses/validate")
    async def validate(payload:AnalysisSpec):
        spec, method, params = validate_spec(payload)
        return {"spec": spec.to_dict(), "spec_hash":digest(spec.to_dict()), "method": method.to_dict(), "parameters": params.to_dict()}

    @app.post("/api/v1/experiments/run",response_model=JobView,response_model_exclude_unset=True)
    @app.post("/api/v1/analyses/run",response_model=JobView,response_model_exclude_unset=True)
    async def run(payload:RunRequest):
        return app.state.jobs.submit(project(payload.project_id), payload.project_id, payload.spec.to_dict())

    @app.get("/api/v1/jobs/{jid}",response_model=JobView,response_model_exclude_unset=True)
    def job(jid):
        return app.state.jobs.get(jid)

    @app.post('/api/v1/animations/run')
    async def animate(request:Request):
        b=await body(request)
        require(set(b)=={'project_id','settings'},'Animation requires project and settings')
        return app.state.jobs.submit_animation(project(b['project_id']),b['project_id'],b['settings'])

    @app.post('/api/v1/animation-plans/{name}/prepare')
    async def prepare_animation(name,request:Request):
        from ..render.plans import animation_plan
        b=await body(request)
        require(set(b)=={'project_id','duration','fps'},'Plan requires project, duration and FPS')
        return {'specs':animation_plan(project(b['project_id']),name,b['duration'],b['fps'])}

    @app.get('/api/v1/jobs/{jid}/frames/{index}')
    def animation_frame(jid,index:int):
        import zipfile
        job=app.state.jobs.get(jid)
        require(job.get('operation')=='animation' and job['state']=='succeeded','Animation not complete','CONFLICT')
        require(0<=index<job['planned'],'Frame index outside schedule')
        archive=downloads/job['download'].rsplit('/',1)[1]
        with zipfile.ZipFile(archive) as z:
            names=[n for n in z.namelist() if n.endswith(f'frame-{index:06d}.plot.json')]
            require(len(names)==1,'Frame plot missing')
            from ..render.spec import PlotSpec
            return PlotSpec.model_validate(loads(z.read(names[0]))).to_dict()

    @app.post("/api/v1/jobs/{jid}/cancel")
    def cancel(jid):
        return app.state.jobs.cancel(jid)

    @app.get("/api/v1/results/{rid}",response_model=AnalysisResult)
    def result(rid, project_id: str):
        p = project(project_id)
        require(rid in p.manifest()["results"], "Result not published", "NOT_FOUND")
        return p.get(rid)

    @app.post("/api/v1/plots",response_model=PlotSpec)
    async def plots(request: Request):
        from ..render.spec import build_plot
        b = await body(request)
        require(set(b) <= {"project_id", "result_id", "kind", "settings"}, "Unknown plot fields")
        r = result(b["result_id"], b["project_id"])
        return build_plot(r, b.get("kind", "default"), **b.get("settings", {})).to_dict()

    @app.post("/api/v1/exports")
    async def exports(request: Request):
        from ..render.spec import build_plot
        from ..render.static import export_figure
        from ..reports import export
        b = await body(request)
        require(set(b) <= {"project_id", "result_id", "format", "kind", "settings"}, "Unknown export fields")
        p = project(b["project_id"])
        fmt = b.get("format", "json")
        require(fmt in {"svg", "png", "json", "csv", "md", "zip"}, "Unsupported export")
        name = uuid.uuid4().hex+"."+fmt
        path = downloads / name
        companions = []
        if fmt == "zip":
            pack(p, path)
        else:
            r = result(b["result_id"], b["project_id"])
            if fmt in {"svg", "png"}:
                plot = build_plot(r, b.get("kind", "default"), **b.get("settings", {}))
                export_figure(plot, path)
                import zipfile
                bundle_name=uuid.uuid4().hex+'.zip'
                with zipfile.ZipFile(downloads/bundle_name,'x',compression=zipfile.ZIP_DEFLATED) as archive:
                    for artifact in [path,path.with_suffix(path.suffix+'.plot.json'),path.with_suffix(path.suffix+'.manifest.json')]:
                        archive.write(artifact,artifact.name)
                companions.append('/api/v1/downloads/'+bundle_name)
            else:
                export(r, path, fmt)
        return {"download": "/api/v1/downloads/"+name,"evidence_bundles":companions}

    @app.get("/api/v1/downloads/{name}")
    def download(name):
        require(re.fullmatch(r"[a-f0-9]{32}\.(svg|png|json|csv|md|zip)", name), "Unknown download", "NOT_FOUND")
        require((downloads/name).is_file(), "Unknown download", "NOT_FOUND")
        return FileResponse(downloads/name, filename="aetherstats-"+name)

    @app.post("/api/v1/projects/unpack")
    async def import_project(file: Annotated[UploadFile, File()]):
        data = await file.read(100*1024**2+1)
        require(len(data) <= 100*1024**2, "Archive upload limit", "RESOURCE_LIMIT")
        pid = uuid.uuid4().hex
        p = unpack(io.BytesIO(data), projects/pid)
        return {"id": pid, **p.manifest()}

    @app.get("/api/v1/gallery")
    def gallery():
        base = files("aetherstats").joinpath("examples")
        return [loads(p.read_bytes()) for p in base.iterdir() if p.name.endswith(".json")]

    @app.post("/api/v1/gallery/{example_id}/run")
    async def gallery_run(example_id, request: Request):
        from ..gallery import load_example
        b = await body(request)
        p = project(b["project_id"])
        spec = load_example(p, example_id)
        return app.state.jobs.submit(p, b["project_id"], spec)

    @app.post("/api/v1/gallery/{example_id}/prepare")
    async def gallery_prepare(example_id, request: Request):
        from ..gallery import load_example
        b = await body(request)
        return load_example(project(b["project_id"]), example_id)

    web = files("aetherstats").joinpath("web")
    app.mount("/", StaticFiles(directory=str(web), html=True), name="web")
    return app
