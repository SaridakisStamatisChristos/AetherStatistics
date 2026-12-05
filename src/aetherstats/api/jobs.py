import logging
import math
import multiprocessing as mp
import os
import queue
import shutil
import threading
import uuid
import zipfile
from pathlib import Path

from ..canonical import canonical, digest, read_json, sha256
from ..contracts import AnalysisResult
from ..errors import AetherStatsError, require
from ..project.store import Project, atomic_write

logger = logging.getLogger(__name__)


def worker(project_path, spec, output, event, progress, operation="analysis"):
    # Spawn-safe entry point. Workers compute; only parent publishes project records.
    from ..sdk import analyze
    def update(completed, planned):
        try:
            progress.put_nowait((completed, planned))
        except queue.Full:
            pass
    try:
        if operation == 'animation':
            from ..render.frames import export_animation, scheduled_frames
            stage=Path(output+'.stage')
            stage.mkdir()
            project=Project(project_path)
            if 'specs' in spec:
                manifest=scheduled_frames(project,spec['specs'],stage/'frames',fps=spec['fps'],
                                          width=spec['width'],height=spec['height'],cancel=event,progress=update)
            else:
                result=project.get(spec['result_id'])
                target=stage/('animation.mp4' if spec['format']=='mp4' else 'frames')
                manifest=export_animation(result,target,duration=spec['duration'],fps=spec['fps'],
                                          width=spec['width'],height=spec['height'],cancel=event,progress=update)
            artifacts=[p for p in stage.rglob('*') if p.is_file()]
            require(sum(p.stat().st_size for p in artifacts)<=256*1024**2,'Animation artifact budget exceeded','RESOURCE_LIMIT')
            archive=Path(output+'.zip')
            with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
                for path in artifacts:
                    z.write(path,path.relative_to(stage).as_posix())
            atomic_write(Path(output),canonical({'animation':{'sha256':sha256(archive.read_bytes()),'manifest':manifest}}))
            return
        result = analyze(Project(project_path), spec, publish=False, cancel=event, progress=update)
        atomic_write(Path(output), canonical({"result": result.to_dict()}))
    except AetherStatsError as e:
        atomic_write(Path(output), canonical(e.to_dict()))
    except Exception:  # noqa: BLE001 -- isolate untrusted worker failure at process boundary
        atomic_write(Path(output), canonical({"error": {"code": "WORKER_FAILURE", "message": "Scientific worker failed"}}))


class Jobs:
    def __init__(self, root):
        self.root = Path(root) / "jobs"
        self.root.mkdir(parents=True, exist_ok=True)
        self.context = mp.get_context("spawn")
        self.lock = threading.RLock()
        self.records = {}
        self.runtime = {}
        self.stopping = threading.Event()
        self.pending_journals: set[str] = set()
        for path in self.root.glob("*.json"):
            if path.name.endswith(".output.json"):
                continue
            r = read_json(path)
            if r["state"] in {"queued", "running", "cancelling"}:
                r["state"] = "interrupted"
                r["error"] = {"code": "INTERRUPTED", "message": "Service restarted before publication."}
                atomic_write(path, canonical(r))
            self.records[r["id"]] = r
        self.thread = threading.Thread(target=self.monitor, daemon=True)
        self.thread.start()

    def save(self, r):
        atomic_write(self.root / (r["id"]+".json"), canonical(r))

    def journal(self, r):
        """Keep transient disk failures from killing the monitor; retry latest state."""
        try:
            self.save(r)
        except OSError:
            if r["id"] not in self.pending_journals:
                logger.exception("Job journal temporarily unavailable: %s", r["id"])
            self.pending_journals.add(r["id"])
        else:
            self.pending_journals.discard(r["id"])

    def submit(self, project, project_id, spec):
        from ..sdk import scientific_data, validate_spec
        s, method, params = validate_spec(spec)
        scientific_data(project, s, method, params)  # Reject shape/domain roles before process allocation.
        with self.lock:
            require(sum(r["state"] in {"queued", "running", "cancelling"} for r in self.records.values()) < 4,
                    "Job queue is full", "RESOURCE_LIMIT")
            job_id = uuid.uuid4().hex
            r = {"id": job_id, "project_id": project_id, "spec": s.to_dict(), "state": "queued",
                 "completed": 0, "planned": params.repetitions if hasattr(params, "repetitions") else 1}
            runtime = {"project": project, "event": self.context.Event(), "queue": self.context.Queue(16)}
            try:
                self.save(r)
            except OSError:
                runtime["queue"].close()
                raise
            self.records[job_id] = r
            self.runtime[job_id] = runtime
            return dict(r)

    def submit_animation(self,project,project_id,settings):
        require(set(settings) in ({'result_id','format','duration','fps','width','height'},
                                 {'specs','format','duration','fps','width','height'}),'Invalid animation fields')
        require(settings['format'] in {'png','mp4'},'Unsupported animation format')
        duration,fps=settings['duration'],settings['fps']
        require(type(duration) in {int,float} and math.isfinite(duration) and duration>0 and
                type(fps) is int and 1<=fps<=120 and math.ceil(duration*fps)<=2000,'Timeline budget','RESOURCE_LIMIT')
        require(type(settings['width']) is int and type(settings['height']) is int and
                320<=settings['width']<=3840 and 240<=settings['height']<=2160 and
                settings['width']%2==settings['height']%2==0,'Animation dimensions')
        require(math.ceil(duration*fps)*settings['width']*settings['height']*4<=512*1024**2,
                'Estimated frame staging budget','RESOURCE_LIMIT')
        if 'specs' in settings:
            from ..sdk import validate_spec
            require(settings['format']=='png' and len(settings['specs'])==math.ceil(duration*fps),'Scheduled plan must be a complete PNG frame schedule')
            for spec in settings['specs']:
                validate_spec(spec)
        else:
            require(settings['result_id'] in project.manifest()['results'],'Unknown result','NOT_FOUND')
            result=project.get(settings['result_id'])
            require('checkpoints' in result['values'] or 'replicates' in result['values'],'Run a checkpoint or resampling experiment first')
        with self.lock:
            require(sum(r['state'] in {'queued','running','cancelling'} for r in self.records.values())<4,'Job queue is full','RESOURCE_LIMIT')
            jid=uuid.uuid4().hex
            r={'id':jid,'project_id':project_id,'spec':settings,'operation':'animation','state':'queued',
               'completed':0,'planned':math.ceil(duration*fps)}
            runtime={'project':project,'event':self.context.Event(),'queue':self.context.Queue(16)}
            try:
                self.save(r)
            except OSError:
                runtime['queue'].close()
                raise
            self.records[jid]=r
            self.runtime[jid]=runtime
            return dict(r)

    def get(self, job_id):
        with self.lock:
            require(job_id in self.records, "Unknown job", "NOT_FOUND")
            return dict(self.records[job_id])

    def cancel(self, job_id):
        with self.lock:
            r = self.get(job_id)
            if r["state"] == "cancelled":
                return r
            require(r["state"] in {"queued", "running", "cancelling"}, "Job already terminal", "CONFLICT")
            self.runtime[job_id]["event"].set()
            self.records[job_id]["state"] = "cancelling"
            self.journal(self.records[job_id])
            return self.get(job_id)

    def monitor(self):
        while not self.stopping.wait(.05):
            with self.lock:
                for jid in list(self.pending_journals):
                    self.journal(self.records[jid])
                active = False
                for jid, runtime in list(self.runtime.items()):
                    r = self.records[jid]
                    process = runtime.get("process")
                    if process is not None:
                        active = True
                        progress_changed = False
                        while True:
                            try:
                                done, planned = runtime["queue"].get_nowait()
                                progress_changed = True
                                r["completed"] = max(r["completed"], done)
                                r["planned"] = planned
                            except (queue.Empty, EOFError, OSError):
                                break
                        if progress_changed:
                            self.journal(r)
                        if process.is_alive():
                            continue
                        process.join(timeout=0)
                        out = self.root / (jid+".output.json")
                        if runtime["event"].is_set():
                            r["state"] = "cancelled"
                        elif process.exitcode != 0 or not out.exists():
                            r.update(state="failed", error={"code": "WORKER_FAILURE", "message": "Worker exited without a result"})
                        else:
                            try:
                                message = read_json(out)
                                if "error" in message:
                                    r.update(state="failed", error=message["error"])
                                elif r.get('operation')=='animation':
                                    archive=Path(str(out)+'.zip')
                                    require(sha256(archive.read_bytes())==message['animation']['sha256'],'Animation hash mismatch')
                                    downloads=self.root.parent/'downloads'
                                    downloads.mkdir(exist_ok=True)
                                    name=uuid.uuid4().hex+'.zip'
                                    os.replace(archive,downloads/name)
                                    r.update(state='succeeded',download='/api/v1/downloads/'+name,completed=r['planned'],
                                             artifact_sha256=message['animation']['sha256'])
                                else:
                                    result = AnalysisResult.model_validate(message["result"])
                                    core = {k: v for k, v in result.to_dict().items() if k not in {"provenance", "semantic_id"}}
                                    require(digest(core) == result.semantic_id, "Worker output hash mismatch")
                                    project = runtime["project"]
                                    project.publish("specs", r["spec"])
                                    result_id = project.publish("results", result.to_dict())
                                    r.update(state="succeeded", result_id=result_id, completed=r["planned"])
                            except Exception:  # noqa: BLE001 -- parent must not publish invalid worker output
                                r.update(state="failed", error={"code": "PUBLICATION_FAILURE", "message": "Result validation/publication failed"})
                        # Publication is terminal before cleanup. A cleanup error
                        # must not repeat publication or change a successful result.
                        del self.runtime[jid]
                        self.journal(r)
                        try:
                            out.unlink(missing_ok=True)
                            Path(str(out)+'.zip').unlink(missing_ok=True)
                            stage=Path(str(out)+'.stage')
                            if stage.exists():
                                require(stage.resolve().is_relative_to(self.root.resolve()),'Unexpected job temporary path')
                                shutil.rmtree(stage)
                        except (OSError, AetherStatsError):
                            logger.exception("Job staging cleanup failed: %s", jid)
                        finally:
                            runtime["queue"].close()
                        active = False
                    elif r["state"] == "cancelling":
                        r["state"] = "cancelled"
                        runtime["queue"].close()
                        del self.runtime[jid]
                        self.journal(r)
                if not active and not any("process" in v for v in self.runtime.values()):
                    for jid, runtime in self.runtime.items():
                        r = self.records[jid]
                        if r["state"] == "queued":
                            output = str(self.root / (jid+".output.json"))
                            process = self.context.Process(target=worker, args=(str(runtime["project"].path), r["spec"], output,
                                                                               runtime["event"], runtime["queue"],r.get('operation','analysis')))
                            try:
                                process.start()
                            except (OSError, RuntimeError):
                                logger.exception("Scientific worker could not start: %s", jid)
                                r.update(state="failed", error={"code": "WORKER_FAILURE", "message": "Worker could not start"})
                                runtime["queue"].close()
                                del self.runtime[jid]
                                self.journal(r)
                                break
                            runtime["process"] = process
                            r["state"] = "running"
                            self.journal(r)
                            break

    def close(self):
        self.stopping.set()
        self.thread.join(timeout=2)
        for jid, runtime in self.runtime.items():
            runtime["event"].set()
            p = runtime.get("process")
            if p is not None:
                p.join(timeout=2)
                if p.is_alive():
                    p.terminate()
                    p.join(timeout=2)
            self.records[jid]["state"] = "interrupted"
            runtime["queue"].close()
            self.journal(self.records[jid])
