# A–F qualification reconciliation — 2026-12-05

This audit is evidence-based, not a release certificate. Source qualified by hosted CI: `14233b5ef5e8030338c705051973a76cc19e5671`; main base `9c966f300573dd668827c2eacb706702e95f8471`. [Run 47474811732](https://github.com/SaridakisStamatisChristos/AetherStatistics/actions/runs/47474811732). The repair branch preserves the scientific core, BSD-3-Clause license, locked dependencies and G–L handoff. No tag or release is authorized.

## Recovered evidence

All four qualification ZIPs and the independent R ZIP were retrieved and inspected in the audit environment. The four qualification XMLs each record 163 tests, 0 failures, 0 errors, 0 skips. Four sets of 140 archived files are present in their manifest (excluding the manifest itself) and every archived SHA-256 matches. Each of 140 platform-wheel entries has a retained notice; 352 notice references (88 per lane) matched their stored SHA-256. The four source archives/wheels were present. The R artifact has eight reference quantities and the job's production-adapter checker passed. These archives provide observed evidence for the original source only.

| Lane | Artifact ID | ZIP SHA-256 | Native paths |
|---|---:|---|---:|
| Ubuntu 3.11 | 15913063165 | 73377a409411939ac4bd978a1afc05fd5cb68c9e291f1949ac26a2830eb2c514 | 252 |
| Ubuntu 3.12 | 15913652230 | 5851e60e99384dd331a0a5834a6ef608414744e988a0891a2be630a7147ef483 | 252 |
| Windows 3.11 | 15913867826 | 5cf2d6dc26a3eaf11f9b8cd6424710d9aca1ea9a2efaf733d557e448b8eef324 | 230 |
| Windows 3.12 | 15914167286 | f87c4468136ba58a9beabe39944124ea5e96ed20ee5150fdd36295de23f2d2f1 | 230 |

## Actual measured soft-target results (median seconds; UI p95)

| Workload | Target | Ubuntu 3.11 | Ubuntu 3.12 | Windows 3.11 | Windows 3.12 |
|---|---:|---:|---:|---:|---:|
| Import/profile 100k x 10 | 5 | 4.2902 | 5.0949 | 5.7152 | 5.4861 |
| Descriptive 100k x 10, chart arrays | 2 | 2.5408 | 3.2203 | 9.2817 | 6.2480 |
| Monte Carlo 100k | 2 | 1.7117 | 3.9721 | 2.2986 | 4.5528 |
| Welch 50k | 1 | 0.0003 | 0.0004 | 0.0004 | 0.0004 |
| OLS 50k x 10, design/diagnostics | 3 | 0.0705 | 0.0886 | 0.1351 | 0.1320 |
| Animation 48 frames 1080p | 90 | 8.1459 | 11.3604 | 9.5715 | 10.7042 |
| UI no-compute tab p95 | 0.1 | 0.0161 | 0.0158 | 0.0155 | 0.0155 |

All measured accuracy gates precede timing; not a controlled reference-host benchmark. Cold doctor, bootstrap, SVG/PNG rendering also met their stated soft targets on each lane. Raw samples are preserved in the linked artifacts. Memory is process-level telemetry, not proof of incremental peak per workload. Soft misses are disclosed, not reclassified or optimized by weakening scientific semantics.

## License reconciliation

Every platform inventory entry had a notice and the collected bytes matched hashes. NumPy/SciPy notices include GCC runtime terms and exceptions; Linux ships libgfortran, libquadmath and OpenBLAS paths. Windows NumPy/pandas list MSVC runtime DLLs and OpenBLAS is present. Linux Pillow lists codec, font and compression libraries, including libjpeg and X-related dependencies; the native components are not blanket-permissive based on top-level metadata. Matplotlib retains DejaVu/STIX notices. The application wheel is separate from dependency wheels and does not redistribute FFmpeg/R/browser binaries. Keep dependency wheels intact with notices; before publishing a bundled wheelhouse, review applicable source/offer and runtime redistribution obligations and codec-specific licenses. No legal certification is claimed; technical inventory integrity is closed, distribution approval is not.

## Focused repair

The old hidden bundle input was not reachable through the keyboard. Replace its label-only trigger with a native named button, maintain busy-state disabling, use the existing configuration lock during unpack, reset file selection to allow retry, and expose section state through aria-pressed and aria-controls. The skip target becomes programmatically focusable. Real-browser regression now exercises Tab, Enter, section state and the actual file chooser. A new ten-case test module covers version and CLI/SDK parity, one-cell identity, filter IDs, invalid imports, file budget, RNG reordering/bounds, continuous tails/moments, discrete support and quantiles and Bayesian predictive mass. Local scoped run: 36 passed (10 new and 26 existing), JavaScript syntax checked. Local Python 3.13 with nonlocked dependency versions is supplemental, not supported-platform qualification. Local Chromium attempted the real browser test and was blocked by administrator policy at loopback navigation, before application checks. Preserve this failure as an environmental blocker; hosted browser evidence is required for the change.

## Contract-by-contract reconciliation

| Gate | State at audit | Observed original evidence | Exact remaining work |
|---|---|---|---|
| A1 | PARTIAL | test_every_registered_schema_has_explicit_boundary; test_registry_duplicate; test_invalid_requests; wheel_smoke.py; native_install_smoke.py | New explicit unsupported-version/CLI parity test passed locally; run it in locked hosted matrix. |
| A2 | PARTIAL | test_csv_mask_and_transform; test_stale_writer_recovery; test_archive_roundtrip; test_archive_rejects_unsafe; test_zip_case_and_symlink; test_atomic_crash_preserves_manifest; test_corrupt_hash_and_future_version | New one-cell identity/filter test passed locally; reconcile it against the locked matrix. |
| A3 | PARTIAL | test_csv_mask_and_transform; test_10k_explicit_population; test_large_integer_rejected; test_api_duplicate_json_and_resource_bound | New invalid float/int and oversized-file tests pass locally; declared shape before allocation and locked matrix need explicit evidence. |
| A4 | PARTIAL | test_R01; test_shifted_empty_single_and_all_missing; test_summary_translation_permutation; test_grouped_empty_level_and_covariance | Need complete constant/ties/negative affine and finite serialization acceptance mapping. |
| A5 | PARTIAL | test_rng_identity; test_rng_golden_locked_version; test_mc_batch_invariance; test_rng_no_global_mutation_and_event_boundary | New reordered stream, invalid stream/seed/replicate and CLI/SDK parity passed locally. Running-summary independent comparison and locked matrix remain. |
| B1 | PARTIAL | test_R02_R03_R04; test_all_continuous_cdf_quantile_monotonic; test_density_against_independent_formulas; test_moment_identities; test_actual_continuous_domain_mass | New far-tail, uniform density integral and singular/undefined moment tests passed locally; all-family normalization and locked matrix remain. |
| B2 | PARTIAL | test_R02_R03_R04; test_degenerate_discrete_and_floor; test_discrete_inclusivity_and_underflow | New quantile inequality, support and sample type checks pass locally; explicit discrete plot semantics and locked matrix remain. |
| B3 | PARTIAL | test_R01; test_histogram_unequal_widths_and_manifest; test_discrete_inclusivity_and_underflow; test_heatmap_box_and_fit_views | New closed/empty interval and tail tests pass locally; explicit ECDF continuity and locked matrix remain. |
| B4 | PARTIAL | test_R12; test_mc_batch_invariance; test_rng_no_global_mutation_and_event_boundary; test_fast_mc_matches_locked_scipy_stream; test_cancel_before_publication; test_invalid_requests | Need an independent full running-summary reduction check and cancellation at chunk boundaries, not only job cancellation. |
| B5 | PARTIAL | test_all_gallery_compute_and_render; test_animation_plans_use_production; test_scheduled_animation_is_stored_and_seekable | Need explicit analytic sample-mean variance and edited-invalid gallery preservation assertions. |
| C1 | PARTIAL | test_R06; test_paired_long_alignment_and_losses; test_constant_and_missing; independent R lane | Need reverse/reordered paired cases, duplicate-key and one-sided interval assertions. |
| C2 | PARTIAL | test_R05; test_R09_R10; test_welch_sign_scale_and_constant; independent R lane | Need explicit unequal sample sizes, scale/translation, one/both-zero variances and CLI effect labels. |
| C3 | PARTIAL | test_R07_R08; test_invalid_requests; test_registry_duplicate; independent R lane | Need boundary CI endpoints, fractional contingency rejection and expected-count warning assertion. |
| C4 | PARTIAL | test_R09_R10; test_anova_report_uses_selected_alpha; test_grouped_empty_level_and_covariance | Need multiplicity permutation invariance, nonlinear zero Pearson and zero-within-variance/metadata tests. |
| C5 | PARTIAL | test_report_never_claims_no_effect_or_cause; test_anova_report_uses_selected_alpha; test_import_analysis_export_replay | Need undefined interval and adjusted/unadjusted report golden assertions. |
| D1 | PARTIAL | test_R11; test_rank_deficiency_and_unseen_category; test_ols_response_units_do_not_suppress_inference; test_prediction_numeric_types | Need independent rational design solution, permutation, n<=p and high-condition/constant response assertions. |
| D2 | PARTIAL | test_R11; test_rank_deficiency_and_unseen_category; test_heatmap_box_and_fit_views; test_prediction_numeric_types | Need leverage bounds, extrapolation, perfect-fit interval policy and row-ID mapping after sorting. |
| D3 | PARTIAL | test_R13_R14_R15; test_bayes_sufficient_statistic_likelihood; test_invalid_requests | New predictive normalization and credible label tests pass locally; normal prior-only/variance and report distinction coverage plus locked matrix remain. |
| D4 | PARTIAL | test_R16; test_bootstrap_invalid_strict_and_random_permutation; test_exact_permutation_is_unit_invariant | Need explicit nonexchangeable rejection, tie counts, bootstrap warning, resampling-specific seed/chunk parity. |
| D5 | PARTIAL | test_import_to_replay_without_ui; test_sweep_cap_and_replay; test_cancel_before_publication; test_worker_death_and_restart | Need comparison labels/assumptions and cancellation with a prior completed result preserved. |
| E1 | PARTIAL | test_real_process_http_sdk_parity; test_cancel_before_publication; test_worker_death_and_restart; test_api_duplicate_json_and_resource_bound; native_install_smoke.py | Need explicit occupied-port and upload/traversal negative checks, rather than only source inspection. |
| E2 | PARTIAL | test_import_analysis_export_replay; real Chromium screenshots; native-wheel-browser.xml | Found hidden file input keyboard defect; repair and keyboard regression included. Hosted browser rerun required; local browser blocked by administrator. All-primary-control focus/clipping coverage remains. |
| E3 | PARTIAL | test_all_gallery_compute_and_render; test_histogram_unequal_widths_and_manifest; test_heatmap_box_and_fit_views; test_presentation_options_preserve_series | Need complete semantic labels, omitted-mass and grayscale/dark figure review, not just valid SVG/PNG. |
| E4 | PARTIAL | test_48_frames_and_ffprobe; test_scheduled_animation_is_stored_and_seekable; test_animation_plans_use_production; wheel_smoke.py | Need FFmpeg-absent export fallback and cancellation/no-orphan encoder assertions. |
| E5 | PARTIAL | test_archive_roundtrip; test_neutral_roundtrip; test_text_palette_wcag_45; test_import_analysis_export_replay; wheel_smoke.py | Keyboard bundle defect repaired, hosted regression pending. Physical screen-reader audit and report warning/hash assertions remain. |
| F1 | VERIFIED (original SHA) | R01-R16 via production registry; independent R 4.3.3 CSV (eight reference quantities); four mutation reports, five killed per lane | Original 14233b5 reference and mutation gate verified; branch final qualification still required. |
| F2 | PARTIAL | test_invalid_requests (20 cases); deterministic Hypothesis properties; test_worker_death_and_restart; test_import_to_replay_without_ui; 163 tests, zero skips per lane | No failed original hosted cases; new E2 defect repair needs independent hosted regression and residual assertions. |
| F3 | PARTIAL | wheel_smoke.py and native_install_smoke.py passed all four lanes; native-wheel-browser.xml; offline and absent optional tools | Positive install/reinstall/preservation/wrapper gates observed. Explicit bad-installer nonzero/actionable error test remains. |
| F4 | PARTIAL | Four complete manifests, 140/140 artifact files verified per lane, 35 wheels per lane, 88 notice references per lane verified, benchmarks and actual screenshots | Soft performance misses recorded; bundled GCC runtime/Windows MSVC runtime/Pillow native obligations require distribution-scope review, not blanket license certification. |
| F5 | UNVERIFIED | Original hosted five jobs successful; original run artifacts inspected; branch-specific 30-row reconciliation | Strict 30/30 not established; remaining row-level gaps and new exact-branch qualification block v1.0. |

Do not treat broad test names as proof of every subcriterion. Historical issue text remains preserved in requirements.json; new reconciliation explicitly supersedes stale claims that hosted qualification/R execution never occurred. Strict v1.0 remains gated by remaining precise checks and exact-branch hosted qualification. No further full-matrix reruns were manually requested.

## Integrated qualification checkpoint — 2026-12-05

The exact repair candidate [`2fbbaa4`](https://github.com/SaridakisStamatisChristos/AetherStatistics/commit/2fbbaa4d71c4761a7752f82c547db905a4662752) passed both [push qualification 47550196620](https://github.com/SaridakisStamatisChristos/AetherStatistics/actions/runs/47550196620) and [PR qualification 47550212782](https://github.com/SaridakisStamatisChristos/AetherStatistics/actions/runs/47550212782). Push-run logs were inspected for all four Windows/Ubuntu × Python 3.11/3.12 lanes: 173 tests passed per lane (692 test executions), two warnings per lane, and 5/5 targeted scientific mutations killed per lane. All five jobs succeeded including independent R, actual browser and native wheel installation. These results supersede the earlier local Chromium policy blocker and pending exact-candidate CI statements. The repair was integrated by regular merge [`7220be5`](https://github.com/SaridakisStamatisChristos/AetherStatistics/commit/7220be511dac2ea5aef63138ac1f7b1f615a3eb5) via [PR #1](https://github.com/SaridakisStamatisChristos/AetherStatistics/pull/1). Original archived evidence remains tied to its original SHA. The subsequent documentation checkpoint changes no runtime source or dependency versions. The existing 0.1.0 development-candidate designation remains; no strict v1.0 certification, tag or publication is asserted. Physical assistive-technology validation, soft-target performance work and residual exact acceptance assertions remain in the ledger.

The preceding table records the historical audit disposition; branch qualification is now observed, and distribution scope is resolved as documented in [license review](../docs/license-review.md#approved-distribution-scope--2026-12-05). Remaining exact test coverage is not waived by green CI.
