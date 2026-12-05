from pathlib import Path

import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

from ..canonical import canonical, digest, sha256
from ..errors import require
from .spec import PlotSpec

PALETTE = ["#12667b", "#a44417", "#5c4092", "#267040", "#8e345c"]


def render(plot, output, format=None):
    plot = plot if isinstance(plot, PlotSpec) else PlotSpec.model_validate(plot)
    output = Path(output)
    format = format or output.suffix.lstrip(".")
    require(format in {"svg", "png"}, "Only SVG/PNG static formats are supported")
    fig = Figure(figsize=(plot.width/100, plot.height/100), dpi=100, layout="constrained")
    FigureCanvasAgg(fig)
    ax = fig.add_subplot()
    for i, s in enumerate(plot.series):
        color = PALETTE[i % len(PALETTE)] if plot.palette == "color" else str(.15+.12*(i % 5))
        x = np.array([np.nan if v is None else v for v in s.x])
        y = np.array([np.nan if v is None else v for v in s.y])
        if s.kind=='heatmap':
            from matplotlib import colormaps
            from matplotlib.patches import Rectangle
            for px,py,value in zip(x,y,s.color_values):
                face=colormaps['Greys' if plot.palette=='grayscale' else 'RdBu_r']((value+1)/2) if value is not None else 'white'
                ax.add_patch(Rectangle((px-.5,py-.5),1,1,facecolor=face,edgecolor='#888888',hatch='///' if value is None else None))
                if value is not None:
                    ax.text(px,py,f'{value:.2f}',ha='center',va='center',color='white' if abs(value)>.6 else 'black')
        elif s.kind == "sticks":
            ax.vlines(x, 0, y, color=color, label=s.label)
            ax.plot(x, y, "o", color=color, markersize=3)
        elif s.kind == "points":
            ax.scatter(x, y, color=color, s=22, marker=["o", "s", "^", "D"][i % 4], label=s.label)
        elif s.kind == "bars":
            ax.bar(x, y, color=color, width=s.widths if s.widths is not None else float(np.min(np.diff(x))*.9) if len(x)>1 else .8, label=s.label)
        elif s.kind == "band":
            ax.fill_between(x, y, [np.nan if v is None else v for v in s.upper], color=color, alpha=.2, label=s.label)
        else:
            ax.plot(x, y, color=color, linestyle=["-", "--", "-.", ":"][i % 4],
                    drawstyle="steps-post" if s.kind == "step" else "default", label=s.label)
    ax.set(title=plot.title, xlabel=plot.x_label, ylabel=plot.y_label,
           xscale=plot.x_scale, yscale=plot.y_scale)
    ax.tick_params(labelsize=plot.font_size)
    if plot.x_limits:
        ax.set_xlim(*plot.x_limits)
    if plot.y_limits:
        ax.set_ylim(*plot.y_limits)
    ax.grid(alpha=.2)
    if plot.show_legend and ax.get_legend_handles_labels()[1]:
        ax.legend(fontsize=plot.font_size, loc="best")
    if plot.annotations:
        fig.text(.01, .005, "\n".join(plot.annotations[:3]), fontsize=max(8, plot.font_size-2))
    fig.savefig(output, format=format, metadata={"Creator": "AetherStatistics"})
    fig.clear()
    return str(output)


def export_figure(plot, output):
    path = Path(render(plot, output))
    data = canonical(plot.to_dict())
    sidecar = path.with_suffix(path.suffix+".plot.json")
    sidecar.write_bytes(data)
    manifest = {"schema_version": "1.0", "result_id": plot.result_id, "plot_hash": digest(plot.to_dict()),
                "artifacts": {path.name: sha256(path.read_bytes()), sidecar.name: sha256(data)}}
    path.with_suffix(path.suffix+".manifest.json").write_bytes(canonical(manifest))
    return manifest
