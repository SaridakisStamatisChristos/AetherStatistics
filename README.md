# AetherStatistics

A local scientific statistics workbench for Python 3.11/3.12. Computation stays on the CPU and uses NumPy, SciPy and statsmodels. The browser, CLI and Python SDK share one validated registry. No account, paid API, GPU, Node build or runtime download is required.

**Development build 0.1.0; v1.0 is not qualified.** The [A–F requirement ledger](evidence/requirements.json) tracks all 30 subcampaigns. Cross-platform CI, independent R references and remaining acceptance checks must close before a release claim. G–L remain subsequent expansion work and are absent from the runnable registry.

![Actual workbench: imported observations and Welch result](evidence/screenshots/workbench-1366.png)

The current implementation includes typed CSV snapshots with separate missing masks and stable row IDs; descriptive/grouped summaries; eleven distribution families and normal/exponential MLE; t procedures, exact binomial/Fisher, chi-square, ANOVA, correlations and multiplicity; full-rank OLS with influence and prediction intervals; three conjugate Bayesian updates; fixed-plan Monte Carlo, strict bootstrap and exact/random permutation. Results retain assumptions, exclusions, diagnostics, raw values, hashes, seeds and dependency versions.

The local UI supports schema review, analysis forms, immutable result history, stored checkpoint playback, figure settings, SVG/PNG and JSON/CSV/Markdown export, and project pack/open. Sixteen editable synthetic gallery examples and five scheduled animation plans are packaged. Neutral exchange is fixture-based; native sibling compatibility is not claimed.

## Install and launch

From a source checkout, use the development installer. It installs exact hashed dependencies into an isolated environment; acquisition needs internet. No global PATH or execution policy is changed.

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1 -Dev -PythonExe C:\Python312\python.exe
.\aetherstats.ps1 doctor --json
.\aetherstats.ps1 serve --port 8772
```

```bash
bash install.sh --dev --python python3.12
bash aetherstats.sh doctor --json
bash aetherstats.sh serve --port 8772
```

Open `http://127.0.0.1:8772`. The service accepts only the configured loopback origin, checks Host and session tokens, and never opens a firewall. Stop with Ctrl+C. User projects live in the chosen `--workspace`, independently from the environment. Uninstall by removing the application environment; preserve your workspace and backups.

To keep dependencies outside the editor folder, pass `-EnvironmentPath PATH` or `--environment PATH`, then set `AETHERSTATS_ENV` to that path when using wrappers.

For a wheel installation, first build using the locked development environment:

```text
python -m build --no-isolation
python -m pip download --only-binary=:all: --require-hashes -r requirements.lock --dest wheelhouse
```

Copy the package wheel from `dist` into the matching OS/Python wheelhouse. Run `install.ps1 -Wheelhouse PATH` or `bash install.sh --wheelhouse PATH` on the offline machine. These use `--no-index`; no source compilation or executable downloads occur. Browser binaries are development/CI tools, not runtime requirements. FFmpeg and ffprobe are optional, user-installed external tools; PNG frame sequences work without them. See [installation and recovery](docs/installation.md).

## CLI and SDK

```text
aetherstats methods list --json
aetherstats methods describe inference.welch_t
aetherstats project init "My project"
aetherstats gallery run "My project" EX05
aetherstats project verify "My project"
aetherstats project replay "My project"
aetherstats project pack "My project" --output study.zip
aetherstats project unpack study.zip "Fresh project"
```

Use the printed `result_id` for `plot export`, `result export` and `animate`; `--help` describes each command. `table import` requires a reviewed schema file. JSON stdout is unrounded and machine-readable; errors go to stderr with stable codes.

```python
from aetherstats.sdk import create_project, analyze, verify_project
from aetherstats.gallery import load_example

project = create_project("My project")
result = analyze(project, load_example(project, "EX05"))
print(result.values["estimate"], result.values["interval"])
print(verify_project(project))
```

Examples create synthetic observations explicitly. Projects cannot execute Python formulas, scripts, pickle objects or remote references. Input snapshots and saved analyses are never overwritten by a parameter change. A replay is a separate attempt; original results remain intact. Exact random draws require the same NumPy/PCG64 environment; numerical portability uses declared tolerances.

## Verification

```text
python -m pytest tests/reference tests/properties tests/adversarial tests/integration
python -m pytest tests/e2e
python -m ruff check src tests scripts benchmarks
python -m mypy src/aetherstats
python scripts/schemas.py --check
python scripts/mutation.py
python scripts/offline_smoke.py
python scripts/wheel_smoke.py --wheelhouse PATH
python benchmarks/run.py
```

The full CI workflow includes Windows/Ubuntu × Python 3.11/3.12, real browser and spawned-worker tests, FFmpeg, wheel/sdist and offline installation. It also defines a dedicated base-R reference job. Workflow presence is not a successful CI run. Actual observations and open gates are in [evidence/status.md](evidence/status.md).

[Numerical contracts](docs/methods.md) · [UI guide](docs/ui.md) · [Architecture](docs/architecture.md) · [Third-party notices](THIRD_PARTY_NOTICES.md) · [Master handoff](docs/Master-Implementation-Handoff.md)

BSD-3-Clause, selected by the repository owner. Dependency license texts and a versioned inventory are retained separately. No scientific, medical, financial or causal conclusion is certified by this application.
