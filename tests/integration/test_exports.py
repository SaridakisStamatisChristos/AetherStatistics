import csv
import json

import pytest

from aetherstats.data.tables import export_table
from aetherstats.render.spec import build_plot
from aetherstats.render.static import export_figure
from aetherstats.reports import report
from aetherstats.sdk import analyze


def test_csv_formula_safe_is_distinct(table,project,tmp_path):
    tid=table(['s','n'],[['=1+1',-2],['-text',3],['',4],[None,5]],['string','int64'])
    raw,safe=tmp_path/'raw.csv',tmp_path/'safe.csv'
    a=export_table(project,tid,raw)
    b=export_table(project,tid,safe,spreadsheet_safe=True)
    with safe.open(newline='') as f:rows=list(csv.reader(f))
    assert rows[1]==["'=1+1",'-2'] and rows[2][0]=="'-text"
    assert a['sha256']!=b['sha256'] and a['validity']==b['validity']
    assert a['validity'][2][0] and not a['validity'][3][0]


def test_histogram_unequal_widths_and_manifest(table,project,tmp_path):
    tid=table(['x'],[[0],[1],[2],[3],[4]])
    result=analyze(project,{'method':'distribution.fit','table_id':tid,'roles':{'x':'x'},'parameters':{'bins':[0.,1.,4.]}})
    plot=build_plot(result)
    assert sum(a*b for a,b in zip(plot.series[0].y,plot.series[0].widths))==pytest.approx(1,abs=1e-12)
    m=export_figure(plot,tmp_path/'figure.svg')
    sidecar=json.loads((tmp_path/'figure.svg.plot.json').read_bytes())
    assert sidecar['series'][0]['widths']==[1.,3.]
    assert m['result_id']==result.semantic_id


def test_report_never_claims_no_effect_or_cause(project):
    r=analyze(project,{'method':'inference.binomial','parameters':{'k':8,'n':10}}).to_dict()
    for p in [.051,.001,1e-200]:
        r['values']['p']=p
        text=report(r)
        assert 'no effect' not in text and 'caused' not in text
        assert 'p: 0\n' not in text


def test_anova_report_uses_selected_alpha(table,project):
    tid=table(['v','g'],[[0,'A'],[1,'A'],[2,'A'],[2,'B'],[3,'B'],[4,'B']],['float64','string'])
    r=analyze(project,{'method':'inference.anova','table_id':tid,'roles':{'response':'v','group':'g'},
                       'parameters':{'order':['A','B'],'confidence':.99}}).to_dict()
    r['values']['p']=.03
    text=report(r)
    assert 'Do not reject' in text and 'alpha=0.01' in text


def test_heatmap_box_and_fit_views(table,project,tmp_path):
    tid=table(['x','y'],[[0,1],[1,3],[2,2],[3,4]])
    specs=[('descriptive.summary',{'x':'x'},['box','violin','ecdf','points']),
           ('descriptive.covariance',{'columns':['x','y']},['default','spearman']),
           ('regression.ols',{'response':'y','predictors':['x']},['fit','qq','leverage','coefficients'])]
    for method,roles,kinds in specs:
        result=analyze(project,{'method':method,'table_id':tid,'roles':roles})
        for kind in kinds:
            plot=build_plot(result,kind=kind)
            assert plot.series
            export_figure(plot,tmp_path/(method+kind+'.svg'))
    constant=table(['x'],[[2.],[2.],[2.]])
    result=analyze(project,{'method':'distribution.fit','table_id':constant,'roles':{'x':'x'}})
    assert result.status=='not_estimable' and not build_plot(result).series
