# Local workbench guide

Create or select a project in the header. Gallery examples are explicitly synthetic and editable. Selecting one prepares its data/specification; Run analysis creates a new saved result.

For observations, choose Data, select a UTF-8 CSV and preview its proposed schema. Review stable ASCII IDs, labels, source names, types, units and categorical reference levels in the schema editor. Confirm schema acceptance, select delimiter/decimal/missing tokens, then import. Empty strings remain strings unless explicitly designated missing. The preview is bounded to 100 rows; complete import validates every row.

Choose a method, input column roles, group order, missing policy, confidence level and seed. Parameter controls come from the backend schema. Arrays/objects use JSON editors, with a complete-specification editor available for review. Assumptions are required declarations, not conclusions established by diagnostics. Invalid input stays visible as a field/code error.

Run/cancel operates on a spawned process. Counts and progress refer to actual completed work. Result cards and the full evidence drawer show raw estimates, interval kind, assumptions, exclusions and diagnostics. Changing the specification marks the previous result stale; it does not overwrite that result. The history selector opens immutable prior revisions. Unsaved specification drafts persist locally through browser reload.

Figure settings change plot presentation, not fitted statistics. Available views depend on the result; use regression fit for its response bands and residual/Q–Q/leverage views for diagnostics. A point linked to a row ID can be selected; the next explicit analysis run uses the selected IDs and records that choice. Clear row selection by choosing the snapshot again. Static exports can also download a figure/provenance ZIP containing the plot arrays and manifest.

Experiment playback reveals stored Monte Carlo checkpoints. It never samples during seeking. Choose a scheduled animation plan to prepare editable JSON frame specifications for parameter sweeps, CLT, posterior updating, permutation or synthetic regression. Rendering runs in a cancellable spawned job. Completed frames can be sought repeatedly from stored plot specifications. Scheduled plans export PNG sequences with provenance; stored convergence/permutation results also support optional MP4. Download the completed ZIP to retain frame hashes and manifests.

Use Pack project to transfer a verified archive. Open bundle validates into a fresh workspace project. Light/dark, visible focus, native labels, keyboard controls and reduced-motion styling are included. Automated smoke checks cover laptop widths; comprehensive assistive-technology/contrast qualification remains an explicit release check.

Figure controls also include axis labels, explicit ranges, linear/log scales, font size, legend visibility and a separate user annotation. They cannot replace computed series, diagnostics or source identity. Zero-baseline bars and sticks cannot use log y. While a scientific or animation job is being submitted or completed, conflicting project/experiment controls are disabled to prevent lost or misattributed results.
