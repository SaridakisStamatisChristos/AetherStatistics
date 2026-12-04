import os
import re
import shutil
import stat
import tempfile
import unicodedata
import zipfile
from pathlib import Path, PurePosixPath

from ..errors import require
from .store import HASH, Project


def safe_member(name):
    require(isinstance(name, str) and not any(c in name for c in '\\:<>"|?*')
            and all(ord(c) >= 32 for c in name),
            "Unsafe archive member", "UNSAFE_ARCHIVE")
    p = PurePosixPath(name)
    require(not p.is_absolute() and bool(p.parts) and all(x not in {".", ".."} for x in p.parts),
            "Archive traversal", "UNSAFE_ARCHIVE")
    for part in p.parts:
        require(not part.endswith((".", " ")) and not re.fullmatch(
            r"(?i)(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(\..*)?", part),
            "Reserved archive name", "UNSAFE_ARCHIVE")
    require(p.suffix.lower() not in {".zip", ".tar", ".gz", ".7z"}, "Nested archive", "UNSAFE_ARCHIVE")
    return p


def pack(project, output):
    project.verify()
    paths = [project.path / "project.json"] + sorted((project.path / "objects").glob("*"))
    require(len(paths) <= 2048 and sum(p.stat().st_size for p in paths) <= 256 * 1024**2,
            "Archive budget exceeded", "RESOURCE_LIMIT")
    output = Path(output)
    require(not output.exists(), "Archive destination exists", "CONFLICT")
    with zipfile.ZipFile(output, "x", compression=zipfile.ZIP_DEFLATED) as z:
        for p in paths:
            require(not p.is_symlink(), "Symlink forbidden", "UNSAFE_ARCHIVE")
            info = zipfile.ZipInfo(p.relative_to(project.path).as_posix(), date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, p.read_bytes())
    return str(output)


def unpack(source, destination):
    destination = Path(destination).absolute()
    require(not destination.exists(), "Extraction destination exists", "CONFLICT")
    destination.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".aether-import-", dir=destination.parent))
    try:
        with zipfile.ZipFile(source) as z:
            infos = z.infolist()
            require(len(infos) <= 2048 and sum(i.file_size for i in infos) <= 256 * 1024**2,
                    "Expanded archive budget exceeded", "RESOURCE_LIMIT")
            seen = set()
            for i in infos:
                p = safe_member(i.filename)
                key = unicodedata.normalize("NFC", str(p)).casefold()
                require(key not in seen, "Case or Unicode archive collision", "UNSAFE_ARCHIVE")
                seen.add(key)
                mode = i.external_attr >> 16
                require(not stat.S_ISLNK(mode) and (not stat.S_IFMT(mode) or
                        stat.S_ISREG(mode) or stat.S_ISDIR(mode)), "Special member", "UNSAFE_ARCHIVE")
                require(str(p) == "project.json" or (len(p.parts) == 2 and p.parts[0] == "objects"),
                        "Unrecognized project member", "UNSAFE_ARCHIVE")
                require(str(p) == "project.json" or HASH.fullmatch(p.name),
                        "Invalid object member name", "UNSAFE_ARCHIVE")
                require(not i.is_dir(), "Unexpected directory member", "UNSAFE_ARCHIVE")
                data = z.read(i)
                require(len(data) == i.file_size, "Archive length mismatch", "HASH_MISMATCH")
                target = stage.joinpath(*p.parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
        Project(stage).verify()
        os.rename(stage, destination)
        return Project(destination)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
