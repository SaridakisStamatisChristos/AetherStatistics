import json
import os
import re
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import urlopen

import psutil
import pytest
from playwright.sync_api import expect, sync_playwright


@pytest.mark.browser
def test_import_analysis_export_replay(tmp_path):
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    log_path = tmp_path/'server.log'
    with log_path.open('w') as log:
        backend_python=os.environ.get('AETHERSTATS_TEST_PYTHON',sys.executable)
        server = subprocess.Popen([backend_python, '-m', 'aetherstats', 'serve', '--port', str(port),
                                   '--workspace', str(tmp_path/'workspace')], stdout=log, stderr=log)
        try:
            base = f'http://127.0.0.1:{port}'
            for _ in range(150):
                try:
                    with urlopen(base+'/api/v1/health', timeout=1) as response:
                        if response.status == 200:
                            break
                except OSError:
                    time.sleep(.1)
            else:
                pytest.fail(log_path.read_text())
            with sync_playwright() as pw:
                browser = pw.chromium.launch()
                page = browser.new_page(viewport={'width': 1366, 'height': 768})
                errors, external = [], []
                page.on('pageerror', lambda e: errors.append(str(e)))
                page.on('request', lambda r: external.append(r.url) if not r.url.startswith(base) else None)
                page.goto(base)
                expect(page.locator('#project option')).to_have_count(1)
                # Native button names, keyboard activation, and current section state.
                expect(page.get_by_role('button', name='Open bundle')).to_have_count(1)
                expect(page.get_by_role('button', name='Analysis', exact=True)).to_have_attribute('aria-pressed', 'true')
                page.locator('#pack').focus()
                page.keyboard.press('Tab')
                expect(page.locator('#open-bundle')).to_be_focused()
                page.locator('#new-project').focus()
                page.keyboard.press('Enter')
                expect(page.locator('#new-dialog')).to_be_visible()
                page.keyboard.press('Escape')
                expect(page.locator('#new-dialog')).not_to_be_visible()
                data = tmp_path/'observations Ω.csv'
                data.write_text('value,group\n1,A\n2,A\n3,A\n2,B\n4,B\n6,B\n', encoding='utf-8')
                page.get_by_role('button', name='Data', exact=True).focus()
                page.keyboard.press('Enter')
                expect(page.locator('[data-tab=data]')).to_have_attribute('aria-pressed', 'true')
                expect(page.locator('[data-tab=analysis]')).to_have_attribute('aria-pressed', 'false')
                expect(page.locator('#data-panel')).to_be_visible()
                page.locator('#csv').set_input_files(data)
                page.locator('#preview').click()
                expect(page.locator('#schema')).to_have_value(re.compile('float64'))
                page.locator('#accept-schema').check()
                page.locator('#import').click()
                expect(page.locator('#data-table tbody tr')).to_have_count(6)
                page.locator('[data-tab=analysis]').click()
                page.locator('#method').select_option('inference.welch_t')
                page.locator('[data-role=response]').select_option('c1')
                page.locator('[data-role=group]').select_option('c2')
                page.locator('[data-parameter=order]').fill('["A","B"]')
                page.locator('#run').click()
                expect(page.locator('#freshness')).to_contain_text('Saved result', timeout=20000)
                expect(page.locator('#result-json')).to_contain_text('inference.welch_t')
                expect(page.locator('#chart svg')).to_have_count(1)
                page.locator('[data-parameter=confidence]').fill('0.99')
                page.locator('[data-parameter=confidence]').press('Tab')
                expect(page.locator('#freshness')).to_contain_text('Prior result')
                page.reload()
                expect(page.locator('[data-parameter=confidence]')).to_have_value('0.99')
                expect(page.locator('#freshness')).to_contain_text('Prior result')
                screenshots = Path('evidence/screenshots')
                screenshots.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(screenshots/'workbench-1366.png'), full_page=True)
                page.locator('#export-format').select_option('json')
                with page.expect_download() as downloaded:
                    page.locator('#export').click()
                dest = tmp_path/'result.json'
                downloaded.value.save_as(dest)
                assert json.loads(dest.read_bytes())['values']['estimate'] == -2
                pending=[]
                page.route('**/api/v1/gallery/EX09/prepare',lambda route:pending.append(route))
                with page.expect_request('**/api/v1/gallery/EX09/prepare'):
                    page.locator('#gallery button').filter(has_text='EX09').click()
                expect(page.locator('#run')).to_be_disabled()
                assert len(pending)==1
                pending[0].continue_()
                expect(page.locator('#method')).to_have_value('regression.ols')
                page.locator('#run').click()
                expect(page.locator('#result-json')).to_contain_text('regression.ols', timeout=20000)
                expect(page.locator('#run-state')).to_contain_text('succeeded', timeout=20000)
                page.set_viewport_size({'width': 1024, 'height': 768})
                assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
                page.screenshot(path=str(screenshots/'workbench-1024.png'), full_page=True)
                page.locator('#theme').click()
                page.screenshot(path=str(screenshots/'workbench-dark.png'), full_page=True)
                page.locator('[data-tab=experiment]').click()
                page.locator('#animation-source').select_option('AN03')
                page.locator('#duration').fill('0.1')
                page.locator('#prepare-animation').click()
                expect(page.locator('#animation-specs')).to_have_value(re.compile('bayes.beta_binomial'))
                page.locator('#export-animation').click()
                expect(page.locator('#download-animation')).to_be_visible(timeout=20000)
                expect(page.locator('#frame-label')).to_contain_text('Stored scheduled frame',timeout=20000)
                page.locator('#seek').fill('50')
                expect(page.locator('#frame-label')).to_contain_text('2/3')
                page.locator('#seek').fill('0')
                expect(page.locator('#frame-label')).to_contain_text('1/3')
                with page.expect_download() as packed:
                    page.locator('#pack').click()
                archive = tmp_path/'portable.zip'
                packed.value.save_as(archive)
                page.locator('#open-bundle').focus()
                with page.expect_file_chooser() as chooser:
                    page.keyboard.press('Enter')
                chooser.value.set_files(archive)
                expect(page.locator('#project option')).to_have_count(2)
                page.reload()
                expect(page.locator('#project option')).to_have_count(2)
                assert errors == [], errors
                assert external == [], external
                browser.close()
        finally:
            children=psutil.Process(server.pid).children(recursive=True) if server.poll() is None else []
            for child in children:
                child.terminate()
            if server.poll() is None:
                server.terminate()
            server.wait(timeout=10)
            psutil.wait_procs(children,timeout=10)
