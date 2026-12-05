# Decisions and scope

2026-12-04: Remote successfully cloned; repository has no commits or files; unborn main. Work branch implementation/initial-af. No upstream CI exists.

The user explicitly adopted the handoff for A–F. G–L remain unimplemented roadmap. No authority inferred for push, merge, tag or publication. User selected BSD-3-Clause on 2026-12-04; LICENSE applied.

R7 manages contract/evidence; Trillion structures implementation; Algorithm Foundry governs reference/property tests; Cognitive Expansion supplies bounded alternative review; OmO native fallback applies (no omo_runtime exposed); Adversarial Reviewer and Assurance Kernel use separate falsification and acceptance passes. No standalone Aether Synthesis skill found. No independent worker/human review claimed.

Topology: contracts/errors/canonical -> project/data/RNG -> numerical methods -> registry -> SDK/CLI -> render/exchange -> bounded spawn API -> static UI. Scientific modules cannot import API/UI/render.

Batches: kernel and storage (A); distributions/inference (B/C); regression/Bayes/experiments (D); API/UI/render/exchange (E); references, adversarial qualification, packaging and evidence (F). Scoped checks after each batch, complete matrix only at final qualification.

Float canonicalization: Python 3.11/3.12 JSON shortest round-trip float repr, sorted keys, compact UTF-8, no nonfinite tokens or duplicate keys. Exact draw promises require same NumPy/PCG64; derived floats use method-specific tolerances.

Trust boundary: imported data/project are untrusted; same-user filesystem attackers out of scope. No arbitrary formulas, Python project code, pickle or network runtime dependencies.

F-001: Scoped core-first run: 45 passed, 1 failed. Malformed ZIP without manifest leaked FileNotFoundError (Windows zipfile normalized backslash member). Earliest invalidated phase GENERATE, project manifest validation. Added explicit manifest presence/symlink guard and hash-only object member names. Reverify storage and dependent core paths.

Development environment moved outside checkout to C:/Users/scsar/.codex/environments/aetherstatistics-py311 at user's request to remove 19,398 dependency files from editor workspace. No dependencies tracked in Git.

F-002: Latest FastAPI telemetry integration raised an upstream OpenTelemetry get_logger TypeError. Inspected installed provider configuration and explicitly disabled tracing/metrics/logs/automatic exporter configuration to preserve offline behavior. HTTP/SDK and cancellation rerun passed.

F-003: Browser test used a string predicate incompatible with restrictive CSP. Corrected the test to wait through an observable textarea value; did not relax CSP. Real browser workflow passed.

F-004: Reporting review found ANOVA narratives used default alpha when no interval was returned. SDK now retains selected confidence/alpha and report uses that alpha; dedicated .99-confidence regression passed.

F-005: Expanded benchmark exposed quadratic row-label construction in descriptive and correlation chart decimation: dict.get's default rebuilt all row strings for each plotted point. Stopped the identified benchmark processes, moved row-ID lookup outside the loop, and retained exact selected identity semantics. Re-run the 100k workload and dependent scientific/figure gates. The first expanded harness also had missing imports; that failure was a benchmark harness defect, fixed before rerun. No timings from failed/aborted runs are used as successful measurements.

F-006: Final resource review found exact combination counting would compute a huge integer even for random permutations and bootstrap lacked a total element-work cap. Added early bounded combination counting, explicit 100-million work caps and conservative frame staging budgets. Scoped numerical, adversarial, API and media gates passed (resource-closure.xml); no stochastic seed or statistical acceptance rule changed.

F-007: Figure review found degenerate MLE results could reach missing histogram fields, and inapplicable view selections silently fell through. Added explicit non-estimable empty plot state and method-specific view validation/hiding. Scoped figure/gallery/browser gates rerun; chart builders never fit a model.

F-008: Preflight audit found some cross-field parameter contradictions were only rejected inside the worker. Registry validation now rejects reversed probability intervals, invalid count/exposure combinations, impossible contingency shapes/marginals, mismatched multiplicity families and oversized Monte Carlo plans before scheduling. API tests confirm invalid Uniform bounds receive 422 without a job. Required bootstrap roles are also checked before scheduling.

F-009: Numerical boundary closure distinguishes provider tail underflow from exact zero in continuous tests and positive-support exact count tests, propagating a diagnostic through nested evidence. Mean/ANOVA adapters reject nonfinite reductions rather than reporting finite inference after overflow. OLS evidence now includes coefficient SE/t/p and the model F test; the R11 F=32/9, p=.2 oracle is executed. Scoped numerical/boundary/report/workflow suite passed (50 tests).

2026-12-05: User explicitly authorized commit and push. Published implementation/initial-af at 810bf2f99c542db34d93ed78968051f27ad9e223; remote ref equality observed. No merge, tag or release.

F-010: First hosted run 47452292889 failed before jobs started: GitHub reported invalid workflow YAML at line 25. Plain run scalars contained a colon-space sequence in --only-binary=:all:. Converted those commands to block scalars, quoted the on key, and added a real YAML parser check. Scientific checks did not execute in that run and remain unverified on hosted runners. Added PyYAML only to locked development tooling; runtime dependency scope unchanged.

F3/F5 closure review: existing hosted wheel smoke directly used venv/pip and did not invoke the native installer. Added a required native-installer lane within each matrix job: two offline installer invocations, preservation of a real project, wrapper doctor, socket-denied SDK smoke, and the actual browser workflow served by that freshly installed wheel. This adds verification rather than weakening the existing tests. The browser test can select a backend interpreter through AETHERSTATS_TEST_PYTHON; its default path is unchanged.

F-011: Hosted run 47452642579 passed both Ubuntu jobs and the independent R lane, but both Windows jobs failed the real browser flow: a gallery click followed immediately by Run submitted the previous Welch specification while OLS was still loading. This is a product race, not a reason to lengthen a timeout. Disable Run and conflicting configuration/navigation controls during asynchronous gallery/table/project/spec loading, restore them after the specification is complete, and guard submission. The browser reproducer deliberately holds the gallery response and asserts Run is disabled before releasing it, then verifies the actual OLS result. Existing assertion and timeout remain intact.

## R7 independent review follow-up

- F-012: explicit continuous evaluation domains reported constant omitted mass. Calculate actual tails; analytic normal CDF fixture tests the correction.
- F-013: an absolute SSE tolerance floor classified nonperfect small-unit OLS responses as perfect. Use normalized residual norm, reject unrepresentable nonzero SSE, and test positive response rescaling. Precompute training bounds; reject untyped prediction values.
- F-014: one explicitly declared descriptive group indexed a nonexistent second group; retain one-group contract. Use linear frequency counting without changing declared ordering.
- F-015: journal I/O failure could terminate the worker monitor or cause successful publication to be repeated during cleanup. Retry journal writes, isolate spawn/cleanup failures, and fault-test a transient write failure.
- F-016: table load materialized all raw rows before verifying declared count. Bound row parsing by declared dimensions and reject mismatched validity/row metadata.

These are pre-release correctness repairs, not changes to estimands. Saved results are immutable; replay of affected older results can show a difference and must not overwrite the original. No new method or G–L scope introduced. Verification pending on repaired revision.

- F-017: hosted run 47473979240 (9f5d365) passed 151 tests and 5/5 mutants on Ubuntu, but platform license collection raised TypeError for an email Header. Decode metadata with email policy.default and serialize all metadata strings explicitly. Retain the failed run.
- F-018: absolute permutation tie floor misclassified tiny-unit datasets. Center before comparisons and use data-relative tolerance; check exact assignment count across scales and translations.
- F-019: Bayesian likelihood evaluation allocated observation-by-grid arrays. Use sufficient statistics and compare with independent direct log densities; reject unrepresentable domains.
- F-020: figure settings could replace computed series, diagnostics or result identity. Allowlist presentation-only settings, preserve diagnostics, validate log geometry, and consolidate coefficient-series output; expose existing axes/font controls and optional legend/user annotation. Generated schemas include the new backward-compatible legend flag.
- F-021: multiple async submissions and project switches could redirect a running result. Lock conflicting controls before the first await and through terminal presentation; clear prior-project display. No cancellation semantics changed.
- F-022: repeated SciPy distribution dispatch dominated short Monte Carlo replicates. Use equivalent NumPy generator transformations while retaining SeedSequence/PCG64 identities; require bitwise provider parity for representative locked-provider draws. Comparative local microtest is not a release benchmark.

Each repaired surface requires exact-revision hosted requalification. No prior result is overwritten.
