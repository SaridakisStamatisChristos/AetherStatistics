import json
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import psutil
from playwright.sync_api import sync_playwright


def main():
    with tempfile.TemporaryDirectory(prefix='aether-ui-timing-') as temp:
        with socket.socket() as sock:
            sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
        with (Path(temp)/'server.log').open('w') as log:
            server=subprocess.Popen([sys.executable,'-m','aetherstats','serve','--port',str(port),'--workspace',str(Path(temp)/'workspace')],stdout=log,stderr=log)
            try:
                base=f'http://127.0.0.1:{port}'
                for _ in range(150):
                    try:
                        with urlopen(base+'/api/v1/health',timeout=1):break
                    except OSError:time.sleep(.1)
                with sync_playwright() as pw:
                    browser=pw.chromium.launch()
                    page=browser.new_page(viewport={'width':1366,'height':768})
                    page.goto(base)
                    page.locator('#project option').first.wait_for(state='attached')
                    samples=[]
                    for i in range(100):
                        samples.append(page.evaluate("""async (name)=>{const start=performance.now();document.querySelector('[data-tab='+name+']').click();await new Promise(requestAnimationFrame);return (performance.now()-start)/1000;}""",['figure','analysis','data','experiment'][i%4]))
                    browser.close()
                path=Path('evidence/benchmark.json')
                report=json.loads(path.read_text(encoding='utf-8'))
                report['workloads']=[w for w in report['workloads'] if w['id']!='ui-no-compute-tab']
                report['workloads'].append({'id':'ui-no-compute-tab','raw_seconds':samples,'repetitions':100,
                    'median_seconds':float(np.median(samples)),'p95_seconds':float(np.quantile(samples,.95)),
                    'target_seconds':.1,'semantics':'Tab activation through the next requestAnimationFrame; no scientific computation triggered.'})
                path.write_text(json.dumps(report,indent=2),encoding='utf-8')
                print('UI latency raw samples and p95 recorded')
            finally:
                children=psutil.Process(server.pid).children(recursive=True) if server.poll() is None else []
                for child in children:
                    child.terminate()
                if server.poll() is None:
                    server.terminate()
                server.wait(timeout=10)
                psutil.wait_procs(children,timeout=10)


if __name__=='__main__':main()
