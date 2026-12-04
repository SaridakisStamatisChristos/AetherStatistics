import os
import re
import tempfile
from contextlib import contextmanager
from pathlib import Path

from ..canonical import canonical, digest, loads, sha256
from ..errors import AetherStatsError, require

HASH = re.compile(r"^[0-9a-f]{64}$")


def atomic_write(path: Path, data: bytes):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".staging-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


class Project:
    """Writers serialize via exclusive OS file creation and revision comparison.

    A crash can leave .writer.lock; recovery requires confirming no writer remains.
    Atomic rename assumes a local filesystem. It does not guarantee power-loss durability.
    """

    def __init__(self, path):
        require(not Path(path).is_symlink(), "Symlink project forbidden", "UNSAFE_PATH")
        self.path = Path(path).resolve()
        self.manifest()

    @classmethod
    def create(cls, path, title="Untitled project"):
        path = Path(path)
        require(not path.is_symlink(),'Symlink project forbidden','UNSAFE_PATH')
        require(not path.exists() or (path.is_dir() and not any(path.iterdir())), "Destination must be empty", "CONFLICT")
        path.mkdir(parents=True, exist_ok=True)
        require(isinstance(title, str) and 0 < len(title) <= 256, "Invalid project title")
        value = {"schema_version": "1.0", "title": title, "revision": 0,
                 "tables": [], "specs": [], "results": []}
        atomic_write(path / "project.json", canonical(value))
        return cls(path)

    def manifest(self):
        p = self.path / "project.json"
        require(p.is_file() and not p.is_symlink(), "Project manifest missing or unsafe", "INVALID_PROJECT")
        value = loads(p.read_bytes())
        require(isinstance(value, dict) and value.get("schema_version") == "1.0",
                "Unsupported project version", "UNSUPPORTED_VERSION")
        require(set(value) == {"schema_version", "title", "revision", "tables", "specs", "results"},
                "Unknown manifest fields", "INVALID_PROJECT")
        require(type(value["revision"]) is int and value["revision"] >= 0, "Invalid revision")
        require(isinstance(value['title'],str) and 0<len(value['title'])<=256,'Invalid project title','INVALID_PROJECT')
        for key in ("tables", "specs", "results"):
            require(isinstance(value[key], list) and all(isinstance(x, str) and HASH.fullmatch(x)
                    for x in value[key]), "Invalid object references", "INVALID_PROJECT")
            require(len(set(value[key])) == len(value[key]), "Duplicate references", "INVALID_PROJECT")
        return value

    def object_path(self, object_id):
        require(isinstance(object_id, str) and HASH.fullmatch(object_id), "Invalid content ID", "UNSAFE_PATH")
        p = self.path / "objects" / object_id
        require(not p.is_symlink() and not p.parent.is_symlink(), "Symlink object forbidden", "UNSAFE_PATH")
        return p

    def put_bytes(self, data: bytes):
        object_id = sha256(data)
        p = self.object_path(object_id)
        if p.exists():
            require(p.read_bytes() == data, "Content hash conflict", "HASH_MISMATCH")
        else:
            atomic_write(p, data)
        return object_id

    def get_bytes(self, object_id):
        p = self.object_path(object_id)
        require(p.is_file(), "Object not found", "NOT_FOUND")
        data = p.read_bytes()
        require(sha256(data) == object_id, "Object hash mismatch", "HASH_MISMATCH")
        return data

    def put(self, value):
        return self.put_bytes(canonical(value))

    def get(self, object_id):
        return loads(self.get_bytes(object_id))

    @contextmanager
    def writer(self):
        p = self.path / ".writer.lock"
        try:
            fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError as e:
            raise AetherStatsError("CONFLICT", "Another writer or interrupted write holds project lock") from e
        try:
            os.write(fd, str(os.getpid()).encode("ascii"))
            os.close(fd)
            yield
        finally:
            p.unlink(missing_ok=True)

    def publish(self, kind, value, expected_revision=None):
        require(kind in {"tables", "specs", "results"}, "Invalid object kind")
        object_id = self.put(value)
        with self.writer():
            m = self.manifest()
            require(expected_revision is None or m["revision"] == expected_revision,
                    "Manifest changed since read", "STALE_REVISION")
            if object_id in m[kind]:
                return object_id
            old = canonical(m)
            atomic_write(self.path / "history" / f'{m["revision"]:08d}-{digest(m)}.json', old)
            m[kind].append(object_id)
            m["revision"] += 1
            atomic_write(self.path / "project.json", canonical(m))
        return object_id

    def verify(self):
        m = self.manifest()
        for kind in ("tables", "specs", "results"):
            for oid in m[kind]:
                obj = self.get(oid)
                if kind == "tables":
                    from ..data.tables import load_table
                    load_table(self, oid)
                elif kind == "results":
                    from ..contracts import AnalysisResult
                    r = AnalysisResult.model_validate(obj)
                    require(r.spec_hash in m["specs"], "Result spec missing", "INVALID_PROJECT")
                    require(all(x in m["tables"] for x in r.input_hashes), "Result input missing")
                    spec=self.get(r.spec_hash)
                    require(r.method==spec['method'] and r.method_version==spec.get('method_version','1.0'),
                            'Result method does not match its specification','INVALID_PROJECT')
                    require(r.input_hashes==([spec['table_id']] if spec.get('table_id') else []),
                            'Result inputs do not match specification','INVALID_PROJECT')
                    core = {k: v for k, v in obj.items() if k not in {"semantic_id", "provenance"}}
                    require(digest(core) == r.semantic_id, "Result semantic hash mismatch", "HASH_MISMATCH")
                else:
                    from ..contracts import AnalysisSpec
                    from ..registry import build_registry
                    spec=AnalysisSpec.model_validate(obj)
                    build_registry().validate(spec)
                    require(spec.table_id is None or spec.table_id in m['tables'],'Analysis input snapshot missing','INVALID_PROJECT')
        for p in (self.path / "objects").glob("*") if (self.path / "objects").exists() else []:
            self.get_bytes(p.name)
        return {"status": "verified", "revision": m["revision"],
                "objects": sum(len(m[k]) for k in ("tables", "specs", "results"))}
