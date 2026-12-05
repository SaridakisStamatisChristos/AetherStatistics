<div align="center">

<img src="docs/images/statistics-laboratory.svg" alt="AetherStatistics: normal probability density, linear regression, and Monte Carlo convergence" width="100%">

# AetherStatistics

**A local-first scientific workstation for statistics, inference and reproducible experiments.**

*Explore distributions · analyze data · quantify uncertainty · reproduce and publish evidence*

[![Qualification](https://github.com/SaridakisStamatisChristos/AetherStatistics/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/SaridakisStamatisChristos/AetherStatistics/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB)
![Execution](https://img.shields.io/badge/Execution-local%20CPU-147D82)
![Version](https://img.shields.io/badge/Version-0.1.0-64748b)
[![License](https://img.shields.io/badge/License-BSD--3--Clause-blue.svg)](LICENSE)

[Quick start](#quick-start) · [Scientific laboratories](#scientific-laboratories) · [Workbench](#workbench) · [Architecture](#architecture) · [Verification](#verification)

</div>

> The banner and scientific plates below are original mathematical illustrations, not application screenshots or performance measurements.

## Overview

AetherStatistics brings probability, statistical inference, regression, Bayesian updating and reproducible simulation into one offline, CPU-first workbench. Its local browser interface, command line and Python SDK use the same validated scientific registry. It is intended for teaching, exploration and reproducible research workflows without an account, paid API, mandatory GPU or Node build.

**Development candidate 0.1.0.** The consolidated source revision has passed the full hosted qualification matrix; the recovered four-platform artifacts have now been reviewed for integrity; exact remaining acceptance, distribution-license and accessibility work is tracked in the [release reconciliation](evidence/release-reconciliation-2026-12-05.md). Integration into main is not a v1.0 certification, tag or published release.

## Scientific laboratories

| Laboratory | Explore |
| --- | --- |
| Probability | Normal, Uniform, Exponential, Student t, chi-square, F, Beta, Gamma, Bernoulli, Binomial and Poisson |
| Descriptive statistics | Typed CSV, explicit missing-data policy, frequencies, grouped summaries, covariance, ECDF, histograms and violin views |
| Classical inference | One-sample, paired, Welch and pooled t tests; binomial, Fisher, chi-square, ANOVA, Pearson/Spearman, Holm and BH |
| Regression | Full-rank OLS, explicit categorical coding and interactions, residual diagnostics, leverage, confidence and prediction intervals |
| Bayesian inference | Beta–Binomial, Gamma–Poisson and Normal mean with known observation variance |
| Scientific experiments | Fixed-plan Monte Carlo, bootstrap, exact/random permutation, parameter sweeps and deterministic random streams |
| Scientific publishing | SVG/PNG figures, JSON/CSV/Markdown reports, PNG timelines and optional FFmpeg MP4 |
| Reproducible exchange | Immutable snapshots, stable row identities, content hashes, result history, project bundles and replay |

<img src="docs/images/statistical-methods.svg" alt="Illustrative probability mass, posterior updating, and regression uncertainty" width="100%">

### Editable experiment gallery

Sixteen synthetic examples are included in the installed application. Every example can be inspected, edited, computed and exported.

| Gallery | Scientific experiments |
| --- | --- |
| EX01–EX04 | Normal tails, discrete probability, exponential waiting time, descriptive statistics |
| EX05–EX08 | Group differences, paired observations, proportions and contingency, ANOVA and multiplicity |
| EX09–EX12 | Regression, correlation, Beta–Binomial and conjugate posterior updating |
| EX13–EX16 | Monte Carlo integration, resampling, CLT and reproducible reporting |

Five editable animation plans (AN01–AN05) cover distribution sweeps, CLT, posterior updating, permutation and regression noise. Frames come from stored or explicitly recomputed numerical results; seeking does not resample or interpolate p-values.

## Workbench

![Actual application screenshot: statistical analysis at 1366 pixels](evidence/screenshots/workbench-1366.png)

*Actual application screenshot retained from the development evidence; not a mockup of the latest interface.*

<details>
<summary>Compact layout and dark theme screenshots</summary>

![Actual compact workbench](evidence/screenshots/workbench-1024.png)

![Actual dark workbench](evidence/screenshots/workbench-dark.png)

</details>

The interface supports explicit schema acceptance, editable analysis parameters, assumptions, included/excluded counts, result revisions, linked row selection, stored animation checkpoints and publication figure settings. Source results remain immutable. Display controls cannot replace computed series, diagnostics or provenance. See the [workbench guide](docs/ui.md).

## Architecture

```mermaid
flowchart TD
  UI[Local browser workbench] --> HTTP[Loopback FastAPI service]
  HTTP --> JOB[Spawned scientific worker]
  CLI[Command line] --> SDK[Shared SDK and validation]
  PY[Python SDK] --> SDK
  JOB --> SDK
  DATA[Typed immutable data snapshots] --> SDK
  SDK --> REG[Versioned method registry]
  REG --> NUM[NumPy SciPy statsmodels]
  NUM --> RES[Scientific result and diagnostics]
  RES --> STORE[Content-addressed project store]
  STORE --> PLOT[Authoritative PlotSpec]
  PLOT --> FIG[SVG PNG and frame sequences]
  STORE --> EXPORT[Reports bundles and replay]
```

The computation core does not depend on the browser, API or renderer. A local process boundary isolates scientific jobs; the parent validates and publishes completed results. The application uses established numerical libraries rather than reimplementing special functions. No arbitrary project code, pickle deserialization or remote references are executed.

### From observation to reproducible evidence

```mermaid
flowchart LR
  A[Import and review schema] --> B[Immutable snapshot]
  B --> C[Declare method and assumptions]
  C --> D[Validate and compute]
  D --> E[Inspect result and diagnostics]
  E --> F[Export or pack project]
  F --> G[Verify and replay]
  E --> C
```

Every result preserves input hashes, method version, parameter specification, sample inclusion, assumptions, seed policy and dependency provenance. Replays produce separate comparisons; they do not overwrite original results.

## Quick start

Clone the repository (main branch), then use the development installer.

```bash
git clone --branch main https://github.com/SaridakisStamatisChristos/AetherStatistics.git
cd AetherStatistics
```

 It installs exact hashed dependencies into an isolated environment; acquisition needs internet. No global PATH or execution policy is changed.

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

## Scientific scope and limitations

- Distribution tails use stable survival functions; display mass is computed from actual evaluated bounds.
- Missing observations are never silently imputed or dropped; complete-case exclusions are explicit.
- OLS requires a bounded, full-rank design. Confidence intervals and new-observation prediction intervals have different meanings. Perfect fits preserve point estimates but omit unsupported inference.
- Conjugate credible intervals are conditional on the declared prior and model, not frequentist confidence intervals.
- Monte Carlo streams use SeedSequence/PCG64 with per-replicate identifiers. Exact replay depends on the locked numerical environment; cross-environment comparisons use declared tolerances.
- No conclusion of causality, medical validity or financial suitability follows automatically from statistical significance. G–L advanced methods are not advertised as implemented.

See [statistical conventions](docs/methods.md) and [architecture](docs/architecture.md).

## Verification

The exact tested source revision [`14233b5`](https://github.com/SaridakisStamatisChristos/AetherStatistics/commit/14233b5ef5e8030338c705051973a76cc19e5671) passed [hosted qualification run 47474811732](https://github.com/SaridakisStamatisChristos/AetherStatistics/actions/runs/47474811732) on 2026-12-05.

| Environment | Complete suite | Mutation gate | Native installer / installed-wheel browser |
| --- | ---: | ---: | --- |
| Ubuntu 24.04 · Python 3.11 | 163 passed | 5/5 killed | Pass |
| Ubuntu 24.04 · Python 3.12 | 163 passed | 5/5 killed | Pass |
| Windows · Python 3.11 | 163 passed | 5/5 killed | Pass |
| Windows · Python 3.12 | 163 passed | 5/5 killed | Pass |
| Independent base-R reference | Pass | — | — |

The four qualification jobs additionally passed lint, type checking, schema drift, package builds, offline and optional-absence smoke tests, native installation, browser tests, FFmpeg and benchmark execution. Each produced a platform inventory of 35 dependency wheels, notice texts and native component paths, with final manifests. Collection does not itself constitute legal review.

```bash
python -m pytest
python -m ruff check src tests scripts benchmarks
python -m mypy src/aetherstats
python scripts/schemas.py --check
python scripts/mutation.py
python scripts/offline_smoke.py
python benchmarks/run.py
```

### Evidence and performance

| Historical local workload | Observed | Soft target |
| --- | ---: | ---: |
| Import and profile 100k × 10 | ~6.9 s | 5 s |
| Descriptive analysis with chart arrays | ~5.3 s | 2 s |
| 100k Monte Carlo replicates | ~4.3 s | 2 s |

These are earlier local measurements, not timings of the R7 optimized source. The [recovered hosted benchmark samples](evidence/release-reconciliation-2026-12-05.md#actual-measured-soft-target-results-median-seconds-ui-p95) disclose actual platform-specific soft misses. No speedup or reference-host performance claim is made. Automated palette/keyboard checks are not independent assistive-technology certification.

Read the [evidence status](evidence/status.md), [R7 takeover report](evidence/r7-takeover.md), [acceptance ledger](evidence/requirements.json) and [decision log](evidence/decisions.md). Green CI is not equivalent to 30/30 individually reconciled acceptance criteria.

## Roadmap

A–F provide the initial scientific workstation scope. G–L remain documented future work, including expanded regression and statistical design, advanced Bayesian models, multivariate and dependent-data methods, survival analysis and additional scientific interoperability. Read the complete [master implementation handoff](docs/Master-Implementation-Handoff.md) and [continuation checkpoint](docs/CONTINUE.md). No future capability is advertised in the runnable registry.

**G-a — Performance refinement:** the owner deferred soft-target optimization to the early G expansion. See [G-a](docs/Master-Implementation-Handoff.md#g-a--performance-refinement-of-the-af-baseline-supplemental) for measured baselines, profiling and scientific-preservation gates. This is planned work, not an initial integration blocker.

## License and dependencies

AetherStatistics is released under the [BSD 3-Clause License](LICENSE), with the original copyright notice retained. Third-party dependencies retain their respective licenses; see [third-party notices](THIRD_PARTY_NOTICES.md), [license review](docs/license-review.md) and [dependency inventory](evidence/sbom.json). No FFmpeg, R or browser binaries are redistributed in the application wheel.


## Integrated qualification checkpoint — 2026-12-05

The exact repair candidate [`2fbbaa4`](https://github.com/SaridakisStamatisChristos/AetherStatistics/commit/2fbbaa4d71c4761a7752f82c547db905a4662752) passed both [push qualification 47550196620](https://github.com/SaridakisStamatisChristos/AetherStatistics/actions/runs/47550196620) and [PR qualification 47550212782](https://github.com/SaridakisStamatisChristos/AetherStatistics/actions/runs/47550212782). Push-run logs were inspected for all four Windows/Ubuntu × Python 3.11/3.12 lanes: 173 tests passed per lane (692 test executions), two warnings per lane, and 5/5 targeted scientific mutations killed per lane. All five jobs succeeded including independent R, actual browser and native wheel installation. These results supersede the earlier local Chromium policy blocker and pending exact-candidate CI statements. The repair was integrated by regular merge [`7220be5`](https://github.com/SaridakisStamatisChristos/AetherStatistics/commit/7220be511dac2ea5aef63138ac1f7b1f615a3eb5) via [PR #1](https://github.com/SaridakisStamatisChristos/AetherStatistics/pull/1). Original archived evidence remains tied to its original SHA. The subsequent documentation checkpoint changes no runtime source or dependency versions. The existing 0.1.0 development-candidate designation remains; no strict v1.0 certification, tag or publication is asserted. Physical assistive-technology validation, soft-target performance work and residual exact acceptance assertions remain in the ledger.

**Distribution policy:** source and standalone application wheels only; users may acquire dependencies and create their own offline wheelhouse. Preassembled third-party binary bundles are outside the approved release scope. See [license review](docs/license-review.md#approved-distribution-scope--2026-12-05).
