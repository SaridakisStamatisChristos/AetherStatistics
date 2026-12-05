from itertools import pairwise
from typing import Any, Literal

from pydantic import Field, model_validator

from ..contracts import Contract
from ..errors import require
from ..methods.common import Finite


class Series(Contract):
    label: str
    kind: Literal["line", "points", "sticks", "step", "bars", "band", "hline", "vline", "heatmap"] = "line"
    x: list[Finite | None]
    y: list[Finite | None]
    upper: list[Finite | None] | None = None
    row_ids: list[str] | None = None
    widths: list[Finite] | None = None
    color_values: list[Finite | None] | None = None

    @model_validator(mode="after")
    def shapes(self):
        if len(self.x) != len(self.y) or len(self.x) > 10000:
            raise ValueError("Series length mismatch or budget")
        if self.upper is not None and len(self.upper) != len(self.x):
            raise ValueError("Band length mismatch")
        if self.row_ids is not None and len(self.row_ids) != len(self.x):
            raise ValueError("Linked row length mismatch")
        if self.widths is not None and (len(self.widths)!=len(self.x) or any(v<=0 for v in self.widths)):
            raise ValueError("Bar widths must be positive and match series")
        if self.color_values is not None and len(self.color_values)!=len(self.x):
            raise ValueError("Heatmap cell length mismatch")
        return self


class PlotSpec(Contract):
    schema_version: Literal["1.0"] = "1.0"
    result_id: str
    title: str = Field(max_length=256)
    x_label: str = "x"
    y_label: str = "value"
    x_scale: Literal["linear", "log"] = "linear"
    y_scale: Literal["linear", "log"] = "linear"
    x_limits: list[Finite] | None = Field(default=None, min_length=2, max_length=2)
    y_limits: list[Finite] | None = Field(default=None, min_length=2, max_length=2)
    series: list[Series] = Field(max_length=32)
    annotations: list[str] = Field(default_factory=list, max_length=64)
    width: int = Field(default=1200, ge=320, le=3840)
    height: int = Field(default=700, ge=240, le=2160)
    font_size: float = Field(default=11., ge=8, le=32)
    palette: Literal["color", "grayscale"] = "color"
    show_legend: bool = True

    @model_validator(mode="after")
    def axes(self):
        for axis in ("x", "y"):
            limits = getattr(self, axis+"_limits")
            if limits is not None and limits[0] >= limits[1]:
                raise ValueError("Axis bounds must increase")
            if getattr(self, axis+"_scale") == "log":
                vals = [v for s in self.series for v in getattr(s, axis) if v is not None]
                if axis == "y":
                    vals.extend(v for s in self.series for v in (s.upper or []) if v is not None)
                    if any(s.kind in {"bars", "sticks"} for s in self.series):
                        raise ValueError("Zero-baseline bars and sticks require a linear y axis")
                elif any(s.kind == "bars" and s.widths is not None and
                         any(x is not None and x-w/2 <= 0 for x, w in zip(s.x, s.widths))
                         for s in self.series):
                    raise ValueError("Log x axis requires positive bar edges")
                if any(s.kind == "heatmap" for s in self.series):
                    raise ValueError("Heatmaps require linear axes")
                if any(v <= 0 for v in vals) or (limits is not None and limits[0] <= 0):
                    raise ValueError("Log axis requires strictly positive values; no silent zero omission")
        return self


def finite_series(values):
    return [v if isinstance(v, (int, float)) else None for v in values]


def build_plot(result, kind="default", **settings):
    r = result.to_dict() if hasattr(result, "to_dict") else result
    v, method = r["values"], r["method"]
    allowed_settings = {"title", "x_label", "y_label", "x_scale", "y_scale", "x_limits",
                        "y_limits", "width", "height", "font_size", "palette", "show_legend",
                        "user_annotation"}
    require(set(settings) <= allowed_settings, "Figure settings cannot replace scientific data or provenance")
    annotation = settings.pop("user_annotation", "")
    require(isinstance(annotation, str) and len(annotation) <= 256, "User annotation must be at most 256 characters")
    series, notes = [], list(dict.fromkeys(d["message"] for d in r["diagnostics"]))
    if r['status']=='not_estimable':
        notes.append("No estimable chart; inspect the explicit scientific state.")
        if annotation:
            notes.append("User annotation: " + annotation)
        empty={'result_id':r['semantic_id'],'title':method,'series':[],
               'annotations':notes}
        empty.update(settings)
        return PlotSpec(**empty)
    allowed={'default'}
    if method.startswith('distribution.'):
        allowed|={'ecdf','qq'} if method=='distribution.fit' else {'cdf'}
        if v.get('samples'):
            allowed.add('sample')
    elif method=='regression.ols':
        allowed|={'qq','coefficients','leverage'}
        if 'fit_grid' in v:
            allowed.add('fit')
    elif method.startswith('bayes.'):
        allowed.add('predictive')
    elif method=='descriptive.summary':
        allowed|={'ecdf','box','points'}
        if 'violin' in v:
            allowed.add('violin')
    elif method=='descriptive.covariance':
        allowed.add('spearman')
    elif 'scatter' in v:
        allowed.add('scatter')
    require(kind in allowed,'This chart view does not apply to the saved result',field='kind')
    x_label, y_label = "x", "value"
    defaults: dict[str,Any]={}
    def add(label, x, y, style="line", **kw):
        x,y=list(x),list(y)
        if len(x)>10000:
            import numpy as np
            numeric=np.array([v if isinstance(v,(int,float)) else np.nan for v in y])
            ids=set(np.linspace(0,len(x)-1,9998,dtype=int).tolist())
            if np.isfinite(numeric).any():
                ids.update([int(np.nanargmin(numeric)),int(np.nanargmax(numeric))])
            selected=sorted(ids)
            notes.append(f'{label}: displayed {len(selected)} of {len(x)} points; full-data result unchanged. Extrema retained.')
            x,y=[x[i] for i in selected],[y[i] for i in selected]
            for key in ('upper','row_ids','widths','color_values'):
                if kw.get(key) is not None:
                    kw[key]=[kw[key][i] for i in selected]
        series.append(Series(label=label, x=finite_series(x), y=finite_series(y), kind=style, **kw))
    if method.startswith("distribution.") and method != "distribution.fit":
        field = "cdf" if kind == "cdf" else "probability"
        if kind=='sample' and v['samples']:
            import numpy as np
            sample=np.array(v['samples'])
            if v['discrete']:
                locations,counts=np.unique(sample,return_counts=True)
                add('Seeded empirical mass',locations,counts/len(sample),'sticks')
            else:
                heights,edges=np.histogram(sample,bins='auto',density=True)
                add('Seeded sample density',(edges[:-1]+edges[1:])/2,heights,'bars',widths=np.diff(edges).tolist())
        add("CDF" if kind == "cdf" else v["probability_kind"], v["x"], v[field],
            "step" if v["discrete"] and kind == "cdf" else "sticks" if v["discrete"] else "line")
        if 'query_interval' in v and kind not in {'cdf','sample'}:
            bounds=v['query_interval']['bounds']
            indices=[i for i,x in enumerate(v['x']) if bounds[0]<=x<=bounds[1]]
            if v['discrete']:
                indices=[i for i in indices if (v['x'][i]>bounds[0] or v['query_interval']['lower_inclusive']) and
                         (v['x'][i]<bounds[1] or v['query_interval']['upper_inclusive'])]
                add('Queried masses',[v['x'][i] for i in indices],[v['probability'][i] for i in indices],'sticks')
            elif indices:
                add('Queried interval',[v['x'][i] for i in indices],[0.]*len(indices),'band',upper=finite_series([v['probability'][i] for i in indices]))
            notes.append(f'Interval probability = {v["interval_probability"]:.12g}; endpoint inclusivity is recorded in source.')
        y_label = "Cumulative probability" if kind == "cdf" else v["probability_kind"] + " (" + v["density_unit"] + ")"
        if v["omitted_mass"]:
            notes.append(f'Curve domain omits model mass {v["omitted_mass"]:.5g}.')
    elif method == "distribution.fit":
        if kind == "ecdf":
            add("ECDF (right-continuous)", v["ecdf_x"], v["ecdf_y"], "step")
            y_label = "Cumulative observed proportion"
        elif kind == "qq":
            add("Q–Q", v["qq_theoretical"], v["qq_observed"], "points")
        else:
            edges = v["bin_edges"]
            add("Histogram density", [(a+b)/2 for a, b in pairwise(edges)], v["histogram_density"], "bars",
                widths=[b-a for a,b in pairwise(edges)])
            notes.append("Density heights; bin edges are preserved in source result.")
            y_label = "Density"
    elif method == "regression.ols":
        if kind == "fit" and "fit_grid" in v:
            g=v["fit_grid"]
            name=g["predictor"]
            indices=list(range(len(v["response"])))
            if len(indices)>10000:
                import numpy as np
                indices=np.unique(np.linspace(0,len(indices)-1,10000,dtype=int)).tolist()
                notes.append(f'Displaying {len(indices)} of {len(v["response"])} observations; fit uses all eligible rows.')
            add("Observations",[v["numeric_predictors"][name][i] for i in indices], [v["response"][i] for i in indices],"points",
                row_ids=[v["row_ids"][i] for i in indices])
            add("OLS fitted mean",g["x"],g["mean"])
            if g["mean_lower"] is not None:
                add("Mean confidence interval",g["x"],g["mean_lower"],"band",upper=g["mean_upper"])
                add("New observation prediction interval",g["x"],g["observation_lower"],"band",upper=g["observation_upper"])
            x_label,y_label=name,"Response"
        elif kind == "qq":
            add("Residual Q–Q", v["qq_theoretical"], v["qq_observed"], "points")
            x_label, y_label = "Normal quantile", "Ordered residual"
        elif kind == "leverage":
            add("Leverage", range(len(v["leverage"])), v["leverage"], "points", row_ids=v["row_ids"])
        elif kind == "coefficients":
            coefficients = v["coefficients"]
            add("Coefficient estimates", range(len(coefficients)), [c["estimate"] for c in coefficients], "points")
            xs: list[int | None] = []
            ys: list[Any] = []
            for i, c in enumerate(coefficients):
                if c["interval"]:
                    xs.extend([i, i, None])
                    ys.extend([*c["interval"]["bounds"], None])
            if xs:
                add("Coefficient confidence intervals", xs, ys)
            x_label, y_label = "Coefficient index (source result order)", "Estimate"
            notes.append("Coefficient index follows the ordered coefficient table in the source result.")
        else:
            add("Residual vs fitted", v["fitted"], v["residuals"], "points", row_ids=v["row_ids"])
            add("Zero residual", [min(v["fitted"]), max(v["fitted"])], [0, 0])
            x_label, y_label = "Fitted response", "Residual"
    elif method.startswith("bayes."):
        if kind == "predictive":
            c = v["predictive"]
            add("Posterior predictive", c["x"], c["y"], "sticks" if c["discrete"] else "line")
        else:
            for label in ("prior", "posterior"):
                c = v[label]
                add(label.title(), c["x"], c["y"])
            notes.append("Prior and posterior are densities; likelihood is stored separately on its log scale.")
        y_label = "Probability mass / density (see series)"
    elif "checkpoints" in v:
        cps = v["checkpoints"]
        add("Monte Carlo mean", [x["completed"] for x in cps], [x["mean"] for x in cps])
        add("Analytic target", [cps[0]["completed"], cps[-1]["completed"]], [v["analytic_target"]]*2)
        add("Approx. ±1.96 MCSE", [c["completed"] for c in cps],
            [c["mean"]-1.96*c["mcse"] if c["mcse"] is not None else None for c in cps], "band",
            upper=[c["mean"]+1.96*c["mcse"] if c["mcse"] is not None else None for c in cps])
        x_label, y_label = "Completed independent replicates", "Estimate (Monte Carlo error)"
    elif "replicates" in v:
        import numpy as np
        hist, edges = np.histogram(v["replicates"], bins="auto")
        add("Stored replicate counts", (edges[:-1]+edges[1:])/2, hist, "bars")
        add("Observed statistic", [v["estimate"], v["estimate"]], [0, int(max(hist))])
    elif 'scatter' in v and kind in {'default','scatter'}:
        scatter=v['scatter']
        add('Eligible observations',scatter['x'],scatter['y'],'points',row_ids=scatter['row_ids'])
        notes.append(f'Displayed {scatter["displayed_count"]} of {scatter["full_count"]}; full-data association. Marginal means {scatter["marginal_mean"]}; sample SD {scatter["marginal_sample_sd"]}.')
        x_label,y_label='First variable','Second variable'
    elif "estimate" in v and isinstance(v["estimate"], (int, float)):
        add(v.get("effect_scale", "Estimate"), [v["estimate"]], [0], "points")
        if "interval" in v:
            ci = v["interval"]
            add(ci["kind"]+" interval", ci["bounds"], [0,0])
            notes.append(f'{ci["kind"]} interval, level {ci["level"]}; {ci["method"]}.')
        add("Null effect",[0,0],[-.4,.4])
        x_label,y_label = v.get("effect_scale", "Estimate"),"Analysis"
    elif "pearson" in v and "covariance" in v:
        matrix=v['spearman'] if kind=='spearman' else v['pearson']
        n=len(matrix)
        add('Spearman' if kind=='spearman' else 'Pearson',[j for i in range(n) for j in range(n)],
            [i for i in range(n) for j in range(n)],'heatmap',color_values=finite_series([x for row in matrix for x in row]))
        defaults.update(x_limits=[-.5,n-.5],y_limits=[-.5,n-.5])
        x_label=y_label='Column index: '+', '.join(v['columns'])
        notes.append('Divergent correlation scale −1 to +1. Undefined cells are patterned; common complete rows.')
    elif "mean" in v:
        if kind=="ecdf":
            add("ECDF, right-continuous",v["ecdf_x"],v["ecdf_y"],"step")
            y_label="Observed proportion"
        elif kind=="violin" and "violin" in v:
            density=v['violin']['density']
            maximum=max(density)
            add("Violin (Scott KDE)",[-d/maximum for d in density]+[d/maximum for d in reversed(density)],
                v['violin']['x']+list(reversed(v['violin']['x'])))
            x_label,y_label='Mirrored relative density','Observed value'
        elif kind=='box':
            box=v['box']
            add('Q1, median, Q3',[-.3,.3,.3,-.3,-.3],[box['q1'],box['q1'],box['q3'],box['q3'],box['q1']])
            add('Median',[-.3,.3],[box['median'],box['median']])
            add('Observed range (no outlier deletion)',[0,0],[box['min'],box['max']])
            x_label,y_label='Sample','Observed value'
        elif kind=="points":
            add("Observed values",range(len(v["observations"])),v["observations"],"points",row_ids=v["observation_row_ids"])
        else:
            edges=v["bin_edges"]
            add("Observed density",[(a+b)/2 for a,b in pairwise(edges)],v["histogram_density"],"bars",widths=[b-a for a,b in pairwise(edges)])
            y_label="Density (area normalized)"
        notes.append(f'Displayed {v["displayed_count"]} of {v["full_count"]}; estimates use full eligible sample.')
    elif "groups" in v:
        for i,g in enumerate(v["groups"]):
            if "observations" in g["values"]:
                obs=g["values"]["observations"]
                add(f'{g["group"]} (n={g["count"]})',[i]*len(obs),obs,"points")
    elif "frequencies" in v:
        freq = v["frequencies"]
        add("Counts", range(len(freq)), [x["count"] for x in freq], "bars")
        notes.append("Ordered categories: " + ", ".join(str(x["level"]) for x in freq))
    else:
        notes.append("This result has no estimable scalar chart; inspect the evidence table.")
    if annotation:
        notes.append("User annotation: " + annotation)
    options = {"result_id": r["semantic_id"], "title": method, "x_label": x_label, "y_label": y_label,
               "series": series, "annotations": notes}
    options.update(defaults)
    options.update(settings)
    return PlotSpec(**options)
