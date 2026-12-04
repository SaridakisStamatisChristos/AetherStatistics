import argparse
import importlib.metadata
import importlib.util
import json
import shutil
import socket
import sys
from pathlib import Path

from . import __version__
from .canonical import canonical, read_json
from .errors import AetherStatsError, require


def doctor():
    versions: dict[str, str | None] = {}
    for package in ("numpy", "scipy", "pandas", "statsmodels", "matplotlib", "pydantic", "fastapi", "uvicorn"):
        try:
            versions[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            versions[package] = None
    return {"version": __version__, "python": sys.version.split()[0], "supported_python": [(3, 11), (3, 12)],
            "scientific_ready": all(versions[p] for p in ("numpy", "scipy", "statsmodels")),
            "dependencies": versions, "runtime": "local CPU, no runtime downloads",
            "optional": {"ffmpeg": shutil.which("ffmpeg") is not None, "ffprobe": shutil.which("ffprobe") is not None,
                         "Rscript": shutil.which("Rscript") is not None,
                         "pymc": importlib.util.find_spec("pymc") is not None},
            "release_qualified": False}


def parser():
    p = argparse.ArgumentParser(prog="aetherstats", description="Local scientific statistics workstation")
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor").add_argument("--json", action="store_true")
    m = sub.add_parser("methods").add_subparsers(dest="action", required=True)
    m.add_parser("list").add_argument("--json", action="store_true")
    m.add_parser("describe").add_argument("method")
    proj = sub.add_parser("project").add_subparsers(dest="action", required=True)
    init = proj.add_parser("init")
    init.add_argument("path")
    init.add_argument("--title", default="Untitled project")
    for name in ("verify", "replay", "pack"):
        cmd = proj.add_parser(name)
        cmd.add_argument("project")
        if name == "pack":
            cmd.add_argument("--output", required=True)
    unpack = proj.add_parser("unpack")
    unpack.add_argument("archive")
    unpack.add_argument("destination")
    table = sub.add_parser("table").add_subparsers(dest="action", required=True)
    imp = table.add_parser("import")
    imp.add_argument("project")
    imp.add_argument("file")
    imp.add_argument("--schema", required=True)
    imp.add_argument("--delimiter", default=",")
    imp.add_argument("--decimal", default=".")
    imp.add_argument("--missing-tokens", default='["NA","N/A","NULL"]')
    for name in ("profile", "transform"):
        cmd = table.add_parser(name)
        cmd.add_argument("project")
        cmd.add_argument("table_id")
        if name == "transform":
            cmd.add_argument("operation")
    analysis = sub.add_parser("analyze")
    analysis.add_argument("project")
    analysis.add_argument("spec")
    exp = sub.add_parser("experiment").add_subparsers(dest="action", required=True).add_parser("run")
    exp.add_argument("project")
    exp.add_argument("spec")
    plot = sub.add_parser("plot").add_subparsers(dest="action", required=True).add_parser("export")
    plot.add_argument("project")
    plot.add_argument("result_id")
    plot.add_argument("--format", choices=["svg", "png"], default="svg")
    plot.add_argument("--kind", default="default")
    plot.add_argument("--output", required=True)
    result = sub.add_parser("result").add_subparsers(dest="action", required=True).add_parser("export")
    result.add_argument("project")
    result.add_argument("result_id")
    result.add_argument("--format", choices=["json", "csv", "md"], default="json")
    result.add_argument("--output", required=True)
    ani = sub.add_parser("animate")
    ani.add_argument("project")
    ani.add_argument("result_id")
    ani.add_argument("--fps", type=int, default=24)
    ani.add_argument("--duration", type=float, default=2.)
    ani.add_argument("--output", required=True)
    exchange = sub.add_parser("exchange").add_subparsers(dest="action", required=True)
    export = exchange.add_parser("export")
    export.add_argument("project")
    export.add_argument("object_id")
    export.add_argument("--format", choices=["table-v1", "result-v1"], default="table-v1")
    export.add_argument("--output", required=True)
    imp = exchange.add_parser("import")
    imp.add_argument("project")
    imp.add_argument("source")
    gallery = sub.add_parser("gallery").add_subparsers(dest="action", required=True)
    gallery.add_parser("list")
    demo = gallery.add_parser("run")
    demo.add_argument("project")
    demo.add_argument("example_id")
    serve = sub.add_parser("serve")
    serve.add_argument("--port", type=int, default=8772)
    serve.add_argument("--workspace", default="workspace")
    return p


def execute(args):
    from . import sdk
    from .project.store import Project
    c = args.command
    if c == "doctor":
        return doctor()
    if c == "methods":
        from .registry import build_registry
        return sdk.list_methods() if args.action == "list" else build_registry().get(args.method).to_dict()
    if c == "serve":
        import uvicorn

        from .api.app import create_app
        require(1 <= args.port <= 65535, "Port outside range")
        sock = socket.socket()
        try:
            sock.bind(("127.0.0.1", args.port))
        except OSError as e:
            raise AetherStatsError("PORT_IN_USE", "Loopback port unavailable; choose --port") from e
        finally:
            sock.close()
        print(f"AetherStatistics http://127.0.0.1:{args.port}", file=sys.stderr)
        uvicorn.run(create_app(args.workspace, f"http://127.0.0.1:{args.port}"), host="127.0.0.1", port=args.port)
        return {"status": "stopped"}
    if c == "project" and args.action == "init":
        return Project.create(args.path, args.title).manifest()
    if c == "project" and args.action == "unpack":
        from .project.bundle import unpack
        return unpack(args.archive, args.destination).verify()
    if c == "gallery" and args.action == "list":
        from .gallery import list_examples
        return list_examples()
    project = Project(args.project)
    if c == "project":
        if args.action == "verify":
            return project.verify()
        if args.action == "replay":
            return sdk.replay_project(project)
        from .project.bundle import pack
        return {"archive": pack(project, args.output)}
    if c == "table":
        if args.action == "import":
            from .canonical import loads
            return {"table_id": sdk.import_table(project, args.file, read_json(args.schema), delimiter=args.delimiter,
                                                  decimal=args.decimal, missing_tokens=loads(args.missing_tokens))}
        if args.action == "profile":
            return sdk.profile_table(project, args.table_id)
        return {"table_id": sdk.transform_table(project, args.table_id, read_json(args.operation))}
    if c in {"analyze", "experiment"}:
        result = sdk.analyze(project, read_json(args.spec))
        return {"result_id": project.put(result.to_dict()), "result": result.to_dict()}
    if c == "gallery":
        from .gallery import load_example
        result = sdk.analyze(project, load_example(project, args.example_id))
        return {"result_id": project.put(result.to_dict()), "result": result.to_dict()}
    if c == "plot":
        from .render.static import export_figure
        plot = sdk.build_plot(project.get(args.result_id), kind=args.kind)
        require(Path(args.output).suffix == "."+args.format, "Output suffix must match format")
        return export_figure(plot, args.output)
    if c == "result":
        return {"output": sdk.export_result(project, args.result_id, args.output, args.format)}
    if c == "animate":
        from .render.frames import export_animation
        return export_animation(project.get(args.result_id), args.output, duration=args.duration, fps=args.fps)
    if c == "exchange":
        if args.action == "export":
            return sdk.exchange_export(project, args.object_id, args.output, args.format)
        return {"object_id": sdk.exchange_import(project, args.source)}
    raise AetherStatsError("UNKNOWN_COMMAND", "Unknown command")


def main(argv=None):
    try:
        value = execute(parser().parse_args(argv))
        sys.stdout.buffer.write(canonical(value)+b"\n")
        return 0
    except AetherStatsError as e:
        sys.stderr.buffer.write(canonical(e.to_dict())+b"\n")
        return {"HASH_MISMATCH": 4, "MISSING_CAPABILITY": 5, "CANCELLED": 130,
                "WORKER_FAILURE": 3, "NUMERICAL_FAILURE": 3}.get(e.code, 2)
    except KeyboardInterrupt:
        return 130
    except (OSError, ValueError) as e:
        sys.stderr.write(json.dumps({"error": {"code": "EXECUTION_FAILURE", "message": type(e).__name__}})+"\n")
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
