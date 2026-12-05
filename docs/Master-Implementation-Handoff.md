# AetherStatistics — Master Implementation Handoff

**Wave III / 01 of 10 · Specification 1.0 · 3 December 2026**  
Target: https://github.com/SaridakisStamatisChristos/AetherStatistics  
Status: implementation contract, not implemented software. Initial release A–F; advanced release G–L. Exactly 60 subcampaigns. All implementation acceptance criteria below are prospective unless explicitly identified as executed reference calculations. No remote writes were performed while preparing this handoff.

## 1. Product charter

AetherStatistics is a local scientific workstation for making statistical arguments inspectable, reproducible, and visually intelligible. Its differentiator is not a new probability library or an attempt to replace R. It is the integration of a typed statistical method registry, immutable data snapshots, an experiment editor, publication-quality figures, diagnostic evidence, and deterministic replay in a lightweight Aether-compatible application. A result should be understandable from its data, assumptions, model, method version, random seed, uncertainty, warnings, and evidence, not from a green icon or a p-value alone.

Primary users are university students, teachers, researchers, engineers and analysts who want to work on an ordinary laptop without accounts, paid APIs, cloud services, GPUs, or a complex notebook environment. Secondary users are other Aether engines that need consistent uncertainty analysis over simulated observations. The program is useful for data small enough to fit a declared memory budget, with explicit expansion paths for large tables and long simulations. It does not purport to certify a real scientific conclusion, infer causality by default, or serve as regulated medical or financial decision software.

### 1.1 Deliverable and release boundary

A–F produce a self-contained, practical application: CSV import and data profiling; univariate probability models; descriptive summaries; classical inference with effects and confidence intervals; simple and multiple linear regression; a bounded set of conjugate Bayesian models; reproducible bootstrap, permutation and Monte Carlo experiments; local graphical editor, figures, animations, CLI, Python SDK, portable projects and verification. Every exposed method is fully wired to actual computation and its declared diagnostic policy. Scientific and usability gates are hard. The two-day sprint is a planning ambition for an experienced model-driven implementation workflow, not a guarantee or reason to fake closure. If a method cannot meet its gate, the release candidate is incomplete rather than quietly relabeled complete. Keep scope finite and use existing libraries.

G–L add generalized and robust regression, design and power, advanced Bayesian computation, multivariate and dependent data, evidence synthesis and causal sensitivity, scalable simulation and ecosystem interoperability. These campaigns are explicit work contracts, not initial-release stubs. The initial method registry must not advertise unimplemented advanced features as runnable. Discoverability may show a clearly separate roadmap, without inert buttons. Each later campaign preserves existing file formats and numerical semantics or uses a documented migration.

### 1.2 User workflows

1. **Explore a distribution:** open a gallery experiment, pick a family, change parameters with validated controls, inspect PDF/PMF, CDF and tail area, sample from a seeded generator, and animate convergence of sample moments. Export the same values through CLI or SDK. For discrete distributions plot sticks and masses, never a misleading smooth density.
2. **Analyze observations:** import local CSV, preview inferred column types and missing markers, explicitly accept a schema, inspect rows and distributions, choose a documented transform, select a method and analysis population, review assumptions, compute results and export a figure/table with the data snapshot ID.
3. **Compare groups:** specify independent versus paired units, hypothesis direction, confidence level and effect scale. Choose the supported t procedure or an explicit alternative. Inspect effect and interval alongside p-value; review observed exclusions, group sizes and diagnostic plots. Change one option and produce a new result revision, without rewriting the prior result.
4. **Fit a model:** select response and predictors, define intercept and categorical reference levels, confirm encoded design and rank, run OLS, view coefficients, residuals, influence, confidence versus prediction intervals, and the original observations. Save a reproducible prediction grid; never silently extrapolate.
5. **Learn Bayesian inference:** choose Beta–Binomial, Gamma–Poisson or Normal mean with known variance; inspect prior, likelihood, posterior and predictive distributions with labels identifying each. Sweep prior strength or observed count; explain why posterior credible intervals and frequentist confidence intervals are not interchangeable.
6. **Run an experiment:** choose a declarative generator, set seed, sample size, repetitions and estimator, launch cancellable job, inspect Monte Carlo standard error and actual draw count. Save an animation based on stored checkpoints, not resampling at playback time.
7. **Reproduce a finding:** open a portable project, verify hashes and schema versions, inspect method/environment versions, rerun with the locked environment where available, compare semantic results and produce a replay report. If dependencies changed, preserve the original and classify the new run as a separate replay attempt.
8. **Publish:** export SVG, PNG, CSV/JSON and, if local FFmpeg is installed, MP4; attach a manifest that connects every figure to the immutable result and chart settings. Share an evidence bundle with AetherScholar or a neutral table with AetherGrid. No automatic uploading.

### 1.3 Non-goals and authority

No spreadsheet clone, SQL IDE, general notebook runtime, arbitrary Python/R execution from projects, full CAS, deep-learning platform, business dashboard SaaS, remote multi-user service, data warehouse, ETL orchestrator, automatic data cleaning, or complete JASP/jamovi feature parity. No automatic significance hunting, p-hacking recommendations, automatic causal claims, automated interpretation of sensitive individual data, medical recommendations or synthetic data described as measured. No general-purpose optimizer or differential-equation solver: call mature libraries behind bounded statistical adapters until optional AetherOptimization/AetherNumerics contracts are established. No scraping data, network telemetry, mandatory login, Docker, Redis, Node build, Blender or mandatory compilation/GPU in the reference runtime. No changes to neighboring repositories in this specification session. Future implementation must inspect target ownership/branch and avoid destructive rewrites or merging without authority.

## 2. Evidence, reuse and ecosystem boundaries

### 2.1 Observed repository facts

Read-only GitHub connector inspection on 2026-12-03 retrieved AetherMathStudio `README.md` (blob `94fe02105a8894d8d263d6b2aa25d944de7a403c`, [source](https://github.com/SaridakisStamatisChristos/AetherMathStudio/blob/main/README.md)). It describes Python 3.11/3.12, CPU-first browser studio, FastAPI loopback, editable JSON scenes, distribution visualizations for normal/uniform/exponential/binomial/Poisson, seeded PCG64, Monte Carlo pi, SVG/PNG/PDF/CSV/JSON/NPZ/MP4 and advanced mathematical scenes. Its README reports an integrated A–L release candidate and nine CI jobs; those claims are not independently re-run here. AetherStatistics must not duplicate that general scene engine or take over its mathematical teaching atlas.

AetherScholar `README.md` (blob `cc6fcabb87811499c070bb6acc12594899ddab4d`, [source](https://github.com/SaridakisStamatisChristos/Aetherscholar-/blob/main/README.md)) describes Python/SQLite research projects, systematic review screening, exact source spans, structured extraction, evidence dossiers and JSON export. Do not copy its database or redefine its identities. AetherStatistics owns the quantitative computation for effect-size synthesis, not literature discovery or adjudication.

The GitHub connector returned 404 for both metadata and README at the proposed AetherGrid and AetherStatistics names. This establishes only that those endpoints were not accessible, not that the repositories do not exist. Grid contract below is a provisional neutral interchange; implement against documented fixtures, then inspect the real repository before claiming interoperability. Target session must confirm target repository and branch first. Other Wave III engines are prospective in this handoff and their interfaces are not claimed to exist.

### 2.2 Existing software and selection

| Software | Useful capability | Decision and reason |
|---|---|---|
| R / CRAN | Comprehensive statistical ecosystem, reference methods and modeling | Independent optional oracle via offline scripts and frozen fixtures; no mandatory R installation, no R code imported into product. |
| JASP | Cross-platform classical and Bayesian GUI | Workflow benchmark; do not clone its analyses, visual assets or GPL-family implementation. |
| jamovi | Spreadsheet-style statistics, R-backed analysis | Study approachable workflow; avoid rebuilding its spreadsheet/R platform. |
| SciPy | Probability families, tails, test statistics, resampling, optimization primitives | Primary numerical provider, strict adapters and explicit supported domain; never reimplement special functions. |
| NumPy | Typed arrays, PCG64 generator, linear algebra | Primary arrays and RNG. Pin version and bit generator, store seed/substream metadata. |
| statsmodels | OLS, GLM, model statistics and diagnostics | Use OLS and influence in A–F; expand to GLMs and time-series in G/J. Cross-check with analytic and independent references. |
| pandas | Local table ingest and transformations | Core convenience for typed tabular data; avoid treating inferred dtype as user intent. |
| Matplotlib | Agg and SVG rendering | Single publication renderer; use immutable plot specs, no pyplot globals in jobs; reuse conventions rather than copying art. |
| PyMC + ArviZ | Bayesian sampling and diagnostics | Optional I campaign only; CPU path required, no improvised general sampler. Version-specific backend and inference-data adapters. |
| scikit-learn | PCA, preprocessing and CV | Optional J/G reuse for predictive evaluation, not default p-value oracle. |
| DuckDB / PyArrow | Columnar interchange and larger-than-memory querying | L campaign optional; no mandatory DB/server, no arbitrary SQL from project. |
| lifelines | Survival analysis | Optional J campaign Kaplan–Meier/Cox after censoring contracts. |
| FFmpeg/ffprobe | Local video encoding and media verification | Optional external tools; explicit capability report and PNG sequence fallback. |

Source anchors reviewed: [SciPy statistics API](https://docs.scipy.org/doc/scipy/reference/stats.html), [hypothesis tests](https://docs.scipy.org/doc/scipy/tutorial/stats/hypothesis_tests.html), [goodness-of-fit](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.goodness_of_fit.html), [statsmodels regression](https://www.statsmodels.org/stable/regression.html), [JASP](https://jasp-stats.org/), [ArviZ rank R-hat](https://python.arviz.org/en/stable/api/generated/arviz.rhat.html), [DuckDB Python](https://duckdb.org/docs/stable/clients/python/overview). Additional authoritative implementation reading: [NumPy RNG](https://numpy.org/doc/stable/reference/random/), [pandas](https://pandas.pydata.org/docs/), [Matplotlib](https://matplotlib.org/stable/), [PyMC](https://www.pymc.io/), [jamovi](https://www.jamovi.org/), [R](https://www.r-project.org/), [NIST engineering statistics handbook](https://www.itl.nist.gov/div898/handbook/). These are capability/design references, not verified compatibility of any future lockfile. License terms must be checked at the actual resolved versions; no license is inferred merely from public availability.

### 2.3 Ownership and interchange

| System | Owns | AetherStatistics sends/receives |
|---|---|---|
| AetherMathStudio | General mathematical scenes, symbolic/numerical illustration, lecture composition | Distribution parameter and curve arrays, labeled probability regions, experiment checkpoints, figures. Accept a neutral exported table. Do not import its private modules or promise its JSON schema without a pinned adapter test. |
| AetherGrid | Intended spreadsheet/table interaction | CSV plus typed schema and manifest, stable row keys, missing and units metadata; optional Arrow in L. No dependency at core. Exact native Grid mapping awaits inspection. |
| AetherScholar | Work identity, source text, review screening, claim/evidence links | Study identifiers, effect estimates, SE, outcome definitions, design labels and extraction provenance in/out; no automated evidence validation from a p-value. |
| AetherLife, Physics, Fluid, Bio, Cosmos, Quantum, Control, Signal | Domain simulation and observations | Run IDs, independent replicate IDs, time/group coordinates, units, observation arrays; keep correlation/dependence metadata. Never assume simulated time steps are independent replicates. |
| AetherOptimization / Numerics | Prospective reusable optimizer/linear algebra | Optional adapter with objective name, parameters, tolerances, solver status, constraints and residuals; local SciPy default until independent parity tests exist. |
| AetherEconomics / Materials | Domain models and measured/simulated datasets | Analysis snapshots, uncertainty summaries and regression diagnostics, no domain decisions inferred automatically. |
| Aether video tools | Media composition | SVG/PNG/frame sequence plus scene provenance and duration. No video engine required for statistics. |

All bridges use a versioned neutral `aether.exchange.table.v1` or `aether.exchange.result.v1` JSON envelope plus relative data references, hash and shape. This is a proposed interface, not an assertion of another engine's existing format. Native adapters may become optional packages after pinned compatibility testing. They cannot change the producer's semantics by guessing column roles or unit conversion. Import rejects incompatible major versions, verifies hashes, retains source system/version and original identifier, and creates a new local identity. Export includes enough schema to reconstruct rows; external consumers may ignore visual metadata but cannot silently change units. Standalone operation must be verified with all siblings absent.

## 3. Architecture decision record

**ADR-01: Python modular monolith, local browser UI.** Python 3.11/3.12, NumPy/SciPy/pandas/statsmodels/Matplotlib, FastAPI + Uvicorn, Pydantic for schemas, static HTML/CSS/ES modules and local SVG/canvas interaction. Choose a thin browser shell instead of Electron (runtime bloat), Qt (native packaging complexity), Streamlit (reactive rerun semantics and UI control limitations) or React build pipeline (unnecessary initial tooling). No mandatory Node. Python SDK is ordinary public functions and typed dataclasses/models, not an HTTP client. AetherMathStudio provides a precedent, not a code dependency. API defaults to `127.0.0.1:8772`, configurable port with explicit conflict error; never bind publicly by default. Local browser is native Windows/Ubuntu execution, not a cloud deployment.

**ADR-02: Single scientific core.** UI, CLI, batch runner and Python SDK invoke the same validated method registry; JavaScript never computes official statistics. Browser can draw previews using returned data but must mark any stale preview. Method adapters own numerical choices; plot builders consume results and cannot fit a model. No output parsing of statsmodels human summaries. Every method declares required roles, parameter schema, missing policy, assumptions, diagnostics, output schema, method semantic version, supported limits, tests and references.

**ADR-03: Immutable snapshots and explicit derivation.** Use ordinary project directories, JSON and `.npz` for numeric simulation arrays (no object arrays, allow_pickle=False), UTF-8 CSV for initial tables with separate typed schema, and content hashes. Use SQLite only in L if justified for indexing, not as the only record. Each analysis references exact table and specification hashes; mutations create new revisions. Do not serialize library result objects with pickle. For portable bundles use ZIP with a fixed manifest, path validation, no symlinks, extraction limits and atomic import into a fresh folder. Data rights belong to user; do not include local absolute paths or hidden personal data in published manifests unless explicitly opted in.

**ADR-04: Explicit random streams.** SeedSequence and PCG64 with per-replicate derived stream labels, no global RNG. For schedule-invariant replay use SeedSequence(root_entropy, spawn_key=(stable_stage_id, replicate_id)) with fixed numeric stage IDs in registry and a declared 32-bit replicate ID bound. Don't use Python hash() or worker index as an identity. A prefix of a longer run is identical on the same RNG/version when each replicate's inputs are identical. Across architectures use numeric tolerance rather than universal bitwise promises for BLAS and special functions; document exact-draw guarantees separately from derived floating outputs. No draw cancellation may be reported as a complete planned sample.

**ADR-05: bounded process jobs.** Fast calculations may run synchronously in CLI/SDK; HTTP analysis uses worker process with spawn-compatible top-level functions, bounded queues and cooperative cancellation between batches. One active expensive job by default, optional configured concurrency with threadpool limits. Use explicit job state machine; worker writes temporary output, parent validates and atomically publishes result. On cancellation race, commit under parent ownership with a defined order; no partial success result. Use Windows spawn and no reliance on fork. On restart identify interrupted jobs from journal, never resume from untrusted process memory. UI polls progress; no socket infrastructure necessary.

**ADR-06: reproducible plots over interactive snapshots.** Build a typed `PlotSpec` and numerical data arrays; UI renders interactive views locally using Canvas/SVG, static export renders same series through Matplotlib. Axis scales, units, transforms, limits, labels, bins, intervals, color grouping and legend are explicit. Do not guarantee pixel parity between browser and Matplotlib, require semantic parity. No external CDN/fonts. Default bundled redistributable font if licensed, or documented system fallback. Timeline interpolates only visual or declared model parameters; discrete model counts use step keyframes; statistical results must be recomputed at scheduled frames or use stored checkpoints, not interpolated as if independently calculated.

**ADR-07: extension restraint.** Future adapters register by explicit allowlist at installation, not by arbitrary code in shared projects. Optional capabilities are reported in `doctor`; missing optional backend blocks that specific method with structured error. No silent method substitution. Core CLI/SDK and UI run without optional PyMC, R, DuckDB, FFmpeg or GPU. Optional GPU L must demonstrate workload-specific end-to-end benefit over equivalent CPU semantics and independent numerical verification; CPU remains authoritative.

### 3.1 Repository tree (normative topology)

```text
AetherStatistics/
  AGENTS.md CLAUDE.md README.md LICENSE THIRD_PARTY_NOTICES.md
  pyproject.toml requirements.lock requirements-dev.lock
  locks/                       # per supported OS/Python wheels + hashes
  install.ps1 install.sh aetherstats.ps1 aetherstats.sh
  src/aetherstatistics/
    __init__.py __main__.py cli.py sdk.py config.py errors.py
    registry.py contracts.py diagnostics.py rng.py capabilities.py
    data/                      # ingest.py, types.py, transforms.py, snapshots.py
    methods/                   # distributions.py, descriptive.py, tests.py,
                               # regression.py, conjugate.py, resampling.py
    experiments/               # specs.py, runner.py, progress.py, demos.py
    project/                   # schema.py, store.py, migration.py, bundle.py
    render/                    # spec.py, static.py, frames.py, video.py
    api/                       # app.py, models.py, jobs.py, session.py
    web/                       # index.html, app.js, charts.js, styles.css, assets/
    exchange/                  # envelope.py, grid.py, mathstudio.py, scholar.py
    examples/                  # editable JSON and licensed/synthetic CSV
    schemas/                   # versioned JSON schemas packaged with wheel
  tests/
    unit/ reference/ properties/ adversarial/ integration/ e2e/ visual/
    fixtures/                  # hand-derived, NIST and independent oracle data
  benchmarks/                  # workloads, runner, baseline and report schema
  docs/                        # math contracts, methods, architecture, API,
                               # installation, UI guide, interoperability, ADRs
  evidence/                    # requirement ledger, gates, runs, benchmark reports
  scripts/                     # lock, wheelhouse, smoke, schema, license checks
  .github/workflows/ci.yml
```

Advanced modules appear only in their campaign: `methods/glm.py`, `design.py`, `bayes.py`, `multivariate.py`, `timeseries.py`, `survival.py`, `meta.py`, `causal.py`, `scale/`. Do not add a directory full of empty stubs. Keep initial method modules small by composing validated shared helpers; no base-class hierarchy that hides statistical choices. Core must not import API, browser, or rendering modules. Registry imports method implementations; method implementations never import registry at module load (registration via explicit construction). SDK uses registry and storage only; render consumes validated results. API jobs orchestrate SDK, render and project store. Exchange adapters cannot import private backend objects.

## 4. Data, API and operational contracts

### 4.1 Data model

`ColumnSchema`: stable ASCII identifier distinct from display label; type `float64`, `int64`, `bool`, `category`, `string`, `datetime_utc` (datetime may be stored but excluded from initial models unless explicitly converted); nullable; optional unit string; ordered category levels and reference if relevant; original source name. `TableSnapshot`: schema version, snapshot ID, ordered column descriptors, row count, stable string row IDs, relative payload path and SHA-256, source media type/hash, import settings and transform ancestry. Table ID is hash of canonical schema plus payload hash, not timestamp. Row IDs are assigned on import and preserved by filters/sorts; joins or resampling create separately specified identity semantics. Duplicate input headers require explicit renaming or rejection; duplicate values are not automatically duplicate experimental units.

Import accepts UTF-8/UTF-8 BOM, explicitly selected delimiter and decimal convention (initial default decimal point), bounded rows/columns/file size, strict numeric conversion and declared missing tokens. Preserve empty string versus missing through separate validity representation in canonical CSV (escaped strings or companion validity mask; choose companion mask for unambiguous round trip). Original input bytes retained optionally; derived typed payload is authoritative for replay. `int64` values beyond exact float64 integer range may be stored but reject conversion to statistical float unless explicitly acknowledged; never silently collapse distinct large identifiers. Boolean and categorical columns require explicit role, not numeric treatment by accident. Infinite input values are invalid, not missing. Timestamps normalized to UTC only if timezone is explicit; reject ambiguous local times. No formula execution; HTML rendering uses textContent. For spreadsheet-oriented CSV export, offer an explicit spreadsheet-safe variant escaping leading formula markers in string cells and label it as a different representation; canonical numeric negative values remain numeric and raw CSV is clearly identified.

`AnalysisSpec`: immutable ID/hash from canonical semantic JSON, method ID/version, table ID or synthetic generator, selected column IDs, row selection by IDs or transform ID, unit of observation, grouping/paired key, ordered roles, parameters, missing policy, hypothesis direction, confidence level, seed/stream policy, budget and requested outputs. Presentation preferences and creation timestamp excluded from semantic hash. Method registry supplies exact schemas; invalid combinations fail before scheduling. Missing policy defaults to `error` for inference and explicit `drop_complete_cases` alternative; profile reports valid/missing separately. Paired analyses perform complete-case filtering jointly on aligned pairs, with counts and excluded row IDs or bounded sidecar. No implicit imputation in A–F. No silently treating missing as zero.

`AnalysisResult`: schema version, analysis spec hash, input snapshot hashes, method ID and semantic version, dependency versions, platform/BLAS/thread settings, RNG state policy, sample counts, status (`ok`, `warning`, `not_estimable`), scalar estimates with units/scale and typed intervals, numerical arrays and axes, diagnostics with code/severity/message/context, method references, elapsed timings labeled as observed runtime, provenance and output hashes. Non-finite numerical values must never be emitted as JSON NaN/Infinity. Use `{"value":null,"state":"undefined","reason":"ZERO_VARIANCE"}` or signed infinity state where mathematically appropriate, e.g. log survival of impossible event; plot gaps explicit. Do not coerce undefined estimates or intervals to zero. A `not_estimable` result can be a valid scientific output, not a successful estimate; distinguish from invalid input and execution failure. Preserve raw unrounded numbers, round only display.

`ExperimentSpec`: generator enum and typed params, observation count, repetitions, estimator enum, seed, batch size, checkpoints, grid/timeline, stop mode (`fixed` initially), resource budget, output policy. `ExperimentResult`: completed replicates, sufficient summaries, optional individual values, checkpoint hashes, Monte Carlo uncertainty, cancellation state (journal only for incomplete A–F), warnings. Exact and simulated reference values carry different tags. `PlotSpec`: result ID, series references, plot family, axis labels/units/scales, domain, color and markers, group legend, data provenance, interval semantics, annotations and viewport. `TimelineSpec`: positive duration/fps, interpolation enum, fixed frame count `ceil(duration*fps)` for half-open times `i/fps`; keyframe bounds and deterministic schedule. MP4 duration is frame_count/fps, not necessarily requested duration exactly.

### 4.2 Minimal example project

The example is illustrative, with IDs assigned during validated creation; do not accept literal example IDs as verified hashes. A full valid fixture with actual hashes must be produced in A2.

```json
{
  "schema_version": "1.0",
  "title": "Independent group mean comparison",
  "analyses": [{
    "method": "inference.welch_t",
    "method_version": "1.0",
    "input": {"table_ref": "groups", "response": "value", "group": "arm", "order": ["A", "B"]},
    "parameters": {"alternative": "two-sided", "confidence": 0.95},
    "missing_policy": "error",
    "observation_unit": "participant"
  }],
  "plots": [{"kind": "effect_interval", "analysis_ref": 0}]
}
```

Runtime schemas use `additionalProperties: false` for semantic objects, versioned extension namespace for optional metadata, strict integers (reject bool where integer expected), finite numbers except explicit sentinel outputs, depth and string bounds. Canonical serialization uses UTF-8, stable sorted keys, compact separators, documented float canonicalization within supported Python versions, no duplicate JSON object keys and `allow_nan=False`; schema migrations retain previous raw bytes and old hashes. Use content IDs as identifiers, not authentication. Project save writes a staging file in same filesystem, flushes, atomically replaces manifest and retains recoverable old revision; update uses expected manifest revision to detect lost writes. Atomic rename is not a guarantee against all power loss; test crash boundaries and document file-system assumptions. Read-only open of unsupported future version is optional only if no semantic interpretation; never overwrite it.

### 4.3 Public SDK and CLI

Public Python namespace exposes `open_project`, `create_project`, `import_table`, `profile_table`, `list_methods`, `validate_spec`, `analyze`, `run_experiment`, `build_plot`, `export_result`, `verify_project`, `exchange_import`, `exchange_export`. Inputs are typed objects or explicit path handles, outputs immutable objects with `to_dict()`; exceptions subclass `AetherStatsError` with code, context and recoverable status. No `eval`, `exec`, dynamic formula imports or arbitrary shell. Predictor lists and interactions use structured terms, not user Python/Patsy expressions. Fit options are validated enum values. Document thread-safety: immutable inputs may be shared, project writes serialized per instance plus OS lock or optimistic revision check; concurrent writers from independent processes must not overwrite one another silently.

CLI executable `aetherstats` and wrappers accept the same flags in PowerShell/bash. `doctor --json`; `methods list --json`; `methods describe inference.welch_t`; `project init PATH`; `table import PROJECT FILE --schema SCHEMA.json`; `table profile PROJECT TABLE_ID`; `analyze PROJECT SPEC.json`; `experiment run PROJECT SPEC.json`; `plot export PROJECT RESULT_ID --format svg --output FILE`; `animate PROJECT EXPERIMENT_ID --fps 24 --output FILE`; `project verify PROJECT`; `project pack PROJECT --output FILE`; `project unpack FILE DEST`; `exchange export PROJECT TABLE_ID --format table-v1 --output DIR`; `serve --port 8772`. `--json` produces machine-readable stdout, logs stderr, no ANSI in machine mode; successful scientific result (including clearly tagged not-estimable) exit 0, invalid input 2, execution failure 3, verification mismatch 4, missing optional capability 5, cancellation 130. Document paths with spaces/Unicode. No network use for these commands except serving loopback. `--help` and `doctor` do not require a project.

### 4.4 HTTP contract

`GET /api/v1/capabilities`, `/methods`, `/methods/{id}`, `/health`, `/projects/{id}`, `/tables/{id}/profile`, `/results/{id}`, `/jobs/{id}`; `POST /api/v1/projects`, `/tables/import` (bounded multipart upload), `/analyses/validate`, `/analyses/run`, `/experiments/run`, `/jobs/{id}/cancel`, `/exports`, `/projects/{id}/save`. Use a workspace root chosen at startup; IDs map to validated local objects, never request arbitrary filesystem paths. Uploads use generated names and strict file limits; export via bounded download route or SDK path, not arbitrary local write through browser. JSON error envelope `{"error":{"code":"INVALID_PARAMETER","message":"Scale must be positive","field":"scale","details":{}}}`. HTTP 400 malformed, 422 domain, 404 unknown ID, 409 stale revision/state conflict, 413 budget, 503 worker/backend unavailable, 500 sanitized unexpected. Cancellation is idempotent for terminal cancelled jobs, conflict if already successfully published; progress counts monotonically, job results immutable. Health checks process liveness, capabilities disclose scientific readiness per backend. OpenAPI generated from actual routes, schema diff tested; no undocumented magic methods.

Default loopback only, Host and Origin checks (allow exact configured origin), same-origin no permissive CORS, per-session unpredictable token for mutating API calls and local workspace reads where appropriate, no external scripts, restrictive CSP, no absolute paths in HTTP errors. Local threat model includes malicious imported data and hostile web pages making localhost requests; does not claim defense against an attacker with full same-user filesystem access. Resource defaults: 100 MiB input, 1 million rows, 128 columns, 512 MiB estimated per job, 100k default max repetitions, max 2000 animation frames and one active expensive job. Limits configurable through explicit trusted startup flags, with actual shape/budget checks prior to allocation. ZIP expanded maximum 256 MiB by default, file count 2048, reject nested archives and path traversal, Windows reserved names and case-insensitive collisions. Reject untrusted expressions or external references by design. Optional server is not required for SDK use.

## 5. Numerical and scientific foundations

### 5.1 Common numerical semantics

Use IEEE float64 for scientific computations unless exact integer or rational arithmetic is appropriate. Declare parameter domains, support, units, shape and missing-data behavior per method. Floating cancellation, overflow and ill-conditioning are reported rather than concealed by clipping. Default deterministic comparison `abs(actual-reference) <= atol + rtol*abs(reference)` with fixture-specific tolerances; typical moderate scalar `atol=1e-12, rtol=1e-10`, linear algebra `atol=1e-10, rtol=1e-8` conditioned on matrix norms and condition numbers. Tail probabilities near zero use log probabilities or relative tolerances, not absolute tolerance that admits zero. For extreme valid values that underflow use log-domain representation and state; unsupported parameter regimes must be stated, not accepted as reliable. Exact integer counts, identifiers and discrete support endpoints use exact checks. Ensure warnings cannot be discarded by display or export.

Distinguish standard deviation of a population model from sample SD (`ddof=1`) and standard error. Confidence level in (0,1), alpha = 1-confidence; initially allow 0.5–0.9999 for interval methods to avoid accidental extreme requests, explicit method exception for probability explorer. p-values are tail probabilities under a specified null and test procedure; not probabilities of the null. Failure to reject is not proof of equivalence; absence of significance does not imply no effect. Intervals are method- and design-specific. Two-sided and one-sided interval/test consistency requires compatible construction, with separate bounds where not. No test automatically chosen based on a preliminary normality p-value. Assumptions recorded as `required`, `user_declared`, `diagnostic_observation`, or `not_assessed`; diagnostics cannot prove independence or randomization.

### 5.2 Distribution registry

Initial supported families: Normal(mu,sigma>0), Uniform(a<b), Exponential(rate>0), Student t(df>0, location, scale>0), Chi-square(df>0), F(df1>0,df2>0), Beta(a,b>0), Gamma(shape>0,rate>0), Bernoulli(p∈[0,1]), Binomial(n integer≥0,p), Poisson(lambda≥0). Public uses rate, adapter uses reciprocal scale for exponential/gamma. Negative support returns zero density/mass where mathematically appropriate, log probability negative infinity; noninteger inputs to PMF return zero, discrete CDF floors argument by definition. Poisson(0), Binomial(n=0) and p=0/1 are degenerate discrete distributions and must be explicitly tested; avoid division by zero in standardized summaries. Boundary density may be infinite (Beta shape below 1); represent as endpoint sentinel and plot open marker or asymptote, not arbitrary clipping. PDF units inverse x, PMF dimensionless; CDF monotonic right-continuous. `sf` not `1-cdf` for upper tails, `logcdf/logsf` for underflow. PPF endpoints may be infinite for unbounded support; discrete q=0 convention define as lower support endpoint in public API and adapt provider differences, q=1 upper support/infinite; for 0<q<1 verify F(k-1)<q≤F(k) with numerical tolerance near ties. Continuous ppf round-trip for interior probabilities, not on saturated tails. Means/variance only where moments exist (t mean df>1, variance df>2; F conditions); distinguish undefined and infinite where meaningful. No automatic moment-matching from undefined values.

Use SciPy distribution calls for PDF/CDF/SF/PPF and seeded `Generator` for draws, with explicit provider and version. Numerical integration of continuous densities for tests over known bounded/truncated supports, account omitted tail mass; exact summation for small discrete support. Sampling validation must test moments only when finite and MC tolerance appropriate; deterministic distribution values require tighter criteria. Fit Normal via MLE SD with ddof=0 and exponential with zero location; label MLE vs sample estimator. Additional fitted families only when supported and parameter constraints/GOF calibration explicit. Histograms with density normalize by count and bin width; compare total area, not height sum. For discrete support cap plotted points and show omitted tail mass.

### 5.3 Descriptive statistics and associations

Mean sum/n, variance sum squared deviations/(n-ddof), stable centered calculation, sample n≥2 for ddof1. Quantiles default linear Hyndman–Fan type 7 (`h=(n-1)p`, linear between order statistics); record method. Median absolute deviation raw vs normal-consistent scaled `1.4826...` explicitly. IQR Q3−Q1, skew/kurtosis with named bias convention and minimum n; report undefined for constant data. Covariance/correlation matrix default complete rows to ensure consistent sample set; pairwise optional later with counts and warning that matrix need not be PSD. Pearson r centered dot over norms, undefined for zero variance. Spearman uses average ranks for ties. Correlation is association not causation. Categorical tables include counts, denominators, missing count and ordered labels; zero cells retained if categories declared. Group summary preserves deterministic category ordering, including empty declared groups with counts zero and unavailable estimates. No silent removal of outliers; flag by declared rule and retain rows.

### 5.4 Classical inference

One-sample t: `t=(mean-mu0)/(s/sqrt(n))`, df=n−1, CI mean ± t quantile times SE. Paired test applies one-sample t to signed differences A−B on unique paired keys; duplicate or unmatched keys reject by default, explicit inner pairing reports losses. Independent Welch: `v1=s1²/n1`, `v2=s2²/n2`, SE=sqrt(v1+v2), df=(v1+v2)²/(v1²/(n1−1)+v2²/(n2−1)); effect mean(A)−mean(B). Pooled equal variance t only if explicitly selected; use pooled SD and df=n1+n2−2. Degenerate SE zero returns not-estimable rather than automated p=0/1; one group zero variance with positive total SE is mathematically evaluable with warning. Effects: raw mean difference with matching CI; optional standardized Cohen d with denominator and Hedges correction stated (use exact gamma ratio or named approximation, not mix); no standardized effect when pooled variance zero. Sign direction fixed by explicit group order in all tables and plots. For one-sided tests return confidence bound on compatible scale with open/infinite opposite bound.

Binomial exact two-sided probability uses probability-ordering convention of SciPy binomtest; interval Clopper–Pearson equal-tail is conservative and not necessarily inversion of that two-sided ordering. Wilson interval supported separately; handle k=0 and n, n>0. Pearson chi-square independence expected counts from marginals, df=(r−1)(c−1), zero marginal reject or explicit removal with counts, low expected frequency warning and suggestion of Fisher for 2×2. Fisher exact fixed margins, two-sided probability ordering, conditional test; distinguish sample odds ratio and conditional estimate. Pearson/Spearman tests with method and tie behavior specified; Spearman asymptotic p marked approximate for small samples. One-way ANOVA classical independent groups, equal variance model, between/within sums of squares, F with df=k−1,N−k; n≥2 each, residual variance zero not estimable. Report eta² (between/total) and no automatic post hoc testing. Initial tests do not promise validity under dependence, selection bias or multiple unplanned comparisons. Holm and BH adjust a declared complete family of finite p values; BH FDR guarantee under independence/appropriate positive dependence, Holm strong FWER without independence under valid marginal p-values. Preserve input order after sorting; ties deterministic; no hidden selection.

### 5.5 OLS and prediction

Model `y=Xβ+ε`, intercept explicit, full rank required for initial inferential fit, n>p, residual df=n−p. Compute statsmodels OLS on float64 design; rank/condition from SVD, no inverse of X'X for coefficient solution. Explicit rank threshold `max(n,p)*eps*s_max` default, warn when condition>1e8, refuse inferential result for numerically rank-deficient design or non-finite covariance. Record column coding and scaling (no default standardization). Coefficients and covariance, SSE, residual variance, R² with constant response handling, adjusted R², coefficient t intervals, F test where defined. Residual diagnostics: residual vs fitted, Q–Q, leverage, Cook distance, standardized residuals; do not present heuristic cutoffs as definitive exclusion. For classical homoscedastic normal-error model, mean CI uses `x0' Cov(β) x0`; new-observation prediction interval adds residual variance. If confidence intervals unavailable (zero residual variance or df) indicate why; predictions outside numeric training ranges flagged and unseen categorical levels rejected. Model comparisons require same rows/response and explicitly nested design for partial F. Data leakage: preprocessing fit on training fold only when CV added; inferential fit is not a held-out prediction claim.

### 5.6 Conjugate Bayesian inference

Beta(a,b) prior, k successes of n independent Bernoulli trials gives posterior Beta(a+k,b+n−k); predictive count m future trials Beta–Binomial; prior and posterior means, equal-tail credible interval and predictive mass. Gamma(a,b rate) prior with independent Poisson counts y_i and positive exposure t_i gives posterior Gamma(a+sum y,b+sum t), predictive for future exposure t* Negative Binomial with number parameter a_post and success probability b_post/(b_post+t*); clarify count model and parameterization. Normal prior mean m0, variance v0>0, known observation variance sigma²>0 and independent observations yields precision 1/vn=1/v0+n/sigma², mn=vn(m0/v0+sum x/sigma²), posterior N(mn,vn), predictive N(mn,vn+sigma²). n=0 allowed prior-only with no evidence. All priors proper, use log likelihood for plotting and label arbitrary likelihood scaling; not normalized as posterior. Numerical posterior tails use SciPy; no MCMC needed A–F. Credible intervals describe posterior under the specified model/prior, not frequentist coverage. Prior sensitivity includes contrasting explicit priors, does not hide influence. No automatic Bayes factors with improper prior or model selection defaults.

### 5.7 Simulation, resampling and uncertainty

For iid draws X and scalar g, estimator average g(X), SE sample SD of g/sqrt(N), finite variance assumption; report effective independent replicates (not sample count of dependent data). A Monte Carlo estimate of a Bernoulli event has plug-in SE sqrt(p_hat(1−p_hat)/N), which is misleadingly zero at all-success/failure; report Wilson interval and warning. Monte Carlo confidence interval is about simulation error, not underlying model uncertainty. Bootstrap resamples independent units with replacement, paired jointly; initial percentile interval using recorded quantile interpolation, optional basic interval, no default BCa until G/H with validated jackknife. Degenerate statistic returns explicit warning/not-estimable as applicable. Exact permutation enumerates assignments if combination count within budget, denominator all assignments; random permutations use `(b+1)/(B+1)` for suitable exchangeable randomization design, ties included, two-sided defined by absolute statistic when null centered and symmetry/design justified. Store method (exact vs random), count, observed statistic, seed and resolution. No mixing exact and approximate p silently. Use vectorized chunks; avoid allocating repetitions×n without budget. CLT demonstrations only for finite variance distributions; contrast Cauchy where applicable later without claiming finite standard error. Fixed sample plan, no repeated optional stopping presented as nominal CI/test.

### 5.8 Advanced scientific contracts (G–L)

GLM Bernoulli logit and Poisson log link using statsmodels with convergence status, separation detection, exposure offset log(t), dispersion assumptions, residual diagnostics and clear link versus response scale; no Wald output when separation invalidates it. Robust covariance HC3 for OLS is asymptotic, does not repair dependence. Quantile regression explicitly names quantile and covariance method. Predictive validation reports held-out loss and data split IDs, never compares training likelihood to held-out performance as if same metric.

Power and design require effect, variance, alpha, alternative, design, attrition assumption and integer sample size; noncentral t where available, Monte Carlo uncertainty otherwise. Factorial OLS designs explicitly code contrasts and check estimability; balanced versus unbalanced sums of squares types must be named. Sequential methods require predeclared spending/stopping; no optional stopping under fixed-sample thresholds. General Bayes uses supported bounded model templates, PyMC sampling diagnostics with independent chains, rank-normalized split R-hat, bulk/tail ESS, MCSE, divergences and energy diagnostics where applicable. Thresholds are triage not proof of convergence; insufficient diagnostics fail qualification. Prior/posterior predictive checks preserve scale and data. Simulation-based calibration rank uniformity requires correctly generated joint prior and data; distinguish algorithm calibration from model fit.

PCA centered with optional scaling, SVD, explained variance singular values squared/(n−1), sign ambiguity handled via subspace/projector comparison. Dependent series require time order and interval metadata; ACF denominator and missing handling explicit; AR models have stationarity constraints and forecast intervals conditional on fit; no iid bootstrap for serial data. Survival defines time origin, right censoring indicator, ties, Kaplan–Meier product limit and risk sets, Cox proportional hazards assumptions with diagnostics. Meta-analysis independent effect estimates on common scale with SE, inverse-variance weighted fixed effect, random effects method and heterogeneity uncertainty; do not pool dependent estimates as independent. Causal templates require stated DAG/identification assumptions; estimate association by default, causal labels only when user explicitly declares assumptions and method scope. Sensitivity analysis never proves absence of unmeasured confounding. Advanced scalable reduction compares against batch references; approximation algorithms declare error semantics, memory budgets and deterministic merge order. No GPU floating-point equality claim beyond measured parity contract.

## 6. Workbench and scientific visualization design

Design for a 1366×768 laptop and larger desktop, with responsive narrow layout rather than a tiny compressed dashboard. Main workspace: header with project name and dirty/revision indicator, left method and gallery navigation, center workbench with Data / Analysis / Experiment / Figure tabs, right contextual inspector and collapsible diagnostics drawer. Persistent status bar displays current input snapshot, run state, seed and backend. Prefer generous plot space, legible typography, neutral backgrounds, fine grid lines and restrained semantic accents. Light and dark themes use the same accessible data palettes; categorical palettes must remain distinguishable with markers or line styles and grayscale printing. No gradients or pseudo-3D effects that misrepresent area. No mandatory external assets. Provide keyboard focus, accessible labels, tab order, escape handling and numeric input rather than slider-only controls. Render text with escaping. All controls must change real specifications or views; unimplemented tools absent.

Data tab: virtualized bounded preview, row identities, type badges, missing counts, profile mini plots, explicit import settings and typed transformation preview. Analysis tab: schema-generated controls plus hand-crafted layouts for common workflows; show method name and alternative, assumptions, included/excluded counts, run button, result cards with effect/interval/statistic/df/p or posterior, diagnostics. A missing result says why. A plot click selects corresponding stable row IDs and never changes the analysis population until user applies a filter. Data and result revisions shown side by side for comparison, never mixed in one table. Experiment tab includes parameters, seed, replicate count, progress and cancellation, run history, fixed checkpoint timeline and analytic target. Figure tab offers chart editing (title, units, axis bounds, labels, size, palette, font size, legend, annotations) and preview with actual numerical series and export controls. Axis bounds changes do not refit a model.

Initial chart families: PDF/PMF with shaded interval and CDF view; sample histogram with reference curve in compatible normalization; ECDF steps; box and violin where density estimation defined (constant samples become point/box and a warning); grouped points with sample counts; scatter with linked marginal summaries; correlation heatmap with divergent scale and missing cells patterned; effect forest plot with null line and interval type; regression fit/confidence/prediction bands, residual panels and Q–Q; prior/likelihood/posterior and predictive panels; Monte Carlo running mean and uncertainty; bootstrap/permutation null distribution with observed line. Advanced: power curves, GLM response bands, factorial effects, trace/rank/autocorrelation plots, posterior predictive overlays, PCA biplot with scaling convention, survival risk tables, ACF, meta-analysis forest/funnel, sensitivity contours. Never show interval as filled area for a categorical count unless meaningful. Histograms with unequal bin widths label density; log axes require positive values or documented omission, never replace zero by epsilon invisibly. A broken or truncated axis is conspicuous. Downsample for viewing only; fit full eligible data. For scatter, deterministic stratified or bounded sample with shown n and full count; for ordered series preserve extrema. Static SVG/PNG generated from authoritative PlotSpec and arrays, not a screenshot of arbitrary HTML.

Animation gallery initial: evolving sample histogram against analytic density; CLT convergence for normal/exponential; posterior updating by fixed data prefix; permutation null distribution revealing samples with observed statistic; regression line under controlled synthetic noise; Monte Carlo estimate path with true target and simulated error. Each animation has editability, play/pause, seek, step, FPS/duration, reduced-motion default when requested, actual computed frames/checkpoints, and deterministic export. For sample-size/replicate changes use step transitions. For parameter sweeps, recompute at frame parameters or display previously computed samples; never imply smooth interpolation is a new fit. Frame labels include actual n/seed/parameter. MP4 exporter calls FFmpeg via argument list (no shell), 1080p default, even dimensions, yuv420p H.264 only when encoder available, report codec license/distribution considerations; PNG sequence fallback and separate manifest. ffprobe verifies frame dimensions/count or duration within one frame plus container tolerance. No external editor required.

## 7. Editable scientific gallery and evidence mapping

Each demo is packaged with a versioned JSON spec, local data or deterministic generator, instructions, learning question, expected qualitative and numerical results, independent fixture ID, diagnostics, chart spec, and editable parameters. A gallery test loads, validates, computes, renders and exports every initial demo on CPU. No reliance on external data downloads. Synthetic labels mandatory. Do not copy external dataset without license review; NIST public reference fixtures may be independently transcribed with provenance after verifying terms.

| ID | Experiment / demonstration | Verification target |
|---|---|---|
| EX01 | Normal tail and quantile | Phi(0)=0.5; upper tail at 8 remains positive; reflected tails |
| EX02 | Binomial and Poisson | Exact small support, p=0/1 and lambda=0 cases |
| EX03 | Exponential waiting time | rate=2 survival at x=1 equals exp(-2) |
| EX04 | Descriptive outliers and missing values | [1,2,3,4] mean 2.5, sample variance 5/3; explicit missing mask |
| EX05 | Group mean difference | Welch fixture R05; reversed order changes sign, not two-sided p |
| EX06 | Paired before/after | Differences [1,2,3] give mean 2 and t=2sqrt(3) |
| EX07 | Proportions and contingency | Exact binomial and Fisher small integer enumeration |
| EX08 | ANOVA and multiplicity | Hand-derived SSB/SSW and Holm/BH vector |
| EX09 | Regression lab | x=0,1,2,3; y=1,3,2,4 yields slope 0.8, intercept 1.3, SSE 1.8 |
| EX10 | Correlation and nonlinear association | y=x² on symmetric x yields zero Pearson despite deterministic dependence |
| EX11 | Beta–Binomial update | Beta(2,3), k=7,n=10 → Beta(9,6) |
| EX12 | Gamma–Poisson and Normal updates | Analytic posterior mean/variance and predictive values |
| EX13 | Monte Carlo integral | E[U²]=1/3, variance 4/45 for U(0,1) |
| EX14 | Bootstrap/permutation | Exact four-element permutation p=1/3 for absolute mean difference |
| EX15 | Sampling distribution and CLT | Sample mean variance sigma²/n; distinguish sample and simulation SE |
| EX16 | Reproducible report | Round-trip bundle and independent replay through SDK and CLI |
| EX17–20 | Logistic/Poisson/robust regression, power | G–H only: convergence and independent fixtures |
| EX21–24 | Posterior sampling, PCA, serial data, survival | I–J only: diagnostics/analytic subcases |
| EX25–28 | Meta-analysis, causal sensitivity, scalable simulation, exchange | K–L only: exact subcases, transfer and scale evidence |

## 8. Implementation campaigns — A–F initial release

Every subcampaign below is a mandatory contract for its release tier. Dependencies are genuine prerequisites and form a directed acyclic graph. Requirements describe implementation, not assertions about current code. Deliverables are repository-relative unless noted. Acceptance criteria are minimum evidence, in addition to global gates in section 11. Each must produce a ledger entry with revision, command, test output and any open failure. A passing test that calls only a mock or reference library without the production adapter is insufficient. Every subcampaign inherits no-network/CPU-first and supported-platform constraints. Use scoped verification during work; consolidated matrix only at release boundaries or when cross-platform risk warrants early testing.

### Campaign A — Scientific kernel and immutable data

#### A1 — Bootstrap contracts, packaging and method registry
**Dependencies:** none.

**Requirements:** Establish pyproject, editable and wheel installs, Python 3.11/3.12 compatibility, typed result/error model, explicit registry constructor with no arbitrary plugin execution. Method descriptors include semantic version, input roles, parameter JSON schema, finite/domain limits, assumption list, method reference and output types. Distinguish invalid requests from not-estimable results. Create requirement/decision ledger and lockfiles with reproducible resolution. No server dependency for scientific function execution even if installed in core bundle.

**Deliverables:** `pyproject.toml`, `contracts.py`, `registry.py`, `errors.py`, registry/schema tests, initial ADRs, CLI doctor entry point.

**Acceptance:** wheel imports from outside checkout; method IDs unique and schemas validate; unknown method/version and NaN rejected with stable code; duplicate registration test fails; core import does not initialize server or GUI; doctor returns capability and version JSON on both supported OS families. Registry lists only implemented methods.

#### A2 — Project schemas, snapshot storage and recovery
**Dependencies:** A1.

**Requirements:** Implement canonical serialization, hash-addressed data/analysis/result references, immutable revision creation, expected-revision save, strict schema validation and migration policy. Use same-filesystem staging, recoverable manifest history, bounded paths. Store original input optionally, no pickle. Archive format verifies contents before publication; extraction into new directory only. Document same-user trust boundary and non-guarantees around power loss.

**Deliverables:** project/schema/store/migration/bundle modules, JSON schemas, valid demo project with actual hash references, crash-injection and round-trip fixtures.

**Acceptance:** identical content produces same semantic ID; one-cell change produces different ID; save/load retains types, missing mask, row IDs; stale writer rejected; interrupted save leaves last valid manifest readable; corrupt hash, duplicate JSON key, symlink, traversal, case collision and unsupported major version rejected without overwriting user data. Pack/unpack equality checked by hashes.

#### A3 — Typed ingestion, profiling and data preparation
**Dependencies:** A2.

**Requirements:** Strict CSV import with preview and explicit typed schema, delimiter/decimal handling, bounded file and dimensions. Provide deterministic select/filter/sort, group assignment and explicit complete-case selection; retain lineage and stable row keys. Use restricted structured comparisons and typed literal values rather than code expressions. Support finite float/int, categorical, bool, string and UTC datetime as specified. Record actual parse errors, not guessed corrections.

**Deliverables:** data modules, import/profile CLI and SDK paths, fixtures for quoted delimiter, BOM, Unicode, missing, duplicate names, large integers, categorical empty levels and malformed CSV.

**Acceptance:** canonical round trip distinguishes empty string/missing/zero; Unicode and paths with spaces work; missing inference never silently substitutes; row IDs survive sort/filter; invalid float/infinity and out-of-range conversion rejected; a 10k-row fixture yields exact included/excluded counts. Resource rejection before excessive allocation is tested with declared shape and oversized file.

#### A4 — Descriptive and categorical statistics
**Dependencies:** A3.

**Requirements:** Implement count, missing, mean, median, sample/pop variance and SD, SE where justified, min/max, named quantiles, IQR, raw/scaled MAD, skew and excess kurtosis with conventions, grouped summaries and frequency tables. Use stable centered variance and explicit denominator. Provide covariance matrix and Pearson/Spearman descriptive associations on common eligible rows; preserve declared category order. No automatic outlier deletion.

**Deliverables:** `methods/descriptive.py`, profile result schemas, exact rational fixtures, property tests for translations/scalings and permutation, diagnostics for constant/empty input.

**Acceptance:** [1,2,3,4] matches R01 and median/IQR; shifted data at 1e12 retains expected sample variance; n=0/1, all missing, constant, ties and empty groups yield declared values/states; covariance symmetric and PSD within norm tolerance for complete-case input; Pearson undefined for constant, exact ±1 for nonconstant affine inputs. No nonfinite JSON output.

#### A5 — Shared RNG, experiment primitives and initial SDK
**Dependencies:** A1, A2.

**Requirements:** Central PCG64/SeedSequence implementation with numeric stream IDs, stable per-replicate generation, seed metadata and bounded chunk scheduling. Define experiment/result contracts and running mean/variance via stable reductions. Implement public SDK and basic CLI method listing, project validation and analyze path; avoid duplicated scientific code. Preserve sample count and error state when cancelled.

**Deliverables:** `rng.py`, `experiments/specs.py`, runner primitives, `sdk.py`, CLI and API-independent test harness, RNG golden fixtures with exact installed version.

**Acceptance:** same seed/spec/environment yields identical draws; different replicate IDs yield different test sequences (not proof of independence); batch sizes 1/7/64 and reordered tasks produce identical per-replicate draws; no global RNG state changes; unknown stream and out-of-range seed or replicate rejected; exact analytic running summary matches batch tolerance. CLI and SDK result semantic hashes match with timing/provenance differences excluded.

### Campaign B — Probability distributions and simulation explorer

#### B1 — Continuous distribution adapters
**Dependencies:** A1, A5.

**Requirements:** Register Normal, Uniform, Exponential, Student t, Chi-square, F, Beta and Gamma with support, typed parameters, units, moments, PDF, CDF, SF, log probabilities, PPF and sampling. Public rates mapped explicitly to scale, no hidden location for fixed-support models. Expose bounded numerical series and exact endpoint state. Delegate special functions to SciPy.

**Deliverables:** `methods/distributions.py`, continuous method descriptors, family fixtures, log-tail and normalization tests.

**Acceptance:** analytic R02 and R03; Normal sf(8)>0 and relative match to erfc; CDF monotonic for 101 ordered interior points, CDF/PPF round trips for probabilities 1e-6 to 1−1e-6 across representative parameters; integrate bounded density or account tails to 1e-7; Beta singular endpoints and t undefined moments not finite placeholders; invalid scale/shape raises domain error.

#### B2 — Discrete distribution adapters and tail semantics
**Dependencies:** B1.

**Requirements:** Implement Bernoulli, Binomial and Poisson with integer counts, support, PMF, CDF, SF, quantile and seeded samples. Public discrete quantile endpoint convention documented; plotted support bounded with omitted tail annotation. Avoid integer overflow in n and support generation; cap sample and plot request before computing. Return impossible outcomes exactly zero where representable and log state as specified.

**Deliverables:** discrete registry entries, exact small PMF fixtures via Fraction and math.comb, support/tail tests.

**Acceptance:** R04 exact Binomial masses and Poisson(0); noninteger PMF zero, CDF floor equivalence, all p=0/1 and n=0 cases; total mass exact small support to 1e-12; q interior satisfies quantile inequality away from ties; sampling dtype and range correct; no misleading density line for discrete series. Invalid noninteger n and p outside [0,1] rejected.

#### B3 — Probability areas, sample views and fitting
**Dependencies:** B1, B2, A4.

**Requirements:** Implement interval probability with explicit inclusivity (continuous endpoints irrelevant, discrete crucial), stable upper/lower-tail computations, density and count histograms, ECDF and Q–Q coordinates. Add Normal MLE and Exponential zero-location MLE with parameter uncertainty not claimed unless implemented; flag invalid/degenerate data. Separate known-parameter GOF from fitted-parameter testing; defer fitted GOF to H. Store plot arrays and labels in result.

**Deliverables:** probability-area helpers, fitting adapters, plot data definitions and normalization fixtures.

**Acceptance:** P(1≤X≤2) for discrete Binomial equals sum of two masses, empty interval zero, reversed bounds reject; far-tail probability matches stable oracle; density histogram area equals 1 within 1e-12 for unequal bins and valid total count; ECDF right-continuous and sorted; fitted normal mean/SD equals hand formulas, exponential rate n/sum for valid positive total. Degenerate MLE returns warning/not-estimable.

#### B4 — Monte Carlo estimator and running convergence
**Dependencies:** A5, B1, B2.

**Requirements:** Support bounded declarative estimators for sample mean, event probability, U² integral and sample variance. Fixed planned N, batch updates, checkpoint summary, SE and Wilson event uncertainty, analytic target for known examples, actual completed count. Distinguish replicate count from observations per replicate. Stable accumulation with reproducible stream ownership; no arbitrary Python code in an experiment file.

**Deliverables:** Monte Carlo runner, checkpoints, EX13/EX15 computation specs and seeded test suite.

**Acceptance:** exact reduction fixture R12 for supplied values; U² integral on fixed independent draws within 5 theoretical SE for a predeclared seed/budget; analytic variance target 4/45, not falsely inferred from observed tolerance; event zero successes yields nonzero Wilson upper bound; results from alternate batch size match draws and summary tolerance. Budget overrun refused and cancellation observed between bounded chunks.

#### B5 — Probability and convergence experiment gallery
**Dependencies:** B3, B4.

**Requirements:** Package editable EX01–03 and EX15 with probability query, seeded sample, histogram, CDF, CLT checkpoints and analytic labels. Define structured timeline data independent of renderer. Changing parameters creates new result revision, previous saved result preserved. Include unit-aware labels, valid parameter ranges and clear learning text on tail probability, sampling variation and finite variance.

**Deliverables:** gallery JSON, example loader, result plot fixtures, documentation for changing seeds/parameters.

**Acceptance:** every example computes without optional dependencies; two different seeds change sample outputs while analytic curve remains unchanged; normal and exponential sample-mean target variance matches analytic formula; stepwise sample sizes are exact integers; timeline seek does not resample; invalid edited parameter fails visibly without corrupting original. Full rendering exercised later in E/F, not required before numerical gate.

### Campaign C — Classical inference and effect estimation

#### C1 — One-sample and paired mean procedures
**Dependencies:** A3, A4, B1.

**Requirements:** One-sample and paired t procedures, typed alternative/confidence, explicit paired keys and signed difference, sample mean and SE, df, interval and assumptions. Paired alignment by key, not incidental order; explicit inner-match option reports unmatched units. Zero-variance and insufficient n handled via stated contract; use stable tail APIs. No normality test gate that chooses the analysis automatically.

**Deliverables:** `methods/tests.py`, one/paired descriptors, effect result structure, EX06 and paired-key fixtures.

**Acceptance:** R06 mean=2 and t=2sqrt(3); reverse pair sign changes t and interval, two-sided p invariant; shuffled rows do not alter aligned result; duplicated key, unpaired rows and missing policy tested; constant differences yield not-estimable; one-sided bounds correctly open and match compatible test. Verify against independent formula plus t-tail reference.

#### C2 — Independent group comparison and standardized effects
**Dependencies:** C1.

**Requirements:** Welch default with explicit equal-variance alternative; stable group order, df calculation, raw difference with CI, pooled Cohen d and Hedges g with denominator and correction named. Report group counts and variance warnings. Standardized estimate and raw difference not mixed in interval; if standardized CI not implemented, explicitly omit, never reuse raw interval. Reject groups with <2 eligible observations.

**Deliverables:** Welch/pooled adapters, effect plot schema, EX05, independent oracle tests.

**Acceptance:** R05 values including df and p; swap groups reverses estimate and interval; common translation invariance and positive rescaling of t; unequal n/variances against independent fixture; one zero variance and nonzero other warns but computes; both zero not-estimable. Effect signs and CI labels preserved in CLI and JSON.

#### C3 — Proportions and contingency analyses
**Dependencies:** B2, A4.

**Requirements:** Exact binomial test, Wilson and Clopper–Pearson intervals, chi-square independence with expected counts and explicit correction setting (default no Yates), Fisher exact 2×2 fixed margins. Label two-sided probability ordering, odds ratio convention and zero-cell state. Count inputs integral and nonnegative; denominator/population defined. Never label chi-square asymptotic approximation as exact.

**Deliverables:** count-method descriptors, contingency schema, EX07, exact enumeration oracle and edge fixtures.

**Acceptance:** R07 binomial p=0.109375 for k=8,n=10,p=.5; R08 chi-square=6.666... for specified table; Fisher p agrees with hypergeometric enumeration; k=0/n interval endpoints and zero marginals handled; invalid fractional or negative counts rejected; expected-count warning triggers at declared heuristic. Exact and asymptotic p values distinguished in output.

#### C4 — ANOVA, correlation inference and multiplicity
**Dependencies:** C2, C3, A4.

**Requirements:** One-way independent-group ANOVA and eta²; Pearson and Spearman tests with tie/small-sample caveats; Holm and BH family corrections via SciPy/statsmodels or independently verified implementation. Require declared group ordering and complete hypothesis family; no automatic post hoc claims. Document equal-variance and independence assumptions. Return both raw and adjusted p with hypothesis IDs.

**Deliverables:** adapters, multiplicity result schema, EX08/EX10, analytic SSB/SSW and multiple-test fixtures.

**Acceptance:** R09 ANOVA F=6, df=(1,4), eta²=3/5 for declared groups; R10 correction vectors exact to 1e-12; adjusted values within [0,1], monotone in sorted p, unchanged under input permutation modulo identities; symmetric nonlinearity Pearson=0; constant response/zero within variance handled. BH dependence limitation visible in metadata.

#### C5 — Inference review, evidence tables and assumptions
**Dependencies:** C1, C2, C3, C4.

**Requirements:** Unify result narratives using deterministic method-specific text, not an LLM. Render exact population, estimate, confidence level, interval type, statistic, df where applicable, p, alternative, effect and diagnostics; state “reject” or “do not reject” only relative to selected alpha, without truth or importance claims. Preserve analysis history and missing/exclusion audit. Provide explicit comparison of prior results without mixing inputs.

**Deliverables:** inference evidence table builder, human-readable Markdown/JSON export data, user methodology notes, gallery EX05–08/10 integration.

**Acceptance:** snapshot and group direction trace to every displayed inference; test that p=.051 does not produce “no effect” and p=.001 does not produce “caused”; undefined intervals cannot render as zero; p formatting never renders tiny positive values as exact 0; family adjustment and unadjusted p clearly distinct. Golden semantic report checks and cross-method invalid inputs all pass.

### Campaign D — Regression, conjugate Bayes and resampling

#### D1 — Linear design matrix and OLS
**Dependencies:** A3, A4, C1.

**Requirements:** Numeric predictors, categorical treatment coding with explicit reference, optional structured interactions, intercept control, rank and condition diagnostics. Fit statsmodels OLS, retain design metadata and coefficient covariance, residual df, SSE, R², coefficient intervals, fitted values and residuals. Respect complete-case policy across response and all predictors; no silent automatic dummy dropping. No arbitrary formulas.

**Deliverables:** `methods/regression.py`, design builder, OLS descriptors, EX09, independent least-squares fixtures.

**Acceptance:** R11 coefficients [1.3,.8], SSE 1.8, df=2; independent rational normal-equation solution for small full-rank fixture; row permutation invariant within tolerance; prediction column order stable; duplicated predictor and dummy trap reject; n≤p rejected; high condition warning and constant-response state visible. Validate full result schema and no NaN JSON.

#### D2 — Regression diagnostics and predictions
**Dependencies:** D1.

**Requirements:** Residual-vs-fit, Q–Q, leverage, Cook distance, coefficient table, prediction grid and mean/new-observation intervals. Use influence provider with explicit definitions, preserve row IDs and predictor coding. Extrapolation warning and unseen category rejection. Do not drop high-leverage points automatically. Prediction interval assumptions and scale visible.

**Deliverables:** prediction and diagnostics SDK, result/plot schemas, EX09 extensions, leverage and interval oracle fixtures.

**Acceptance:** leverage sums to rank p and lies [0,1] within tolerance; R11 prediction at x=1.5 equals 2.5 and new-observation interval wider than mean CI for positive residual variance; residuals orthogonal to design within norm-scaled tolerance; unknown categories rejected; outside range flagged. Perfect fit interval policy tested. Influence maps to stable row IDs even after sort.

#### D3 — Conjugate Bayesian inference
**Dependencies:** B1, B2, A4.

**Requirements:** Beta–Binomial, Gamma–Poisson with exposures, Normal-known-variance conjugate models; prior/posterior/predictive moments and equal-tail credible intervals, explicit n=0 prior case, likelihood display and prior sensitivity. Compute in stable log or precision form, validate sufficient statistics and exposure. Keep posterior parameters distinct from generic distribution labels; no MCMC or Bayes-factor promise.

**Deliverables:** `methods/conjugate.py`, schemas, EX11/EX12, independent conjugacy fixtures.

**Acceptance:** R13–15 analytic parameters and predictive means; posterior update sequential versus aggregated sufficient statistics equal within tolerance; predictive discrete probabilities sum with omitted tail accounted; invalid prior, count, exposure and variance rejected; prior-only exact match; credible and confidence interval labels never interchangeable in report.

#### D4 — Bootstrap and permutation experiments
**Dependencies:** A5, C2, B4.

**Requirements:** Seeded percentile/basic bootstrap for mean, mean difference and Pearson where estimable; resample independent units or paired jointly. Exact enumeration or random independent-label permutations with explicit design and statistic. Guard combination counts and memory, ties and nonfinite statistics; report invalid replicate count and reject inference if any invalid replicate under default strict policy. User cannot silently drop problematic resamples.

**Deliverables:** `methods/resampling.py`, EX14, exact enumeration tests and batch parity harness.

**Acceptance:** R16 four-element exact p=1/3, all six assignments counted; random permutation p≥1/(B+1), ties counted; constant bootstrap mean interval degenerate with clear warning, Pearson constant draws trigger invalid policy; paired resampling retains pair indices; seed replay and chunk parity tested. Nonexchangeable declared designs rejected for label permutation.

#### D5 — Experiment orchestration and comparison notebook
**Dependencies:** D2, D3, D4, B5, C5.

**Requirements:** Unified run records and comparison view data for classical/Bayesian/Monte Carlo workflows, bounded parameter sweep with explicit grid, deterministic per-cell stream policy, immutable input references and result revisions. Provide cancellation and fixed-plan checkpoints; no adaptive optional stopping in A–F. Export machine-readable summaries for every completed result. Enforce caps on Cartesian grid size before generation.

**Deliverables:** experiment runner and result comparison schemas, example gallery EX04–16, test of complete numerical workflow without UI.

**Acceptance:** one project executes import→profile→Welch→OLS→conjugate→bootstrap→export through same SDK; rerun matches semantic results under locked environment; two cells differ only by selected parameter; cancellation leaves last completed result intact and incomplete job not mislabeled successful; grid oversize rejection. Comparison labels interval type and model assumptions correctly.

### Campaign E — Graphical workstation and publishing

#### E1 — Local service, job lifecycle and workspace safety
**Dependencies:** A2, A5, D5.

**Requirements:** FastAPI loopback routes, typed request/response, process-based jobs with spawn, monotonic progress and parent-serialized publication, bounded queue, cancellation and restart recovery. Restrict workspace, host/origin/session token and upload limits; return stable errors, no raw tracebacks. Serve static local assets, no CDN. Distinguish readiness from liveness and optional backend status.

**Deliverables:** `api/` modules, actual OpenAPI schema export, API contract tests, process cancellation/race fixtures.

**Acceptance:** real HTTP run equals SDK semantic result; invalid origin/host/token rejected, traversal and oversized upload fail; worker exception terminal failed, no result published; cancel before publication yields cancelled, after publication yields conflict; restart detects interrupted job; Windows spawn tests, occupied-port error and loopback bind confirmed. No external network required.

#### E2 — Data and analysis workspace interaction
**Dependencies:** E1, C5, D2.

**Requirements:** Build offline accessible UI with real project navigation, import/preview, data table, schema editor, profile, method selector, dynamic validated input forms, run/cancel, result and diagnostics drawers. Expose group ordering, missing policy and model assumptions. Preserve unsaved edits and stale-result indication; browser reload reads saved state. Display counts and row selection without automatically filtering analysis.

**Deliverables:** web index/styles/modules, UI guide, automated Playwright flows and screenshots from actual application.

**Acceptance:** user can import fixture, edit schema, run Welch and OLS, inspect included counts and export via real browser; invalid parameters show field errors, no stale result marked current; keyboard navigation reaches all primary controls; 1366×768 and 1024×768 no clipped essential controls; no console errors or external requests. Screenshots are actual workbench, not illustrations.

#### E3 — Scientific figures and static export
**Dependencies:** E1, B5, C5, D5.

**Requirements:** Implement initial chart families from section 6 with typed PlotSpec, local interactivity and Matplotlib SVG/PNG. Link brushing to row IDs; display decimation count and exact source result. Use deterministic palette and explicit axes/units/interval semantics, legends and annotation. Export data CSV/JSON alongside chart and manifest with result hash; no chart-generated inference.

**Deliverables:** `render/spec.py`, `render/static.py`, charts module, visual gallery, export tests and semantic plot snapshots.

**Acceptance:** EX01–16 render applicable charts headlessly; SVG parses and contains labels, PNG dimensions match requested size; histogram density and discrete stick semantics checked numerically; interval type and omitted points visible; export data reproduces plot series; grayscale and dark theme reviewed, no NaN geometry. Compare semantic geometry rather than brittle cross-platform pixel hash.

#### E4 — Experiment timeline and scientific animation
**Dependencies:** E2, E3, D5.

**Requirements:** Implement editable timeline for probability parameter sweep, convergence, posterior updates, permutation reveal and regression synthetic experiment. Timeline seeks stored checkpoints or recomputes deterministic scheduled frames. Fixed time/fps contract, discrete step controls, annotations and progress. CPU PNG sequence and optional FFmpeg MP4, with cancellation and clean temporary directories.

**Deliverables:** `render/frames.py`, `render/video.py`, timeline UI, five or more editable animation examples, encoding manifest.

**Acceptance:** 2 s × 24 fps yields 48 numbered frames and matching manifest; frame 0/final scheduled state match core computation; seeking same time twice identical numerical plot spec; ffprobe verifies 1080p or requested even dimensions and duration tolerance on available encoder; absent FFmpeg returns capability error and PNG fallback. No fake motion interpolating p-values. No orphan subprocess after cancellation test.

#### E5 — Project portability, accessible UX and scientific reports
**Dependencies:** E2, E3, E4, A2.

**Requirements:** UI save/open/pack/unpack and report export with method references, assumptions, counts, effect/intervals, diagnostics and data provenance. Include light/dark theme, keyboard and reduced motion, meaningful loading/empty/error states, local fonts and accessible tables. Implement neutral table/result exchange envelope validation as standalone fixture-based feature; native sibling adapters deferred to L.

**Deliverables:** project/figure UI, report exporter, exchange envelope schema, UX checklist, EX16 replay demonstration.

**Acceptance:** open exported bundle in clean workspace and regenerate figures from saved results; corrupted bundle rejected; report retains warnings and snapshot hashes; screen-reader labels and keyboard smoke for primary paths, contrast ≥4.5:1 for normal text; neutral exchange round-trip with units, row IDs and missing mask. Absence of Grid/Scholar/MathStudio does not prevent launch.

### Campaign F — Distribution, verification and initial release gate

#### F1 — Analytic fixtures and independent reference suite
**Dependencies:** A4, B3, B4, C5, D5.

**Requirements:** Transcribe section 10 fixtures into executable production-facing tests with independent formulas and exact arithmetic where possible; use external R/NIST frozen references only with source version, license and data hash. Separate exact results, deterministic tolerance comparisons and stochastic calibration. Avoid same-provider circular validation; verify adapter parameterization independently.

**Deliverables:** reference suite, provenance index, optional R oracle script and frozen reference files, property-based tests for distribution, inference, regression and RNG.

**Acceptance:** all applicable R01–R16 fixtures pass via actual registry, independent oracle coverage documented for each initial method family; mutation tests change rate/scale, df, group sign, ddof and paired alignment and each mutant is killed; stochastic thresholds and seeds fixed before run. If optional R unavailable, label cross-tool verification unexecuted, not pass.

#### F2 — Adversarial, reliability and UI verification
**Dependencies:** E1, E5, F1.

**Requirements:** Falsify scientific and operational claims using section 11 matrix, malformed project, type confusion, numerical boundaries, resource exhaustion, cancellation race, external request attempt, CSV injection, stale cache and migration failure. Separate test generation from production code. Add browser e2e covering real import to export and replay. Capture minimal counterexamples for defects and rerun affected gates.

**Deliverables:** adversarial/property/e2e suites, failure ledger, mutation subset, UI evidence images.

**Acceptance:** no uncaught exception for validated malformed fixture corpus; no successful export of corrupt/incomplete run; all high-severity failures fixed or release blocked; exact CI fixture path uses real backend; no skipped hard gate; 20+ deterministic boundary cases plus generated properties with reproducible seeds and shrinking. Test scientific assertions independently from visual snapshots.

#### F3 — Installers, packaging and offline operation
**Dependencies:** E5, A1.

**Requirements:** Windows `install.ps1` and Ubuntu `install.sh`, wrapper commands, environment detection, pinned locks, wheelhouse instructions, idempotent install, optional FFmpeg capability detection. Build wheel/sdist with included schemas/assets/examples, no hidden runtime download. Provide uninstall instructions limited to local environment, never remove user data. Test install from wheel outside source tree and path with spaces.

**Deliverables:** scripts, lock files by OS/Python as needed, wheel/sdist, install/readme, offline smoke scripts, licensing inventory draft.

**Acceptance:** clean Windows and Ubuntu runners install and launch actual wheel; no network during offline smoke with prebuilt wheelhouse; rerunning installer preserves projects and does not reinstall unnecessarily; `doctor` accurately reports missing FFmpeg; CLI examples work under documented wrappers; package contents include all required assets. Installation failure returns nonzero and actionable message.

#### F4 — Benchmarks, provenance and release documentation
**Dependencies:** F1, F3, E3.

**Requirements:** Implement workload harness per section 12; compare direct SciPy/statsmodels on identical eligible inputs and parameters, measure overhead separately, no speedup claim without observed data. Record CPU, memory, OS, Python, BLAS, threads, versions, seeds, dataset sizes, warm/cold timing, repetitions and peak RSS. Produce dependency SBOM, notices, actual license texts and source provenance. README includes real screenshot and accurate features, limits and commands.

**Deliverables:** benchmark runner/report, lock/SBOM/notices, methods docs, README images and reproducibility instructions.

**Acceptance:** repeatable benchmark command generates machine-readable raw samples and summaries; accuracy gate checked before timing; target misses disclosed, not trimmed; optional dependencies tracked separately; no unknown or unapproved redistributed license; README claims map to evidence and screenshots actual app. No benchmark fabricated from target values.

#### F5 — Consolidated A–F release and evidence closure
**Dependencies:** F2, F3, F4.

**Requirements:** Consolidate only validated work, run final Windows/Ubuntu × Python 3.11/3.12 full matrix with numerical, packaging, offline, API and browser checks, FFmpeg lane and optional-dependency absence lane. Record exact head revision and gate evidence. Verify every A–F requirement maps to code/test/result, audit no advanced method advertised as available. Produce release candidate artifacts and expansion readiness notes, not an unauthorized merge or tag.

**Deliverables:** CI matrix, release candidate, evidence ledger, checksums, gallery exports, independent audit and continuation prompt.

**Acceptance:** 30/30 initial subcampaigns have observed acceptance evidence; all required CI jobs successful for exact consolidated SHA, no cancelled/skipped required lanes; clean-install end-to-end demo and replay on both OS; no hard requirement UNVERIFIED/FAILED. Soft benchmark targets may miss only with explicit disclosure. If evidence inaccessible, report partial and exact next action, never claim release verified.

## 9. Implementation campaigns — G–L advanced expansion

Advanced campaigns begin only from a reconciled A–F baseline. They are not mandatory runtime dependencies of v1.0; an advanced release cannot advertise a campaign until all its acceptance gates pass. Each campaign adds method contracts, SDK/CLI/UI, documentation, examples and reference tests together. Prefer feature flags based on actual capability availability, never on promised functionality.

### Campaign G — Generalized, robust and predictive regression

#### G-a — Performance refinement of the A–F baseline (supplemental)

**Status:** Planned; owner deferred soft-target optimization to the G expansion on 2026-12-05. This is a supplemental work package, not a renumbering of G1–G5 or a change to the original 60-subcampaign structure. Run early in G, without changing the existing hard F5 acceptance gate or treating performance misses as a reason to interrupt the initial integration sprint.

**Dependencies:** Qualified A–F baseline and preserved benchmark artifacts; respect existing F5 dependencies for advanced scientific methods.

**Requirements:** Profile the actual end-to-end import/profile, descriptive analysis with chart arrays, and Monte Carlo workloads before optimizing. Prioritize avoidable allocations, repeated parsing/scans, vectorized reductions and bounded batching. Preserve exact row identities, missingness, immutable snapshot semantics, full eligible-data statistical computation, declared tolerances, RNG stream/replicate identity and deterministic replay. Chart decimation may affect presentation only. Do not trade scientific integrity, offline CPU operation or Windows/Ubuntu compatibility for speed.

**Baseline:** Historical hosted run [47474811732](https://github.com/SaridakisStamatisChristos/AetherStatistics/actions/runs/47474811732), Windows Python 3.12: import/profile 100k × 10 = 5.4861 s (soft target 5 s); descriptive 100k × 10 including chart arrays = 6.2480 s (2 s); Monte Carlo 100k = 4.5528 s (2 s). OLS 50k × 10 = 0.1320 s (3 s); 48-frame 1080p animation = 10.7042 s (90 s). These are historical observations, not the current branch's measured performance or a controlled reference-host result. See the [reconciliation](../evidence/release-reconciliation-2026-12-05.md) for all four lanes. Remeasure exact pre/post revisions on the same host and pinned environment before claiming improvements.

**Deliverables:** Profiling evidence, narrowly scoped optimization patches where justified, numerical and replay regression tests, raw benchmark samples, per-workload memory telemetry and a before/after report.

**Acceptance:** Accuracy gates pass before timings; preserve numerical and provenance semantics and existing mutation/reference tests. Compare repeated samples under identical workloads, disclose median and variability, memory and any remaining soft-target misses. Aim for the existing soft targets without making them hard release gates or claiming unsupported speedups. No new dependency or mandatory accelerator without separate justification. Use scoped tests during development; full Windows/Ubuntu matrix at the next release boundary.

#### G1 — Design specification and robust linear inference
**Dependencies:** F5.

**Requirements:** Extend the immutable design contract to support polynomial terms with bounded degree, centered/scaled transformations with stored parameters, HC3 covariance and explicit weighted least squares with positive precision weights. Separate frequency weights from inverse-variance weights; only precision weighting supported here. Validate rank after transformation and record covariance estimator, degrees-of-freedom convention and transformed prediction mapping. HC3 must not imply protection against dependence.

**Deliverables:** extended design schema, robust/WLS adapters, diagnostic panels, independent hat-matrix and WLS fixtures.

**Acceptance:** WLS with all weights one equals OLS; scaling all precision weights by a positive constant leaves coefficients unchanged; HC3 covariance agrees with independent sandwich formula on well-conditioned fixture; zero/negative/nonfinite weights rejected; near-unit leverage triggers diagnostic, not silently clipped standard errors. Legacy OLS projects remain semantically unchanged.

#### G2 — Logistic and binomial generalized linear models
**Dependencies:** G1.

**Requirements:** Bernoulli logit and grouped binomial via explicit successes/trials with named likelihood representation, intercept and structured design. Use statsmodels GLM; return coefficients, odds ratios, link-scale covariance, response probabilities and deviance. Validate convergence and separation, distinguish probability from odds, reject invalid counts and unsupported overdispersion claims. No arbitrary formula execution or hidden regularization.

**Deliverables:** GLM method descriptors, diagnostic adapter, probability/odds plots and editable logistic dose-response example EX17.

**Acceptance:** intercept-only fixture 3 successes/4 trials yields logit log(3), predicted .75 and appropriate likelihood convention; coefficients independent of row order within tolerance; response probabilities stay within [0,1]; complete separation example does not produce qualified finite Wald inference; convergence failure visible. Compare nonseparated fit against independent score residual and frozen external reference.

#### G3 — Count regression and exposure offsets
**Dependencies:** G2.

**Requirements:** Poisson log-link regression for nonnegative integer counts and positive exposure, offset log(exposure) fixed coefficient 1. Return rate and expected count distinctly, deviance, Pearson residuals, dispersion diagnostic and inferential covariance under model assumptions. Detect nonconvergence, overflow and zero-event intercept boundary. Negative binomial optional only in separate documented method if validated; not required for this gate.

**Deliverables:** Poisson GLM adapter, count/exposure schema, EX18, residual and response plots.

**Acceptance:** intercept-only counts [2,4] with exposures [1,2] yield rate 2 and expected counts [2,4]; multiplying exposure by c shifts intercept by −log(c) for same observed counts; predicted count and rate units distinct; negative/noninteger counts and exposure≤0 reject; all-zero counts not falsely finite inferential fit. Score residual checked independently.

#### G4 — Quantile and robust regression
**Dependencies:** G1.

**Requirements:** Add quantile regression for specified interior q and Huber M-estimation using statsmodels supported methods. State objective, solver, convergence status, loss/scale convention and covariance limitations. Quantile regression describes conditional quantile rather than mean; robust fit does not prove points are erroneous. Show fit sensitivity alongside OLS and do not silently exclude observations. Use explicit iteration/tolerance budgets.

**Deliverables:** robust/quantile registry entries, model comparison panels, EX19 outlier experiment, objective oracle fixtures.

**Acceptance:** intercept-only median regression on odd sample [1,2,3,4,100] gives 3 within solver tolerance; Huber fit exhibits lower outlier influence than OLS on prespecified synthetic fixture and reports scale; independently evaluate check-loss objective against nearby feasible candidates; nonunique quantile solution labeled if diagnosed; failed convergence cannot be marked qualified. All data retained.

#### G5 — Predictive validation and model comparison
**Dependencies:** G2, G3, G4.

**Requirements:** Reproducible holdout and k-fold splits with stable row IDs and optional grouped splits; preprocessing inside folds, target never used for leakage-prone transformations. Metrics RMSE/MAE for regression, log loss/Brier for binary, mean Poisson deviance for count where supported. Compare AIC/BIC only on compatible likelihood/data conventions and same response; predictive scores on identical folds. Explicitly separate exploratory model selection from confirmatory inference.

**Deliverables:** validation module, split manifests, comparison UI, train/test examples and leakage sentinel tests.

**Acceptance:** no row or group crosses a fold boundary; shuffled execution schedule yields identical split identities; constant baseline metric hand-calculated; an engineered leakage feature is blocked by role validation or documented as user-supplied risk, and test confirms held-out data never fits preprocessing; incompatible likelihood comparisons rejected. All scores, failures and fold sizes exported.

### Campaign H — Experimental design, power and resampling depth

#### H1 — Analytic power and sample-size planning
**Dependencies:** F5, C2.

**Requirements:** One-sample and two-sample equal-variance t power with effect size, alpha, alternative, allocation ratio and sample count per arm explicitly defined. Use noncentral t or statsmodels power routines, cross-check with direct tail calculations; search integer sample size by bounded monotone bracket where assumptions hold. Label Welch/unequal variance as separate simulation planning, not same analytic formula. Display assumptions and conditionality, not guaranteed study outcome.

**Deliverables:** `methods/design.py`, power curves, EX20, integer search and analytic reference tests.

**Acceptance:** null effect gives nominal alpha within numerical tolerance; for fixed positive two-sided effect power approaches one as n increases in tested range; returned integer n meets target and previous feasible n does not; impossible budget returns explicit no solution; one-sided direction is signed, not absolute. Record per-arm versus total n and validate allocation rounding.

#### H2 — Factorial design and planned contrasts
**Dependencies:** G1, H1.

**Requirements:** Two-factor fixed-effects factorial designs with optional interaction, balanced and unbalanced data; explicit treatment/sum coding, estimable contrast matrices, Type II or III sums of squares with method/coding assumptions. Preserve design matrix, model hierarchy and row counts. Planned contrasts use covariance and stated multiplicity family; no automatic stepwise selection.

**Deliverables:** factorial schema, contrast adapter, interaction plots, synthetic balanced/unbalanced fixtures and contrast tests.

**Acceptance:** balanced 2×2 additive fixture recovers exact cell means and zero interaction contrast (with positive residual variance fixture for inference); hand-calculated contrast estimates and SE agree; missing cell causes explicit estimability failure for affected contrasts; contrast sign tied to levels; Type II/III labels never mixed. Factorial data can be exported for independent R comparison.

#### H3 — Nonparametric procedures and calibrated resampling
**Dependencies:** D4, H1.

**Requirements:** Mann–Whitney, Wilcoxon signed-rank, Kruskal–Wallis with explicit null and exact/asymptotic/tie policies; do not describe Mann–Whitney universally as median comparison. Add BCa bootstrap with jackknife acceleration for supported smooth estimators, stratified bootstrap for declared strata and simulation-based power. Handle ties, all-zero signed differences and degenerate jackknife explicitly. No unsupported resampling design.

**Deliverables:** nonparametric adapters, BCa and stratified methods, design metadata and exact small-sample oracle suite.

**Acceptance:** rank sums match exhaustive enumeration on distinct small samples; ties force documented method and warning; signed-rank all-zero returns explicit unavailable state; BCa agrees with independent reference on prespecified nondegenerate mean fixture; strata sizes preserved; simulation power reports binomial MC uncertainty and actual repetitions. Degenerate acceleration does not silently switch method.

#### H4 — Goodness-of-fit and distribution fitting qualification
**Dependencies:** B3, H3.

**Requirements:** Known-parameter KS for continuous distributions and fitted-family parametric bootstrap GOF with refit per replicate, bounded optimizer and family restrictions. Implement Normal and Exponential initial fit comparison plus Gamma/Beta only under verified support and fitting constraints; explicitly fix location where appropriate. Return fit status, statistic, replicate resolution and uncertainty. Never apply known-parameter KS critical values to estimated parameters without calibration.

**Deliverables:** fitting qualification adapters, GOF result contracts, Q–Q/P–P and empirical-vs-fit plots, simulation fixtures.

**Acceptance:** KS statistic matches direct ordered CDF formula; known-parameter and fitted-family methods have different IDs and report labels; instrumented test confirms refit in every simulated replicate; malformed support and failed fits abort qualification; p never zero under plus-one MC rule. Null calibration study uses fixed seed plan and reports binomial intervals rather than universal guarantees.

#### H5 — Predeclared design and sequential experiment discipline
**Dependencies:** H1, H2, H3, H4.

**Requirements:** Persist experiment plans with hypotheses, analysis population, sample size, primary outcome, multiplicity family and planned stopping. Support fixed-sample and simple Bonferroni alpha-spending across predeclared looks (sum alpha_i≤alpha) using valid per-look tests; no claim of optimal group sequential design. Freeze plan revision before first run and flag deviations. Provide synthetic repeated-look demonstration comparing naive and corrected procedures.

**Deliverables:** plan schema, immutable plan history, sequential simulator and report UI.

**Acceptance:** spending total validated exactly within declared tolerance; additional unplanned looks cannot receive confirmatory label; fixed-seed null simulation reports observed false-positive rates and uncertainty for both policies; union-bound contract documented independently; interim data not treated as fresh independent replicate. Export includes planned versus actual analysis trail.

### Campaign I — Bayesian computational laboratory

#### I1 — Optional Bayesian backend and bounded model templates
**Dependencies:** F5, D3.

**Requirements:** Optional PyMC/ArviZ CPU backend isolated from core imports; model templates for normal mean/scale, Bernoulli/logistic, Poisson and hierarchical normal with proper explicitly parameterized priors. Build only structured allowed model components, no arbitrary code. Record backend/versions, transformed parameter names, chain seeds, warmup/draws and sampling settings. Missing dependency returns capability error rather than approximate posterior substitute.

**Deliverables:** `methods/bayes.py`, optional dependency lock, model schema, capability checks and small prior predictive fixtures.

**Acceptance:** core launches without PyMC/ArviZ; backend availability accurately detected on Windows/Ubuntu; prior predictive moments match analytic conjugate cases within predeclared simulation uncertainty; invalid/improper prior and unsupported expression reject; backend model names and units survive export. No MCMC convergence claim in this subcampaign alone.

#### I2 — Posterior sampling and diagnostic qualification
**Dependencies:** I1.

**Requirements:** CPU NUTS for supported continuous latent templates, independent chain seeds, four chains by default, configurable warmup/draws and explicit cancellation. Preserve chain/draw dimensions. Compute rank-normalized split R-hat, bulk/tail ESS, MCSE, divergences and BFMI where applicable via ArviZ; trace, rank and autocorrelation plots. Default diagnostic triage R-hat≤1.01, ESS≥400 aggregate for monitored parameters, zero divergences, BFMI≥0.3 where applicable; not universal proof. Insufficient draws or unavailable diagnostics cannot be qualified.

**Deliverables:** sampler jobs, inference-data adapter, diagnostics schema, EX21, normal and deliberately difficult posterior fixtures.

**Acceptance:** conjugate posterior mean agrees within 5 MCSE or declared small numeric floor; diagnostics computed on separate chains, not flattened; constant/duplicated synthetic chains do not pass merely because R-hat undefined; divergent or deliberately stuck run flagged and not qualified; backend failures preserve partial journal only. CPU baseline tested on both OS; report actual diagnostics, not expected values.

#### I3 — Prior and posterior predictive checking
**Dependencies:** I2.

**Requirements:** Generate predictive draws conditioned on observed design or explicit new design, separate prior and posterior predictive streams, compare observed summaries to predictive distributions with labels. Support predictive mean, interval, replicated residual and tail discrepancy summaries; posterior predictive p-values not treated as classical uniformly distributed p-values. Preserve data scale and exposure offsets. Explicitly distinguish conditional individual predictions and population/group predictions.

**Deliverables:** predictive adapters, overlay and interval plots, model-checking examples and analytic predictive fixtures.

**Acceptance:** Beta–Binomial or Normal predictive analytic moments matched within MC error; data reuse and predictive conditioning clearly documented; unknown group policy explicit (reject unless new-group template implemented); seed replay within pinned backend constraints; mismatched observed/predictive dimensions rejected. A synthetic misspecified model shows diagnostic discrepancy without automatic model truth claim.

#### I4 — Hierarchical models and sensitivity
**Dependencies:** I2, I3.

**Requirements:** Normal varying-intercept hierarchy with bounded group counts, centered/noncentered parameterizations selectable, proper hyperpriors, group-level estimates, population estimate and predictive uncertainty. Compare prior sensitivity across immutable specifications, diagnostics for each run and explicit pooling interpretation. No general causal or random-effects GLMM promise. Support new group only with explicit population predictive method.

**Deliverables:** hierarchical templates, shrinkage plot, sensitivity comparison and synthetic group experiment.

**Acceptance:** with known hyperparameters, independently compute conditional normal group posterior means/variances and compare analytic template subcase; sparse group estimates shrink toward specified population mean in that analytic case; centered/noncentered estimates agree within combined MCSE only when both qualify; deliberately weak-identification fixture warns rather than claims convergence; group labels and counts preserved.

#### I5 — Simulation-based calibration and Bayesian publication gate
**Dependencies:** I2, I3, I4.

**Requirements:** Implement bounded SBC runner drawing parameters from proper prior, data from model and posterior samples via independent seed streams; rank histograms with tie handling and uncertainty, calibration diagnostics and resource limits. Small CI smoke separate from larger offline study, no claim of uniformity from tiny run. Export chain data in documented safe arrays/NetCDF only when backend supports it and reviewed dependencies present; portable summaries always available.

**Deliverables:** SBC experiment, exact conjugate control, Bayesian report and replay manifests, optional backend CI lane.

**Acceptance:** exact conjugate control produces valid ranks in [0,S], every replicate accounted; injected biased posterior produces detectable shift in predeclared larger synthetic test or report failure; failed chains included in failure counts, never filtered silently; prior/data/posterior streams independent by declared construction. Optional install passes, core absent-backend matrix remains green, no unsupported convergence claim.

### Campaign J — Multivariate, time-dependent and survival methods

#### J1 — Covariance, PCA and multivariate diagnostics
**Dependencies:** F5, A4.

**Requirements:** Complete-case covariance and correlation PCA with explicit centering/scaling, SVD, component scores/loadings, explained variance, reconstruction residual and rank. Optional pairwise covariance labeled potentially non-PSD and prohibited as default PCA input. Handle constant features and sign/degenerate subspace ambiguity. Use NumPy/SciPy or scikit-learn validated adapter rather than custom eigensolver.

**Deliverables:** `methods/multivariate.py`, scree/biplot/loading views, EX22, analytic diagonal covariance and repeated-eigenvalue fixtures.

**Acceptance:** scores centered, orthonormal loadings, explained variance sums to total sample variance; full-rank reconstruction matches centered input within norm tolerance; permutation and sign changes compared through subspaces; constant scaled feature rejected or explicitly excluded by user; repeated eigenvalues do not demand arbitrary identical eigenvectors. Report complete-case counts.

#### J2 — Dependence-aware time series and autocorrelation
**Dependencies:** J1.

**Requirements:** Ordered equally spaced series with timestamp validation, missing-gap policy (initial reject for ACF/AR), ACF/PACF conventions and lag limits, descriptive rolling summaries and lag scatter. Distinguish observation index from physical time, never silently reorder ambiguous timestamps or fill gaps. Provide white-noise and AR(1) synthetic generator with stationary initial state when requested.

**Deliverables:** `methods/timeseries.py`, ACF/PACF charts, EX23, time index validator and hand-calculated ACF fixtures.

**Acceptance:** ACF lag0=1 for nonconstant input, direct lag-product formula agrees at all tested lags; duplicate timestamps, irregular interval and constant series handled explicitly; AR(1) stationary reference variance sigma²/(1−phi²) and theoretical ACF phi^k labeled as population targets; no iid SE inferred from autocorrelated rows. Units and time ordering retained.

#### J3 — Time-series regression and forecasting
**Dependencies:** J2, G1, G5.

**Requirements:** AR(p) or ARIMA bounded orders via statsmodels, chronological holdout and rolling-origin validation, forecast horizon and interval conditional on fit, stationarity/invertibility settings and convergence diagnostics. Support moving block bootstrap for mean with explicit block length and circular/noncircular convention. Avoid random row split and lookahead preprocessing. No automatic search over arbitrary orders by default.

**Deliverables:** forecast and block-bootstrap adapters, timeline forecast UI, synthetic and frozen references.

**Acceptance:** AR(1) known-parameter forecast mean and variance match analytic recursion; actual fitted model compared with frozen reference within tolerance; future observations never fit earlier fold; block samples preserve consecutive order within blocks and exact requested length; unavailable forecast interval labeled. Nonstationary/failed optimization flagged, no silent fallback to naive forecast.

#### J4 — Survival analysis
**Dependencies:** J1, G1.

**Requirements:** Right-censored independent units with time origin, duration>0 and event indicator; Kaplan–Meier with ties (events before censor removals at same time), risk counts, Greenwood uncertainty and explicit interval transformation; median survival only if curve crosses .5. Cox proportional hazards via reviewed lifelines/statsmodels adapter with tie convention, convergence and PH diagnostic. No competing risk or left truncation claim unless separately validated.

**Deliverables:** survival schema, `methods/survival.py`, EX24, risk table, survival and hazard-ratio plots.

**Acceptance:** durations [1,2,3], events [1,0,1] yield S(1)=2/3, S(2)=2/3, S(3)=0; all censored gives survival 1 and median unavailable; tied event/censor risk count exact; curves monotone, bounds valid; zero duration or invalid event rejected; Cox separation/nonconvergence not qualified. Hazard ratio not reported as probability difference.

#### J5 — Dependent-data experiment and multivariate integration gate
**Dependencies:** J1, J2, J3, J4.

**Requirements:** Unified explicit observation structure including independent units, group IDs and temporal coordinates. Reject methods requiring iid when declared structure conflicts unless user explicitly changes study design with recorded rationale; never silently coerce to iid. Add linked plots and exports for PCA, temporal forecasts and survival, compare synthetic experiments with known data-generating process. Add external result interoperability for temporal arrays.

**Deliverables:** dependence metadata validator, multivariate gallery and report templates, method-compatibility matrix.

**Acceptance:** a declared time series cannot accidentally run iid permutation or bootstrap through default UI; changing only visual order leaves analysis unchanged; all J examples compute/render/export and reopen on CPU; cross-method data unit/row identities preserved; property tests on shapes, censoring and missing policies. Native advanced CI gate includes optional survival dependency absence.

### Campaign K — Evidence synthesis, causal assumptions and scientific reporting

#### K1 — Effect-size interchange and fixed-effect synthesis
**Dependencies:** F5, C2, E5.

**Requirements:** Define study effect rows with immutable study/outcome/group identity, estimate, positive SE or variance, effect scale (raw mean difference, log odds ratio, log risk ratio), study design, dependence metadata and source/extraction reference. Fixed-effect inverse-variance estimator and normal interval on declared common scale; transform to ratio scale only for presentation. Reject duplicate/dependent estimates unless explicit compatible modeling method added. No automatic continuity correction of zero counts.

**Deliverables:** `methods/meta.py`, evidence exchange schema, forest plot, EX25 and exact weighted-mean fixture.

**Acceptance:** effects [1,2] with variances [1,4] give pooled 1.2 and variance .8; reversed effect direction changes sign consistently; log-ratio interval exponentiates endpoints; incompatible outcomes/scales and duplicates rejected; study-level weights sum to one after normalization. Source reference retained, not treated as verified source content.

#### K2 — Random-effects synthesis and sensitivity
**Dependencies:** K1.

**Requirements:** DerSimonian–Laird tau² method explicitly labeled, Q, I² with undefined states and heterogeneity interpretation, random-effects weights, conventional interval and optional Hartung–Knapp only if independently qualified. Leave-one-out and prespecified subgroup summaries. Distinguish mean-effect interval from prediction interval; omit prediction interval until validated formula and study-count limitations implemented. No blanket interpretation of low I² as no heterogeneity.

**Deliverables:** random-effects adapters, heterogeneity and leave-one-out panels, exact fixtures and independent reference checks.

**Acceptance:** identical effects produce Q=0,tau²=0 and documented I² convention; k<2 returns no heterogeneity estimate; nonnegative tau² and weights; independent hand formula agrees on heterogeneous small fixture; leave-one-out maps exact omitted study IDs; sensitivity results do not replace primary model silently. No pooling of dependent studies as independent.

#### K3 — Bias diagnostics and evidence reporting
**Dependencies:** K2, G1.

**Requirements:** Funnel plot on appropriate effect/SE scale, small-study asymmetry regression only for declared comparable independent studies and at least 10 by default, warning that asymmetry is not proof of publication bias. Include risk-of-bias labels as user-supplied metadata, not computed truth. Preserve selection criteria and sensitivity choices; report unavailable diagnostics rather than synthetic correction. Optional scholar bridge uses neutral envelopes pending L native validation.

**Deliverables:** funnel and bias-report tools, evidence synthesis notebook and adversarial study fixture.

**Acceptance:** fewer than threshold studies does not emit qualified asymmetry test; exact source IDs and excluded reasons in report; heterogeneous synthetic effects illustrate asymmetry with no claim of proven bias; unknown risk-of-bias remains unknown, not low risk. Duplicate study identity and incompatible effect metrics tested.

#### K4 — Causal identification and sensitivity templates
**Dependencies:** G2, G5, H5.

**Requirements:** Restricted user-declared DAG metadata with acyclicity and named treatment/outcome/covariates, no arbitrary automatic graph discovery; implement randomized difference in means and observational regression adjustment / inverse-probability weighting for binary treatment under declared exchangeability, consistency, positivity and correct-model assumptions. Report overlap, weight extremes/effective size and balance; no automatic causal label absent explicit assumptions. Weight truncation only explicit sensitivity variant, changes estimand/interpretation where relevant.

**Deliverables:** `methods/causal.py`, identification declaration, overlap/balance plots, EX26 synthetic confounding experiment.

**Acceptance:** independent exact weighted mean fixture; randomized synthetic data with known effect evaluated using predeclared MC uncertainty, confounded unadjusted association differs on prespecified design; propensity near zero/one triggers positivity failure/warning with bounded weights policy; cyclic graph rejected; adjustment including a declared post-treatment variable rejected by restricted template. Causal interpretation conditional, never proof from data alone.

#### K5 — Reproducible analysis dossier and review workflow
**Dependencies:** K3, K4, H5, I5, J5.

**Requirements:** Produce a local publication dossier with predeclared plan, immutable data and analysis IDs, effect tables, figures, diagnostics, model assumptions, limitations, sensitivity analyses and exact command to replay. Machine-readable result envelope and human Markdown/HTML with escaped data. Allow explicit redaction/export selection, preserving disclosure of omitted material; no automatic external sharing or AI-written claims. Support attached Scholar work IDs and evidence hashes without altering source.

**Deliverables:** dossier exporter, review checklist, gallery synthesis project, manifest validation and redaction policy.

**Acceptance:** one dossier regenerates all referenced figures from saved results; every numerical statement links to actual result ID/field; redacted export does not leak excluded raw rows or absolute paths; omitted evidence explicitly marked; tampered artifact hash rejected; report keeps warnings from nonqualified analyses and does not present them as verified inference. Optional Scholar absent path works.

### Campaign L — Scale, interoperability and long-term release

#### L1 — Columnar data, streaming summaries and resource control
**Dependencies:** F5, A4.

**Requirements:** Optional Arrow/Parquet import/export and DuckDB bounded local query adapter with allowlisted operations, no arbitrary SQL from project or network extensions. Streaming Welford/Chan summaries with deterministic merge order, exact counts, stable covariance where complete cases, approximate quantiles only with named algorithm/error contract if implemented. Preserve units, categories, validity and row order via explicit IDs; memory budget and spill directory under trusted workspace.

**Deliverables:** `scale/` modules, columnar exchange, EX27, memory and parity fixtures.

**Acceptance:** chunk sizes and merge orders tested against batch reference, with documented floating tolerance; 1 million row target dataset processes within configured budget or explicit resource error; Arrow round trip preserves nullable types and row IDs; missing optional backend cleanly reported; query cannot read arbitrary files or download extensions. Approximate statistic never labeled exact.

#### L2 — Parallel simulation, checkpoint and restart
**Dependencies:** L1, D5.

**Requirements:** Process pool for independent replicate tasks, stable numeric stream IDs, deterministic result assembly by replicate ID, bounded queue/backpressure, checkpoint manifest with input/spec/backend hash and completed ranges. Resume only on compatible environment and immutable input; no duplicate or skipped replicate. Parent controls atomic publication and cancellation. Avoid oversubscription by explicit BLAS thread policy.

**Deliverables:** parallel runner, restart schema, checkpoint/recovery commands, fault-injection fixtures and benchmark workloads.

**Acceptance:** workers 1/2/4 and batch changes yield identical RNG draws and numeric parity within contract; kill worker and resume gives same final counts and result as uninterrupted run; incompatible checkpoint refused; duplicated result ID detected; cancellation cleans workers, partial progress not final success. Record actual speed/memory, no assumed scaling.

#### L3 — Optional acceleration and numerical backend qualification
**Dependencies:** L2, G5.

**Requirements:** Profile CPU reference first; optional Numba or CuPy adapter only for bounded dense Monte Carlo reduction workloads where computation dominates transfer/setup. GPU uses pre-generated reference inputs for parity or explicitly distinct RNG policy with distributional qualification; no claim GPU and CPU random streams identical by default. Document dtype, hardware and driver, memory transfers and fallback. If no measurable benefit or hardware unavailable, deliver CPU optimization and an explicit acceleration capability assessment, not a fictional GPU backend.

**Deliverables:** backend decision ADR, CPU profiling, optional qualified adapter or documented N/A/deferred decision, reproducible benchmark and parity tests.

**Acceptance:** CPU path remains mandatory and complete; candidate acceleration must match numerical tolerances on identical inputs, include transfer/setup and show prespecified ≥1.5× median end-to-end speedup on at least one disclosed relevant large workload without accuracy regression; otherwise do not enable as default or claim benefit. Missing hardware marked unverified, not fabricated. CPU-only build passes all functionality.

#### L4 — Native ecosystem adapters and reusable service contracts
**Dependencies:** L1, K5, E5.

**Requirements:** Inspect actual pinned sibling revisions of AetherGrid, AetherMathStudio and AetherScholar; map neutral table/result envelopes to actual supported APIs/files only where documented and authorized. Implement adapter conformance tests with versioned real exported fixtures; no sibling modifications. Provide reusable SDK statistical service for AetherLife, Bio, Economics and simulations, with units, dependence and run identity. Optional Optimization/Numerics adapters only after their actual interfaces verified; SciPy default remains.

**Deliverables:** `exchange/grid.py`, `mathstudio.py`, `scholar.py` where supported, adapter compatibility matrix, EX28, pinned source references and fixture licenses.

**Acceptance:** verified round trip for each accessible sibling preserves declared semantics and identities; unsupported version or inaccessible repository explicitly BLOCKED for that native adapter, neutral export remains verified separately; no guessed interface promoted to compatibility; standalone tests run with siblings absent. No sibling repository writes, no remote network required for installed adapters using local files.

#### L5 — Advanced release, independent assurance and long-term maintenance
**Dependencies:** G5, H5, I5, J5, K5, L2, L3, L4.

**Requirements:** Reconcile all 60 subcampaigns and baseline compatibility; run advanced Windows/Ubuntu matrix with optional backends on/off, scientific reference and calibration suites, browser and packaging, offline smoke and benchmark evidence. Independently challenge major claims, verify actual branch/head and CI artifacts, create migration notes, security/license inventory, maintainers' guide and release dossier. Do not waive blocked native integration or unverified promised backend; optional acceleration can be N/A only with documented rationale as above.

**Deliverables:** consolidated advanced release candidate, versioned docs, evidence and requirement ledger, checksums, artifacts and future roadmap distinguished from completed features.

**Acceptance:** 60/60 subcampaigns structurally accounted and required acceptance evidence observed or clearly blocked (blocked means no full qualification); all hard gates pass for claimed scope at exact consolidated SHA; baseline projects replay or migrate without data loss; optional backend absence leaves core working. No unsupported SOTA/production claim. User decides whether to merge/tag/publish.

## 10. Independent numerical reference fixtures

The following reference harness is deliberately not product implementation. Copy it into `tests/reference/reference_oracles.py` and additionally write tests invoking the actual production registry. Direct arithmetic and exact combinatorics are independent of SciPy's method adapters; special-function tails checked by SciPy alone are not independent cross-library evidence. Use the same input conventions and compare structured results, not rounded screen text. Store fixture IDs in the evidence ledger. Where exact arithmetic applies, retain rational values alongside float conversion. For independent tail and statistical model checks, freeze values generated by a pinned R environment or authoritative NIST data, recording command, version and input hash; the final implementation session must execute these checks, not assume they passed here.

| Fixture | Inputs / independent expected result |
|---|---|
| R01 | x=[1,2,3,4]; mean 5/2, sample variance 5/3, population variance 5/4, linear Q1=1.75, Q3=3.25 |
| R02 | Standard Normal CDF(0)=1/2, SF(8)=erfc(8/sqrt(2))/2, approximately 6.2209605742718e-16 |
| R03 | Exp(rate=2) SF(1)=exp(-2), mean 1/2, variance 1/4 |
| R04 | Binomial(n=3,p=1/4) masses [27,27,9,1]/64; Poisson(0) point mass at zero |
| R05 | Welch A=[1,2,3], B=[2,4,6]; difference -2, SE=sqrt(5/3), t=-2/sqrt(5/3), df=50/17; p=2*t_sf(abs(t),df) |
| R06 | Paired differences [1,2,3]; mean 2, sample variance 1, t=2sqrt(3), df=2 |
| R07 | Binomial two-sided k=8,n=10,p=.5; p=112/1024=.109375 |
| R08 | Table [[10,20],[20,10]], expected all 15; Pearson chi-square=20/3, df=1, no continuity correction; Fisher via exact hypergeometric probability ordering |
| R09 | ANOVA groups [0,1,2] and [2,3,4]; SSB=6, SSW=4, F=6, df=(1,4), eta²=3/5 |
| R10 | p=[.01,.04,.03,.20]; Holm=[.04,.09,.09,.20]; BH=[.04,.0533333333333,.0533333333333,.20] |
| R11 | OLS x=[0,1,2,3], y=[1,3,2,4]; intercept 1.3, slope .8, SSE 1.8, df=2, x*=1.5 predicts 2.5 |
| R12 | U² integral analytic 1/3, variance 4/45; fixed evaluated values [0,1/4,1] mean 5/12, sample variance 13/48 |
| R13 | Beta prior (2,3), k=7,n=10 → Beta(9,6); posterior mean 3/5, variance 9*6/(15²*16)=.015; m=5 predictive mean 3 |
| R14 | Gamma(shape=2,rate=3), counts [2,4], exposures [1,2] → Gamma(8,6), mean 4/3, variance 2/9; future exposure 3 gives expected count 4 |
| R15 | Normal prior m0=0,v0=4; known observation variance 1, x=[1,2,3] → posterior mean 24/13, variance 4/13, predictive variance 17/13 |
| R16 | Exact independent-label permutation of [1,2] vs [3,4], absolute mean difference ≥2 in 2 of 6 assignments, p=1/3 |
| R17 | GLM intercept-only binomial successes=3/4: log odds log(3); Poisson counts [2,4] exposure [1,2] rate 2 |
| R18 | Kaplan–Meier [1,2,3], events [1,0,1]: [2/3,2/3,0] after those times |
| R19 | Fixed-effect synthesis y=[1,2], variances=[1,4]: weighted mean 6/5, variance 4/5 |
| R20 | AR(1) phi=.5, innovation variance 1, present value 2: h=2 forecast mean .5, variance 1.25; stationary variance 4/3 |

### 10.1 Executable arithmetic oracle

The following standalone Python code is intended to run with standard library only. Its assertions were executed during handoff preparation; the actual execution summary is appended at the end of this document. It checks reference quantities, not any AetherStatistics production code. The optional SciPy differential check that follows uses the installed SciPy environment and is explicitly not an independent oracle for SciPy adapters.

```python
from fractions import Fraction as Q
from itertools import combinations
from math import comb, erfc, exp, sqrt, log, isclose


def mean(x):
    return sum(map(Q, x), Q(0)) / len(x)


def var(x, ddof=1):
    m = mean(x)
    return sum((Q(v)-m)**2 for v in x) / (len(x)-ddof)


def close(a, b, rel=1e-12, abs_=1e-14):
    assert isclose(a, b, rel_tol=rel, abs_tol=abs_), (a,b)


def verify():
    x=[1,2,3,4]
    assert mean(x)==Q(5,2) and var(x)==Q(5,3) and var(x,0)==Q(5,4)
    close(erfc(8/sqrt(2))/2, 6.2209605742718e-16, abs_=0)
    close(exp(-2), .1353352832366127)
    assert [comb(3,k)*Q(1,4)**k*Q(3,4)**(3-k) for k in range(4)] == [Q(i,64) for i in [27,27,9,1]]
    a,b=[1,2,3],[2,4,6]
    v1,v2=var(a)/len(a),var(b)/len(b)
    assert mean(a)-mean(b)==-2 and v1+v2==Q(5,3)
    assert (v1+v2)**2/(v1*v1/2+v2*v2/2)==Q(50,17)
    close(float(mean(a))/sqrt(float(var(a)/3)), 2*sqrt(3))
    assert sum(Q(comb(10,k),2**10) for k in range(11) if comb(10,k)<=comb(10,8))==Q(7,64)
    assert sum(Q((v-15)**2,15) for v in [10,20,20,10])==Q(20,3)
    # Fisher fixed margins: X=top-left cell, row and column totals are 30.
    fisher=sum(Q(comb(30,k)**2,comb(60,30)) for k in range(31) if comb(30,k)**2<=comb(30,10)**2)
    assert 0 < fisher < 1
    groups=[[0,1,2],[2,3,4]]; grand=mean(sum(groups,[]))
    ssb=sum(len(g)*(mean(g)-grand)**2 for g in groups)
    ssw=sum(sum((Q(v)-mean(g))**2 for v in g) for g in groups)
    assert (ssb,ssw,ssb/(ssw/4),ssb/(ssb+ssw))==(6,4,6,Q(3,5))
    p=[Q(1,100),Q(4,100),Q(3,100),Q(20,100)]
    idx=sorted(range(len(p)),key=lambda i:p[i]); m=len(p)
    holm=[Q(0)]*m; bh=[Q(0)]*m; running=Q(0)
    for j,i in enumerate(idx):
        running=max(running,min(Q(1),(m-j)*p[i])); holm[i]=running
    running=Q(1)
    for j in range(m-1,-1,-1):
        i=idx[j]; running=min(running,m*p[i]/(j+1)); bh[i]=running
    assert holm==[Q(4,100),Q(9,100),Q(9,100),Q(20,100)]
    assert bh==[Q(4,100),Q(4,75),Q(4,75),Q(20,100)]
    x,y=[0,1,2,3],[1,3,2,4]
    slope=sum((Q(i)-mean(x))*(Q(j)-mean(y)) for i,j in zip(x,y))/sum((Q(i)-mean(x))**2 for i in x)
    intercept=mean(y)-slope*mean(x)
    sse=sum((Q(j)-intercept-slope*i)**2 for i,j in zip(x,y))
    assert (intercept,slope,sse)==(Q(13,10),Q(4,5),Q(9,5))
    assert intercept+slope*Q(3,2)==Q(5,2)
    assert Q(1,5)-Q(1,3)**2==Q(4,45)
    assert mean([0,Q(1,4),1])==Q(5,12) and var([0,Q(1,4),1])==Q(13,48)
    assert Q(9,15)==Q(3,5) and Q(9*6,15*15*16)==Q(3,200)
    assert Q(8,6)==Q(4,3) and Q(8,36)==Q(2,9)
    assert 1/(Q(1,4)+3)==Q(4,13) and Q(4,13)*6==Q(24,13)
    assert Q(4,13)+1==Q(17,13)
    data=[1,2,3,4]; exceed=0; total=0
    for ids in combinations(range(4),2):
        left=[data[i] for i in ids]; right=[data[i] for i in range(4) if i not in ids]
        exceed+=abs(mean(left)-mean(right))>=2; total+=1
    assert (exceed,total)==(2,6)
    close(log(3),1.0986122886681098)
    assert Q(2+4,1+2)==2
    surv=Q(1); vals=[]
    for risk,event in [(3,1),(2,0),(1,1)]:
        surv*=1-Q(event,risk); vals.append(surv)
    assert vals==[Q(2,3),Q(2,3),0]
    weights=[Q(1),Q(1,4)]
    assert sum(w*y for w,y in zip(weights,[1,2]))/sum(weights)==Q(6,5)
    assert 1/sum(weights)==Q(4,5)
    assert Q(1,2)**2*2==Q(1,2) and 1+Q(1,2)**2==Q(5,4)
    assert 1/(1-Q(1,2)**2)==Q(4,3)
    print('Reference arithmetic: PASS; Fisher two-sided =',float(fisher))

if __name__=='__main__':
    verify()
```

### 10.2 Further independent verification obligations

Run a frozen R script for Welch, paired t, binomial, Fisher, ANOVA, OLS, GLMs and supported survival/meta methods with the same method conventions. Example: `Rscript --vanilla tests/reference/oracle.R` writes JSON/CSV using reviewed installed packages or base R. For Fisher and binomial compare exact enumeration in addition to library values. For OLS independently solve the small rational system and test residual orthogonality. For continuous distributions use quadrature or identities, not merely two calls to the same SciPy special function. For GLM assess score norm and objective against known intercept-only solutions; for PCA verify reconstruction and projector, not exact eigenvector sign. For Bayesian samplers compare to analytic conjugate targets plus synthetic calibration, not only visually pleasing chains. For time series and survival use known conditional forecasts and exact risk sets. For meta-analysis check exact inverse-variance and leave-one-out manually. Each production method should be mapped to at least one independent formula, identity, enumeration, externally frozen reference or calibrated stochastic obligation and at least one adversarial boundary test; document shared dependencies when true independence is not achieved.

## 11. Verification strategy and quality gates

Use R7 evidence states `VERIFIED | PARTIAL | UNVERIFIED | FAILED | N/A`. A hard gate is not closed by a plan, an existing file, an illustrative plot, or a mocked provider. Store exact revision, command, environment, test results, artifact paths/hashes, and scope. Specification-only work is `SPECIFIED`; the executable reference checks here qualify only the arithmetic oracle, not the repository. No independent agent runtime is asserted: requested frameworks informed separate specification, falsification and audit passes in the current environment; OmO uses the native bounded fallback (no runtime tools exposed). R7 is the contract/evidence discipline, Trillion Developer++ the specialist handoff structure, Algorithm Foundry the oracle/benchmark discipline, Cognitive Expansion the alternative design review, Aether Synthesis the capability selection lens, Adversarial Reviewer and Assurance Kernel the falsification/gating lens. No empirical synthesis uplift or independent human audit is claimed.

### 11.1 Requirement ledger mapping

| Requirement | Criticality | Coverage / evidence gate |
|---|---|---|
| REQ-01 local CPU-first, Windows/Ubuntu, no mandatory paid API/GPU | HARD | A1,E1,F3,F5,L3; offline clean-install matrix |
| REQ-02 strict data provenance and immutable project | HARD | A2,A3,E5,F2; hash/crash/round-trip tests |
| REQ-03 distributions and moments | HARD A–F | B1–B3,F1; exact/tail/domain tests |
| REQ-04 inference/effects/assumptions | HARD A–F | C1–C5,F1; analytic+external reference |
| REQ-05 regression and prediction diagnostics | HARD A–F | D1–D2,F1; residual/rank/prediction tests |
| REQ-06 Bayes, Monte Carlo and resampling | HARD A–F | B4,D3–D5,F1; analytic and stochastic references |
| REQ-07 usable UI, editable gallery, visualization and exports | HARD | B5,E1–E5,F2,F3; actual browser/figure/MP4 lane |
| REQ-08 CLI, SDK and API semantic parity | HARD | A5,E1,F3,F5; real invocation and results |
| REQ-09 dependency provenance/license and honest performance | HARD evidence; SHOULD speed budgets | A1,F4,L3,L5; SBOM, raw benchmark samples |
| REQ-10 native ecosystem integration | HARD advanced, neutral initial | E5,L4; pinned real compatibility tests, inaccessible repo remains blocked |
| REQ-11 advanced regression/design/Bayesian/dependent/meta/scale | HARD advanced | G1–L5; every subcampaign's acceptance |
| REQ-12 no unjustified scientific or completion claims | HARD | C5,F1–F5,K5,L5; independent evidence review |

### 11.2 Adversarial review matrix

| Attack | Expected failure behavior / falsifier |
|---|---|
| Variance ddof swap, gamma rate/scale inversion, reversed group order | Rational/analytic fixture fails; mutation killed |
| Underflow and cancellation, CDF=1 but positive upper tail | SF/log-SF preserved, explicit underflow state, no false zero |
| Constant and empty data, all missing, zero residual variance | Declared not-estimable/undefined policy, no silent finite inference |
| Huge offset 1e12, near singular X, duplicate columns, integer >2^53 | Stable centered result or explicit conditioning/representation error |
| Tied ranks, unmatched pairs, zero margins and all successes | Correct method/tie/pair/count handling and visible warnings |
| Bootstrap invalid replicates, optional stopping, multiple comparisons | Strict resampling and plan/family policy; no nominal coverage claim |
| Same seed with different job schedules, cancellation and restart | Replicate identity parity, incomplete work not final output |
| Data leakage in CV, temporal dependence, clustered observations | Split and method restrictions, no false iid assumptions |
| Separation, bad MCMC chains, singular PCA, censored data | Nonqualification or appropriate undefined state, no arbitrary fallback |
| Duplicate or dependent studies, incompatible effect scales, causal DAG cycle | Reject or explicit restricted method, not pooled as independent |
| ZIP traversal, symlink, Unicode/case collisions, malformed JSON, CSV formula | Reject unsafe archive/input, safe export option, preserve old project |
| Hostile localhost origin, port conflict, oversized upload, worker crash | Structured errors, bounded resource behavior, no remote access |
| Browser reload/stale edits, cache poisoning, concurrent writers | Immutable result binding, stale revision rejected, recovery test |
| Missing FFmpeg/GPU/PyMC/R, wrong Python, offline clean install | Honest capability matrix, CPU core still works, no hidden download |
| Misleading axes/intervals, plot decimation alters inference | Semantic plot tests and full-data fit invariance |
| Benchmark compares differing methods, cherry-picks trials or ignores overhead | Reject report, rerun equivalent workload with raw samples |

### 11.3 CI and test taxonomy

Unit tests for schema and methods; reference tests for numerical behavior; Hypothesis property tests with bounded examples and reproducible failing inputs; integration tests for storage, API and process lifecycle; browser e2e through Playwright installed only in dev/CI; headless plot and FFmpeg smoke; packaging/installation/offline tests. Use `pytest -m 'not slow'` for scoped iteration with explicit markers, not for final closure if slow tests are required. Separate tests with slow stochastic calibration and optional backend requirements into named lanes, each hard for the corresponding claimed tier. Baseline CI: `windows-latest` and pinned supported Ubuntu runner (e.g. 24.04) × Python 3.11/3.12; install locked dependencies, lint/typecheck (Ruff and mypy or equivalent), schema verification, complete core tests, wheel/sdist smoke, browser and FFmpeg lane for each OS, no-optional-deps lane, license/SBOM, artifact collection. Browser binaries provisioned during online CI setup or local wheelhouse preparation; runtime offline smoke denies external connections. Pin action versions to reviewed immutable SHAs when practical; capture exact runner image and dependency hashes. Do not mark required failing tests xfail or skip without evidence and approved scope change. External R fixture generation is optional installation for ordinary users but cross-oracle evidence required for qualification; run dedicated reference lane or import reproducible frozen fixtures with provenance.

Use two distinct stochastic tests: fixed-seed deterministic replay and distributional calibration. For independent simulation replications, predeclare N, seeds, true target, standard error and tolerance (e.g. five theoretical SE for a smoke; Wilson interval for empirical coverage). For coverage calibration use a binomial interval on successes, report actual coverage and MC precision; avoid requiring the estimate equal exactly nominal. If multiple stochastic gates, predeclare aggregate false-failure policy or apply conservative simultaneous thresholds. No repeated seed shopping after a failure. Preserve failed seed and investigate. Do not use blanket `rtol=0.1` to accommodate unknown algorithm errors.

### 11.4 Acceptance closure and evidence independence

Every subcampaign ledger row: ID, requirement refs, dependencies, code paths, fixture/test IDs, exact revision, command, environment, artifact hash, status and unresolved issues. Gate chain: specification consistency → implementation mapping → unit/reference evidence → integration/E2E → falsification → selective repair → re-verification of invalidated downstream gates → packaging → release audit. Separate design and verification roles logically; use independent implementations/analytical oracles where available, not unsupported claims of independent workers. No claim of production readiness or superiority. Release candidate can exist while evidence open, but cannot be labeled qualified. On repeated failure with same cause, record blocker and next discriminating experiment rather than recycling unchanged action.

## 12. Performance and benchmark protocol

Reference performance targets are proposed engineering budgets, not observed measurements. Baseline reference hardware class: ordinary four-core x86-64 CPU, 8–16 GiB RAM, SSD; exact device recorded at measurement. Single job by default, BLAS threads pinned to 1 for reproducibility benchmark, separately test controlled multithreading. Warm after import and report cold startup separately. Use at least 7 independent measured repetitions for cheap operations; for expensive simulations at least 3 and disclose sample count; report median, p95 where sample count adequate (otherwise max and individual samples), peak RSS, raw timing and system context. Time full workload including validation, serialization and rendering separately from compute-only. Compare direct library calls on identical already-normalized inputs and also complete end-to-end user workflow; never compare a direct library's compute-only time with application's total time as speedup. Accuracy tests precede timing; check equal output semantics, seeds, tolerances, solver convergence and completed replicates. Include unfavorable workloads and no outlier deletion without predetermined objective rule.

| Workload | Target budget, not measured |
|---|---|
| Cold CLI `doctor` | ≤5 s on reference SSD, with dependencies installed |
| Import and profile 100k×10 finite numeric CSV | ≤5 s, peak incremental RSS ≤512 MiB |
| Descriptive 100k×10 | ≤2 s compute, bounded memory |
| Welch two groups of 50k | ≤1 s compute |
| OLS 50k rows × 10 columns | ≤3 s compute, diagnostics separately ≤5 s |
| 100k scalar MC draws / bounded mean estimator | ≤2 s compute |
| 10k bootstrap replicates, n=100, mean | ≤5 s, memory bounded by chunks |
| Standard SVG/PNG chart up to 10k plotted points | ≤2 s warm static render |
| UI interaction not triggering computation | p95 ≤100 ms in tested browser on reference hardware |
| 48-frame 1080p animation | ≤90 s CPU including encoding, report actual FPS |
| L streaming 1M×10 | peak within configured budget, no false exact quantile claim |

If a target misses, record measured value, bottleneck and corrective proposal. Only performance targets explicitly made hard by user or safety/resource requirements block release; correctness and resource caps remain hard. Do not compromise method semantics to improve a benchmark. GPU optional candidate qualified only by L3 conditions. No comparison to JASP/R/other product unless versions, equivalent method and comparable task measured. Use benchmark JSON schema: workload ID, input hash/shape, seed, method/version, baseline ID, device/OS/Python/BLAS, threads, repetitions, warmup count, raw times, RSS, accuracy check, result status and timestamp. Hardware-specific thresholds not universal CI pass/fail on shared runners; test resource bound deterministically and record timing trends separately.

## 13. Installation and operational requirements

Use `python -m venv .venv` and pip, supported versions checked before installation. Windows installer takes optional `-Wheelhouse` and `-PythonExe`, uses `&` with argument arrays and `$ErrorActionPreference='Stop'`, checks `$LASTEXITCODE`, does not alter global execution policy or PATH. Bash installer uses `set -euo pipefail`, `python3` configurable, paths quoted and resolves script directory independent of current directory. Both install from reviewed locked requirements with hashes and a built package wheel (or explicit dev mode editable install after lock), never run remote shell commands. Initial dependency acquisition may require internet; offline installation uses prepared matching OS/Python wheelhouse with `--no-index --find-links`, hashes, all transitive wheels including build dependencies where needed. No runtime network downloads. Provide OS-native instructions to install FFmpeg separately; detect ffmpeg and ffprobe on PATH, do not auto-download executables or bundle without license review. On Ubuntu, supported Python and venv package must be present; no automatic sudo in scripts. On Windows, use trusted Python installer or existing Python 3.11/3.12, do not assume `python` resolves to correct version.

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
.\aetherstats.ps1 doctor --json
.\aetherstats.ps1 serve --port 8772
```

```bash
bash install.sh
bash aetherstats.sh doctor --json
bash aetherstats.sh serve --port 8772
```

Offline variant documented with exact flags `-Wheelhouse PATH` / `--wheelhouse PATH`. Server prints loopback URL and actual port, fails if occupied unless user explicitly chooses another, does not open firewall. Stop Ctrl+C cleanly, terminate child jobs, mark interrupted state and preserve completed results. Logs stay local with bounded rotation; avoid raw dataset contents or full paths by default. `doctor` enumerates package versions, backend capabilities and optional tools, not arbitrary machine identifiers. User can remove .venv or application files without deleting project folder; uninstall does not remove data. Backup and restore use verified project bundles; document project migration, recovery and replay commands with real tested examples.

Dependency policy: prefer permissively licensed libraries (NumPy/SciPy/statsmodels/pandas typically BSD-family; FastAPI/Pydantic commonly MIT; Uvicorn commonly BSD; Matplotlib its own permissive license; verify all actual versions). Review PyMC/ArviZ/scikit-learn/DuckDB/Arrow and transitive libraries when added. FFmpeg licensing depends on build/configuration and codecs; invoking user-installed binary avoids bundling assumption, but distribution of any binary requires actual review. GPL software such as R and JASP can be separate user tools/oracles; do not copy/link code or distribute incompatible derivatives without explicit license decision. Maintain `THIRD_PARTY_NOTICES.md`, SPDX identifiers, actual license texts where required, package/version/hash/source URLs, dataset provenance and license, font/asset provenance and generated-artifact records. Project license itself is user-controlled: preserve existing repository license, do not silently assign a new one. If blank repository, propose license and record pending decision; no unauthorized public release.

## 14. Sprint execution plan and governance

Core-code-first: A1–A5 then B and C as dependency graph permits; D completes usable scientific workflows before E UI polish. E follows real result schema, never mock scientific cards. F performs scoped tests throughout and consolidated matrix once all baseline gates ready. Candidate schedule: first half A–C, next D, then E–F across second day; not a commitment or completion estimate. Parallelizable packets are disjoint files/fixtures, not simultaneous modifications to shared registry or schema. One integrator owns public contracts and reconciles every change. Advanced G–L start after actual baseline evidence, with G/H and I/J lanes potentially independent only after declared dependencies, K/L integrate. Do not execute every future campaign as part of initial sprint merely to claim completeness.

On implementation start, inspect target repo status, branches, instructions, manifest and actual code/CI. If empty, initialize smallest topology; if nonempty, reconcile handoff with existing contracts and preserve useful implementation. Use a feature branch, atomic commits grouped by subcampaign or coherent batch, no force push, no destructive history changes. Record campaign state, predecessor, base/head and acceptance artifacts. Check actual remote head and CI rather than assuming old green status survives a new commit. User requested implementation in another session; this session is specification only. No remote writes performed. For next session, authority to implement does not imply authority to merge, tag, release, or publish; follow user instructions. Missing repository or inaccessible branch is an explicit blocker, not license to create a different repo.

## 15. Complete agent instructions to install in repository

### AGENTS.md (copy entire fenced block)

```markdown
# AetherStatistics — Engineering Contract

## Authority and scope
Read this file, the Master Implementation Handoff, current repo instructions, actual branch/head, and existing evidence before edits. Current user direction controls scope and authorized operations. Preserve prior working code, project data, license and history. No force push, destructive cleanup, automatic merge/tag/release/publish or sibling repository writes without explicit authority. Do not claim access to unavailable runtime or CI. If target is inaccessible, record blocker and continue only with authorized local work.

## Architecture
Python 3.11/3.12, CPU-first local scientific modular monolith, typed registry/SDK, local loopback UI, no mandatory paid API/cloud/GPU/Blender/Node. Reuse NumPy, SciPy, statsmodels, pandas and Matplotlib through strict adapters; no custom special functions or unnecessary framework layers. Core must not depend on UI/API/render; all interfaces call the same scientific functions. Optional backends isolated and honestly reported. No arbitrary code execution from projects, no pickle, no CDN. Use immutable snapshots and explicit schema versions; preserve source hashes, row identities, units, missing policies, assumptions and derivation. No silently changed estimand, dtype, parameterization, random stream, test direction, denominator or interval.

## Scientific invariants
Require valid domain, finiteness, shape, observation unit and declared design. Never silently impute, drop rows, choose a test from preliminary significance, report undefined as zero, infer causality or equate p with probability of a hypothesis. Distinguish PDF/PMF, SF/CDF, sample/pop variance, CI/credible/prediction intervals, exact/approximate tests, MC error/model uncertainty. Use stable tails, centered computation, rank/conditioning checks, explicit failure status and diagnostic provenance. Use SeedSequence/PCG64 with numeric stream IDs, per-replicate scheduling invariant; no global RNG. Do not promise bitwise parity across differing BLAS/hardware. Fit full eligible data; chart decimation only for presentation. No misleading or fabricated plots, evidence, benchmark or CI.

## Execution discipline
Use core-code-first. Follow A–F for initial release, G–L only when authorized. Each subcampaign has dependencies, deliverables and acceptance; maintain requirement ledger. Inspect dependencies before edits; generate minimal cohesive code, run scoped checks per batch, retain counterexamples, fix root cause, rerun affected gates. Keep failed seeds and experiments. Never weaken a test or skip required CI to make status green. Separate analytic or external oracle from production implementation where possible; mutation tests target parameterization, signs, ddof, pairing and numerical edge cases. Report actual observed results and residual gaps. Use optional capability error rather than silent substitute. Scope release claims to exact tested SHA and environment.

## Commands and gates
Use documented install.ps1/install.sh and aetherstats wrappers; verify wheel outside checkout, both Windows and Ubuntu, Python 3.11/3.12. Run lint, typecheck, unit/reference/property/adversarial tests, real API/SDK/CLI parity, browser e2e, figure exports, FFmpeg lane and no-optional-dependency/offline lanes as applicable. Run full matrix at release boundary and whenever cross-platform risk requires. Record commands, output, revision, dependencies, dataset hashes, artifacts and acceptance states VERIFIED/PARTIAL/UNVERIFIED/FAILED/N/A. N/A requires rationale. Hard unresolved gate blocks qualification. Benchmarks report equivalent semantics, environment, raw samples, accuracy and memory; targets are not measurements. Preserve dependency licenses and provenance; do not change project license unilaterally.

## Handoff
At stop, report actual head and branch, completed/open subcampaigns, tests and CI status, known defects, rejected approaches, assumptions and precise next action. Do not restart completed campaigns unless evidence invalidated. On divergence reconcile ancestry; never resurrect superseded decisions. Update docs/README with actual commands and screenshots. Do not claim SOTA, production readiness, independent audit or native sibling compatibility without evidence. If user requests only planning, no repository changes.
```

### CLAUDE.md (copy entire fenced block)

```markdown
# AetherStatistics — Model-specific execution entrypoint

AGENTS.md and the Master Implementation Handoff are canonical project contracts. Read them first; this file adds execution guidance, never weakens scientific or authority constraints. Inspect actual working tree, branch/head, CI and existing instructions. Do not overwrite or rebuild functioning modules unnecessarily. Use only requested campaigns and preserve all previous verified behavior.

Work in bounded batches with explicit prerequisites. Prefer direct library adapters plus independent numerical fixtures over long custom numerical implementations. Do not re-read entire historical chat or codebase when a pinned checkpoint and relevant source files suffice; verify checkpoint ancestry and targeted code. Keep one coherent registry and schema; resolve contradictory assumptions before implementation. Use typed structured terms, immutable data, stable row identities and explicit RNG streams. Do not add a dummy UI, fake charts, placeholders, inert buttons, unsupported scientific claims or mock-only tests.

For every subcampaign: identify exact requirements and dependencies; implement real functionality and docs; execute the production-facing reference, property and adversarial tests; record observed output; repair root cause and reverify impacted gates. Use same numerical semantics across SDK, CLI and browser. For optional backends, distinguish availability and qualification; no silent fallback to different statistical method. Respect resource caps and local-only runtime. No test threshold changes simply because tests fail. Separate fixed-seed reproducibility from stochastic calibration; do not shop seeds. Keep actual logs and artifact hashes.

Reserve full CI matrix for consolidated release and cross-platform risks; use scoped tests while developing. Verify exact head SHA and final required jobs. Do not report cancelled/skipped/unobserved CI as pass. Do not merge, force-push, publish or modify siblings absent authority. If a capability is unavailable, state the blocker and precise evidence needed. Continue from verified campaign state, not assumptions. Final response compact: delivered functionality, exact tests/CI, blockers and next action. Update ledger and docs; never claim completion from code presence alone.
```

## 16. Copy-ready implementation prompts

### Initial execution (A–F)

```text
Execute the attached AetherStatistics Master Implementation Handoff end to end for Campaigns A–F, all 30 individually specified subcampaigns A1–F5.

Activate Trillion Protocol. Use UCS-Pro R7, Trillion Developer++, Algorithm Foundry, Cognitive Expansion Operator v2.0, OmO Controller, Aether Synthesis, Adversarial Reviewer, Assurance Kernel and any other relevant available skills.

Target repository: https://github.com/SaridakisStamatisChristos/AetherStatistics

Inspect the actual repository, current branch/head, instructions, existing code and CI before implementation. Reconcile existing work; if empty, establish the specified architecture. Follow core-code-first, local/offline CPU-first and native Windows/Ubuntu constraints. Reuse mature numerical libraries, preserve all mathematical, inferential, reproducibility, data-provenance and visualization contracts. Implement real SDK, CLI, local UI, editable gallery, exports, installers and all evidence gates. Use scoped verification during development; reserve consolidated full matrix for final qualification and necessary cross-platform risks. Execute independent reference fixtures through real production adapters, plus adversarial/property/regression tests. Never fabricate results or weaken gates. Use autonomous reversible engineering decisions. No placeholders, no sibling repository modifications, no paid/cloud/GPU requirement. Maintain campaign ledger and exact evidence. Deliver a functional A–F release candidate only when the required gates are observed; otherwise report precise incomplete gates and next action. Do not start G–L unless explicitly instructed. Do not merge/tag/publish without authorization.
```

### Subsequent expansion execution (G–L)

```text
Continue AetherStatistics from the actual verified A–F baseline using the attached Master Implementation Handoff. Activate Trillion Protocol; use UCS-Pro R7, Trillion Developer++, Algorithm Foundry, Cognitive Expansion Operator v2.0, OmO Controller, Aether Synthesis, Adversarial Reviewer and Assurance Kernel plus relevant skills.

Target: https://github.com/SaridakisStamatisChristos/AetherStatistics

Inspect actual head, CI, ledger and baseline contracts. Resolve any A–F regressions before advanced work. Execute G1–L5 in full dependency order, preserving existing behavior, schemas or documented migrations, CPU-first operation, and independent statistical verification. Add only qualified optional backends; do not claim GPU gains without measurements. Inspect pinned sibling repositories before native adapter claims; no sibling modifications. Keep inaccessible native integrations explicitly blocked, not fabricated. Use scoped tests per batch, consolidated advanced matrix at final qualification, and independent adversarial review. Deliver actual advanced methods, UI, examples, SDK/CLI, exports and benchmark/provenance evidence. Report exact completed and unverified gates, revision and CI; no unauthorized merge/release.
```

## 17. Structural audit and execution evidence

The following appendix is generated after the actual structural audit and arithmetic checks. It is not evidence that the planned application exists or has passed CI.

| Audit item | Observed outcome |
|---|---|
| Campaign IDs and distribution | PASS: exact ordered set A1–L5; 12 campaigns × 5; 30 initial and 30 advanced |
| Required subcampaign fields | PASS: all 60 contain nonempty Dependencies, Requirements, Deliverables and Acceptance fields |
| Dependency topology | PASS: 148 explicit directed edges, all valid earlier IDs, acyclic, F5 covers all A–F ancestors and L5 covers all A–L ancestors |
| Arithmetic oracle (section 10.1) | PASS: executed all embedded assertions on Python 3.13.5; exact Fisher p = 0.019383188261789967 |
| Library differential smoke | PASS: SciPy 1.17.0, NumPy 2.3.5; Welch, binomial, Pearson chi-square, Fisher, ANOVA, Normal SF, Binomial PMF, OLS coefficients, Beta mean, Gamma variance checked against stated analytic values |
| Scientific product implementation | UNVERIFIED: no AetherStatistics production code executed; no CI, benchmark or Windows/Ubuntu run claimed |
| Native sibling adapter | UNVERIFIED: README-level inspection of MathStudio/Scholar only; Grid and target 404; exact adapter interfaces deferred |
| Independent cross-tool reference | UNVERIFIED: no R execution or external frozen fixture verification performed in this handoff |

Manual consistency review: resolved ANOVA reference to F=6 and eta²=3/5 for the declared integer groups; checked group order, denominator, prior rate/scale, discrete inclusivity, exact/random permutation denominator, tail cancellation, prediction versus confidence intervals, and baseline versus advanced dependencies. Structural and arithmetic checks do not certify every future scientific algorithm. The source of all prospective performance budgets is engineering judgment, not measured speed. The real OmO runtime and independent external reviewer were not available; bounded native passes and executable arithmetic were used instead.

**Disposition:** specification delivered, implementation verification open. Continue Wave III with AetherOptimization when instructed.
