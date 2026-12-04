import math
import shutil
import subprocess
import time
from pathlib import Path

from ..canonical import canonical, digest, sha256
from ..errors import AetherStatsError, require
from .spec import PlotSpec, build_plot
from .static import render


def frame_plot(result, index, frame_count):
    require(type(index) is int and 0 <= index < frame_count, "Invalid frame index")
    plot = build_plot(result).to_dict()
    values = result["values"]
    if "checkpoints" in values:
        n = max(1, math.ceil((index+1)*len(values["checkpoints"])/frame_count))
        for series in plot["series"]:
            if series["label"] != "Analytic target":
                for key in ("x", "y", "upper"):
                    if series.get(key) is not None:
                        series[key] = series[key][:n]
        plot["annotations"].append(f'Stored checkpoint {n}/{len(values["checkpoints"])}; no resampling')
    elif "replicates" in values:
        import numpy as np
        n = max(1, math.ceil((index+1)*len(values["replicates"])/frame_count))
        # Fixed bins determined from full immutable result; frame reveals stored assignments.
        edges = np.histogram_bin_edges(values["replicates"], bins="auto")
        counts, _ = np.histogram(values["replicates"][:n], bins=edges)
        plot["series"][0]["y"] = counts.tolist()
        plot["annotations"].append(f'Stored replicates revealed {n}/{len(values["replicates"])}')
    else:
        raise AetherStatsError("INVALID_PARAMETER", "This result has no stored timeline. Use scheduled animation specifications.")
    return PlotSpec.model_validate(plot)


def scheduled_frames(project, specs, output, fps=24, *, width=1920, height=1080, cancel=None, progress=None):
    """Explicit scheduled specs, recomputed through core. No p-value interpolation."""
    from ..sdk import analyze
    require(0 < len(specs) <= 2000 and 1 <= fps <= 120, "Timeline budget")
    require(len(specs)*width*height*4<=512*1024**2,'Estimated frame staging budget','RESOURCE_LIMIT')
    output = Path(output)
    require(not output.exists(), "Frame destination exists", "CONFLICT")
    output.mkdir(parents=True)
    frames = []
    for i, spec in enumerate(specs):
        if cancel is not None and cancel.is_set():
            raise AetherStatsError("CANCELLED", "Timeline cancelled; no complete manifest written")
        result = analyze(project, spec, publish=False)
        plot = build_plot(result, width=width, height=height)
        name = f"frame-{i:06d}.png"
        render(plot, output/name)
        (output/f'frame-{i:06d}.plot.json').write_bytes(canonical(plot.to_dict()))
        frames.append({"index": i, "time": i/fps, "file": name, "sha256": sha256((output/name).read_bytes()),
                       "plot_hash": digest(plot.to_dict()), "result_id": result.semantic_id,
                       "spec_hash": result.spec_hash})
        if progress:
            progress(i+1,len(specs))
    manifest = {"schema_version": "1.0", "frame_count": len(specs), "fps": fps,
                "duration": len(specs)/fps, "frames": frames, "state": "complete"}
    (output/"manifest.json").write_bytes(canonical(manifest))
    return manifest


def export_animation(result, output, *, duration=2., fps=24, width=1920, height=1080, cancel=None, progress=None):
    require(type(fps) is int and 1 <= fps <= 120 and math.isfinite(duration) and duration > 0, "Invalid timeline duration/FPS")
    n = math.ceil(duration*fps)
    require(n <= 2000 and 320 <= width <= 3840 and 240 <= height <= 2160 and width % 2 == height % 2 == 0,
            "Timeline frame/dimension budget", "RESOURCE_LIMIT")
    require(n*width*height*4<=512*1024**2,'Estimated frame staging budget','RESOURCE_LIMIT')
    output = Path(output)
    video = output.suffix.lower() == ".mp4"
    if video:
        require(shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None,
                "FFmpeg/ffprobe unavailable. Export to a directory for PNG sequence fallback.", "MISSING_CAPABILITY")
        frame_dir = output.with_suffix(".frames")
    else:
        frame_dir = output
    require(not frame_dir.exists() and not output.exists(), "Animation destination exists", "CONFLICT")
    frame_dir.mkdir(parents=True)
    frames = []
    for i in range(n):
        if cancel is not None and cancel.is_set():
            raise AetherStatsError("CANCELLED", "Animation cancelled; partial frames have no complete manifest")
        plot = frame_plot(result, i, n).model_copy(update={"width": width, "height": height})
        name = f"frame-{i:06d}.png"
        render(plot, frame_dir/name)
        (frame_dir/f'frame-{i:06d}.plot.json').write_bytes(canonical(plot.to_dict()))
        frames.append({"index": i, "time": i/fps, "file": name, "sha256": sha256((frame_dir/name).read_bytes()),
                       "plot_hash": digest(plot.to_dict())})
        if progress:
            progress(i+1,n)
    manifest = {"schema_version": "1.0", "frame_count": n, "fps": fps, "duration": n/fps,
                "requested_duration": duration, "width": width, "height": height, "frames": frames,
                "result_id": result["semantic_id"], "state": "complete", "encoder": None}
    if video:
        command = [str(shutil.which("ffmpeg")), "-nostdin", "-v", "error", "-n", "-framerate", str(fps),
                   "-i", str(frame_dir/"frame-%06d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", str(output)]
        with tempfile_log(frame_dir/"encoder.log") as log:
            process = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=log)
            try:
                while process.poll() is None:
                    if cancel is not None and cancel.is_set():
                        process.terminate()
                        raise AetherStatsError("CANCELLED", "Encoder cancelled")
                    time.sleep(.05)
                require(process.returncode == 0, "FFmpeg encoding failed; PNG frames preserved", "ENCODER_FAILURE")
            finally:
                if process.poll() is None:
                    process.kill()
                process.wait(timeout=5)
        probe = subprocess.run([str(shutil.which("ffprobe")), "-v", "error", "-show_streams", "-show_format", "-of", "json", str(output)],
                               capture_output=True, check=True, timeout=30)
        from ..canonical import loads
        info = loads(probe.stdout)
        info.get('format',{}).pop('filename',None)
        stream = next(s for s in info["streams"] if s["codec_type"] == "video")
        require(stream["width"] == width and stream["height"] == height and
                abs(float(info["format"]["duration"])-n/fps) <= 1/fps+.02, "Encoded media verification mismatch")
        manifest["encoder"] = {"codec": stream["codec_name"], "sha256": sha256(output.read_bytes()), "probe": info}
    (frame_dir/"manifest.json").write_bytes(canonical(manifest))
    return manifest


def tempfile_log(path):
    return Path(path).open("wb")
