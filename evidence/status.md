# A–F implementation evidence

Development candidate; v1.0 is NOT qualified. All 30 contracts are retained in requirements.json with code and evidence mappings. No G–L method is advertised.

Observed scoped checks: core 46 passed; continuous identities 15 passed; scientific expanded 65 passed; workbench/API/export/browser batch 8 passed; reliability 3 passed; five targeted source mutants killed. These overlap and must not be added as a unique test count. 48-frame MP4 verified through ffprobe. Actual workbench screenshots captured. Lint and mypy scoped checks executed. Wheel/sdist built. Offline SDK/renderer/archive/replay smoke passed with socket connections denied.

Consolidated local evidence (2026-12-05): 141/141 tests passed on Windows Python 3.11.9 and 141/141 on Windows Python 3.12.8 (the latter against the installed package wheel). No skipped tests. Ruff and mypy passed. Five targeted scientific mutants killed. Clean installed-wheel offline SDK/render/archive/replay smoke passed on both Python versions outside the checkout; the PowerShell offline installer and its second idempotent invocation passed. Actual HTTP, spawn/cancellation/restart, scheduled animation seeking, browser CSV→Welch→OLS→export→pack/open/reload, figure and 48-frame FFmpeg checks are included.

Benchmark raw samples in benchmark.json include all initial section-12 workload classes. Soft misses on this machine: import/profile 100k×10 ~6.9 s (target 5), descriptive with chart arrays ~5.3 s (target 2), 100k MC replicates ~4.3 s (target 2). Other observed workload targets met; no comparative speedup is claimed. Process peak working set observed ~495 MiB for the combined harness; this is not a per-workload incremental-memory proof. UI p95 is separately measured through the next animation frame. Exact samples/context are authoritative over these rounded summaries.

Open: exact committed-revision hosted Windows/Ubuntu x Python 3.11/3.12 CI; independent R output; per-platform license inventory and remaining per-criterion acceptance audit. Automated palette contrast and keyboard smoke are observed, not an independent screen-reader audit. Workflow files alone are not CI evidence. v1.0 remains unqualified.

The optional local R installer command was rejected by automatic approval review, reason reported as “blocked by policy.” No installation was claimed. No remote push, merge, tag, release or sibling writes performed.
