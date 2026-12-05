# A–F implementation evidence

Development candidate; v1.0 is NOT qualified. All 30 contracts are retained in requirements.json with code and evidence mappings. No G–L method is advertised.

Observed scoped checks: core 46 passed; continuous identities 15 passed; scientific expanded 65 passed; workbench/API/export/browser batch 8 passed; reliability 3 passed; five targeted source mutants killed. These overlap and must not be added as a unique test count. 48-frame MP4 verified through ffprobe. Actual workbench screenshots captured. Lint and mypy scoped checks executed. Wheel/sdist built. Offline SDK/renderer/archive/replay smoke passed with socket connections denied.

Consolidated local evidence (2026-12-05): 142/142 tests passed on Windows Python 3.11.9 and 142/142 on Windows Python 3.12.8 (the latter against the installed package wheel). No skipped tests. Ruff and mypy passed. Five targeted scientific mutants killed. Clean installed-wheel offline SDK/render/archive/replay smoke passed on both Python versions outside the checkout; the PowerShell offline installer and its second idempotent invocation passed. Actual HTTP, spawn/cancellation/restart, scheduled animation seeking, browser CSV→Welch→OLS→export→pack/open/reload, figure and 48-frame FFmpeg checks are included.

Benchmark raw samples in benchmark.json include all initial section-12 workload classes. Soft misses on this machine: import/profile 100k×10 ~6.9 s (target 5), descriptive with chart arrays ~5.3 s (target 2), 100k MC replicates ~4.3 s (target 2). Other observed workload targets met; no comparative speedup is claimed. Process peak working set observed ~495 MiB for the combined harness; this is not a per-workload incremental-memory proof. UI p95 is separately measured through the next animation frame. Exact samples/context are authoritative over these rounded summaries.

Open: exact committed-revision hosted Windows/Ubuntu x Python 3.11/3.12 CI; independent R output; per-platform license inventory and remaining per-criterion acceptance audit. Automated palette contrast and keyboard smoke are observed, not an independent screen-reader audit. Workflow files alone are not CI evidence. v1.0 remains unqualified.

The optional local R installer command was rejected by automatic approval review, reason reported as “blocked by policy.” No installation was claimed. No remote push, merge, tag, release or sibling writes performed.

Hosted qualification update, 2026-12-05: branch publishing is explicitly authorized. Run 47452292889 failed workflow YAML before jobs; repaired with block scalars and parser validation. Run 47452642579 passed both Ubuntu jobs and the independent R lane; both Windows jobs exposed a gallery-loading/Run race (F-011). The product loading state and delayed-response browser regression are repaired locally. Native-installer/idempotence/wheel-backed browser checks have been added to the final matrix. R 4.3.3 output is frozen with source/data/artifact hashes and rechecked through production adapters. No all-platform pass or v1.0 qualification is asserted yet.

## R7 takeover

Run 47454233772 at d73bc7b42ba78569a32b93de6e6385e08d6c2342 passed all five hosted jobs, including native installer, wheel-backed browser gates and independent R. The subsequent R7 repair batch requires its own CI evidence. See evidence/r7-takeover.md for remaining qualification criteria. Historical evidence is preserved, not reattributed to changed source.

## Consolidation checkpoint — 2026-12-05

Exact source revision [`14233b5`](https://github.com/SaridakisStamatisChristos/AetherStatistics/commit/14233b5ef5e8030338c705051973a76cc19e5671); [hosted qualification run 47474811732](https://github.com/SaridakisStamatisChristos/AetherStatistics/actions/runs/47474811732) completed successfully in all five jobs. Each of the four Windows/Ubuntu × Python 3.11/3.12 jobs passed 163 tests (two dependency deprecation warnings), all five targeted mutations, static/schema checks, wheel/sdist, native installer and installed-wheel browser verification, offline/optional absence, FFmpeg and benchmarks. Each recorded 35 actual platform wheels and generated final manifests. Independent R passed. These are observed source-revision results; documentation-only consolidation does not change scientific code.

Remaining: per-criterion 30-row acceptance reconciliation, detailed review of collected platform wheel notices/native libraries and physical accessibility/reference-host performance acceptance where applicable. Artifact ZIP contents were not independently inspected through the connector. Historical local soft timing misses remain disclosed; new raw timings are in the Actions artifacts. No v1.0 certification is claimed. Owner authorized history-preserving integration into main, but no tag or published release. G–L remain future scope.

## Artifact reconciliation and focused repair — 2026-12-05

See [release reconciliation](release-reconciliation-2026-12-05.md) for all 30 rows, recovered artifact identities and verified hashes, actual benchmark measurements, native-license review boundaries, and a keyboard bundle repair with focused local tests. The earlier connector-access blocker is superseded; the exact candidate must pass hosted CI. Historical evidence remains immutable. No release certification.
