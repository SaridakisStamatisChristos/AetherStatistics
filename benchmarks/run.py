"""Equivalent-input accuracy gates followed by raw, untrimmed timing samples."""
import csv
import json
import os
import platform
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import psutil
from scipy import stats
from statsmodels.regression.linear_model import OLS
from threadpoolctl import threadpool_info, threadpool_limits

from aetherstats.canonical import digest
from aetherstats.contracts import ColumnSchema
from aetherstats.data.tables import import_table, profile_table
from aetherstats.experiments.runner import MonteCarloOptions, monte_carlo
from aetherstats.methods import descriptive, regression, resampling, tests
from aetherstats.render.frames import export_animation
from aetherstats.render.spec import build_plot
from aetherstats.render.static import render
from aetherstats.rng import generator
from aetherstats.sdk import analyze, create_project


def measure(fn,n=7):
    fn()
    raw=[]
    for _ in range(n):
        start=time.perf_counter();fn();raw.append(time.perf_counter()-start)
    return {'raw_seconds':raw,'median_seconds':float(np.median(raw)),'max_seconds':max(raw),'warmup_count':1,'repetitions':n}


def main():
    rng=generator(2026)
    a,b=rng.normal(size=50000),rng.normal(.1,2.,size=50000)
    report={'schema_version':'1.0','context':{'python':platform.python_version(),'os':platform.platform(),
            'cpu':platform.processor(),'logical_cpus':os.cpu_count(),'memory_total':psutil.virtual_memory().total,
            'blas':threadpool_info(),'seed':2026,'threads':1,'peak_rss_kind':'process peak_wset on Windows; current RSS otherwise'},'workloads':[]}
    with threadpool_limits(1):
        report['context']['blas_during_timing']=[{k:v for k,v in item.items() if k!='filepath'} for item in threadpool_info()]
        report['context']['blas']=[{k:v for k,v in item.items() if k!='filepath'} for item in report['context']['blas']]
        p=tests.GroupOptions(order=['A','B'])
        expected=stats.ttest_ind(a,b,equal_var=False)
        adapter=lambda:tests.independent()({'x':a,'y':b},p,2026)
        result=adapter()['values']
        assert abs(result['statistic']-expected.statistic)<1e-12 and abs(result['p']-expected.pvalue)<1e-12
        report['workloads'].append({'id':'welch-50k','input_hash':digest([a.tolist(),b.tolist()]),'shape':[50000,2],
            'accuracy':'passed before timing','adapter_compute':measure(adapter),
            'direct_scipy_compute':measure(lambda:stats.ttest_ind(a,b,equal_var=False)),
            'target_seconds':1.,'semantics':'Both Welch; application also computes raw CI and standardized effects, so no speedup claimed.'})
        x=rng.normal(size=(50000,10));y=x@np.arange(10)/10+rng.normal(size=50000)
        columns=[ColumnSchema(id=f'x{i}',label=f'x{i}',type='float64') for i in range(10)]
        data={'predictor_columns':columns,'predictor_rows':x.tolist(),'response':y,'row_ids':[f'r{i}' for i in range(len(x))]}
        p=regression.OLSOptions()
        fit=regression.ols(data,p,2026)['values']; direct=OLS(y,np.column_stack([np.ones(len(x)),x])).fit()
        assert np.allclose([c['estimate'] for c in fit['coefficients']],direct.params,rtol=1e-10,atol=1e-12)
        report['workloads'].append({'id':'ols-50kx10','shape':[50000,10],'input_hash':digest(x.tolist()),'accuracy':'passed before timing',
            'adapter_with_design_and_diagnostics':measure(lambda:regression.ols(data,p,2026),3),
            'direct_statsmodels_fit':measure(lambda:OLS(y,np.column_stack([np.ones(len(x)),x])).fit(),3),
            'target_seconds':3.,'semantics':'Same OLS fit; diagnostics/design overhead included only in adapter and disclosed.'})
        r=monte_carlo({},MonteCarloOptions(repetitions=10000),2026)['values']
        assert abs(r['estimate']-1/3)<5*np.sqrt(4/45/10000)
        report['workloads'].append({'id':'mc-10k','shape':[10000,1],'accuracy':'five predeclared theoretical SE',
            'end_to_end_adapter':measure(lambda:monte_carlo({},MonteCarloOptions(repetitions=10000),2026),3)})
        cold=[]
        for _ in range(3):
            start=time.perf_counter();subprocess.run([sys.executable,'-m','aetherstats','doctor','--json'],check=True,capture_output=True);cold.append(time.perf_counter()-start)
        report['workloads'].append({'id':'cold-doctor','raw_seconds':cold,'median_seconds':float(np.median(cold)),'target_seconds':5.})
        with tempfile.TemporaryDirectory(prefix='aether-benchmark-') as temp:
            root=Path(temp)
            dataset=generator(2026).normal(size=(100000,10))
            input_path=root/'100k.csv'
            with input_path.open('w',newline='') as f:
                writer=csv.writer(f);writer.writerow([f'x{i}' for i in range(10)]);writer.writerows(dataset)
            schema=[{'id':f'x{i}','label':f'x{i}','type':'float64'} for i in range(10)]
            serial=iter(range(100))
            def import_profile():
                project=create_project(root/f'p{next(serial)}')
                tid=import_table(project,input_path,schema)
                profile=profile_table(project,tid)
                assert profile['row_count']==100000 and all(c['missing']==0 for c in profile['columns'])
            report['workloads'].append({'id':'import-profile-100kx10','shape':[100000,10],
                'input_hash':digest(dataset.tolist()),'accuracy':'all rows included, zero missing before/through timing',
                'end_to_end':measure(import_profile,7),'target_seconds':5.})
            def summary_all():
                return [descriptive.summary({'x':dataset[:,j]},descriptive.SummaryOptions(),2026) for j in range(10)]
            check=summary_all()
            assert np.allclose([r['values']['mean'] for r in check],dataset.mean(axis=0),atol=1e-12)
            report['workloads'].append({'id':'descriptive-100kx10','shape':[100000,10],
                'accuracy':'means checked against direct batch reduction', 'compute_with_plot_arrays':measure(summary_all,7),
                'target_seconds':2.})
            mc_options=MonteCarloOptions(repetitions=100000)
            report['workloads'].append({'id':'mc-100k','shape':[100000,1],
                'accuracy':'same estimator/stream contract validated by earlier 10k gate and reference tests',
                'compute':measure(lambda:monte_carlo({},mc_options,2026),3),'target_seconds':2.})
            boot_data={'x':generator(2026).normal(size=100)}
            boot_options=resampling.BootstrapOptions(repetitions=10000)
            check=resampling.bootstrap(boot_data,boot_options,2026)
            assert check['values']['completed_replicates']==10000
            report['workloads'].append({'id':'bootstrap-10kx100','shape':[10000,100],
                'accuracy':'completed count and strict invalid-replicate policy checked before timing',
                'compute':measure(lambda:resampling.bootstrap(boot_data,boot_options,2026),3),'target_seconds':5.})
            result=analyze(None,{'method':'distribution.normal','parameters':{'points':10000}},publish=False)
            plot=build_plot(result)
            report['workloads'].append({'id':'render-10k','shape':[10000,1], 'accuracy':'PlotSpec validated before timing',
                'svg':measure(lambda:render(plot,root/'chart.svg'),7),'png':measure(lambda:render(plot,root/'chart.png'),7),
                'target_seconds':2.})
            mc=analyze(None,{'method':'experiment.monte_carlo','parameters':{'repetitions':100}},publish=False).to_dict()
            animation_ids=iter(range(100))
            report['workloads'].append({'id':'animation-48frames-1080p','shape':[48,1920,1080],
                'accuracy':'ffprobe size/duration and hashed frame manifest checked on every run',
                'end_to_end_encoding':measure(lambda:export_animation(mc,root/f'video{next(animation_ids)}.mp4'),3),
                'target_seconds':90.})
    memory=psutil.Process().memory_info()
    report['memory_bytes']=getattr(memory,'peak_wset',memory.rss)
    report['context']['versions']=analyze(None,{'method':'distribution.normal'},publish=False).provenance['dependencies']
    Path('evidence/benchmark.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print('Benchmark report written; raw samples retained, no speedup claim.')


if __name__=='__main__':main()
