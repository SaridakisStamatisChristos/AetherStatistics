# UCS-Pro R7 — takeover and acceptance checkpoint

Inherited exact revision: d73bc7b42ba78569a32b93de6e6385e08d6c2342.
Hosted qualification run: https://github.com/SaridakisStamatisChristos/AetherStatistics/actions/runs/47454233772 (all five jobs completed successfully). The earlier Windows browser failure is closed at that revision, not at every future revision.

Scope: A–F only. Existing BSD-3-Clause license, immutable data formats, locked dependencies, branch history and G–L handoff retained. Commit/push authorized; merge, tag and release are not authorized. The pre-release version remains 0.1.0.

Repair batch: F-012 through F-016 in decisions.md. Regression tests exercise actual SDK adapters and the actual spawned job monitor. The prior manifest refers to an earlier revision; the new CI collects an exact-revision manifest. This is a candidate, not qualified v1.0.

Qualification gates remaining:
- Observe full hosted qualification on this new source revision.
- Review platform-specific wheel license metadata, embedded notice texts and native library inventory using the new platform inventory artifacts.
- Reconcile each acceptance criterion of all 30 ledger entries against actual test/command/artifact evidence. No blanket promotion from a green workflow.
- Retain disclosed soft timing misses and obtain measured timing evidence for new source.
- Confirm installed-wheel browser and native installer on both OS families; original run observed but requalification required.
- Review explicit accessibility and remaining fault-injection boundaries. Do not equate palette/keyboard automation with independent assistive-technology certification.

Assumption: active branch is authorized development branch and Codex has finished previous push; update is non-force with expected-head lease. Runtime execution in takeover environment is blocked by DNS/network access to GitHub; use hosted CI as verification path. No fabricated local test results or hashes.

Second repair: run 47473979240 exposed a license metadata serialization defect after all 151 numerical/operational tests and 5/5 mutation checks passed on Ubuntu. The independent R lane passed. F-017 through F-022 record the follow-up fixes; full requalification is required, including schema drift and independent provider stream parity. The acceptance ledger remains conservative until observed evidence is reconciled.
