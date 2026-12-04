# Architecture and invariants

The dependency direction is contracts/canonical/errors → storage/data/RNG → numerical adapters → explicit registry → SDK → CLI, exchange and rendering → API and static UI. Importing the core never starts HTTP, a GUI or a renderer. Scientific work uses ordinary functions, explicit predictor lists and allowlisted generator/statistic enums.

Canonical semantic JSON uses UTF-8, sorted keys, compact separators and Python 3.11/3.12 shortest round-trip floats. Nonfinite tokens and duplicate object keys are rejected. Numerical undefined/infinite outputs are explicit states. Result semantic hashes exclude provenance timings and platform details, but retain counts, assumptions, input hashes, method version and unrounded values.

Projects contain a versioned project.json manifest and SHA-256-addressed objects. Tables retain typed schema, canonical CSV, a companion validity mask, original source hash and stable row IDs. Derivations create new snapshots. A project writer uses exclusive OS file creation plus optional expected revision, stages on the same filesystem, flushes and atomically replaces the manifest, retaining its predecessor. Interrupted locks require deliberate recovery; no process silently breaks a lock. Atomic rename is not a universal power-loss guarantee.

ZIP import validates paths, special members, hashes, case/Unicode collisions, declared shapes and expanded budgets before publication into a fresh directory. It never overwrites an existing project. Unsupported schema major versions are rejected without migration guesses. No pickle or arbitrary formulas are accepted.

The loopback service uses exact Host/Origin checks, a session token, same-origin assets and restrictive CSP. Imported labels render through textContent. Uploads and JSON are bounded before parsing. The threat model includes malicious data and hostile web pages making localhost requests; a same-user filesystem attacker is outside the boundary.

Scientific HTTP jobs use multiprocessing spawn, one active process, a bounded queue and cooperative cancellation. Workers write staged output; the parent validates and serializes publication. Cancellation and successful publication are ordered under the parent lock. Interrupted journals survive restart. Shutdown signals cancellation, then terminates a worker that does not stop. Immutable completed project results are preserved.

Per-replicate SeedSequence spawn keys contain fixed numeric stage IDs and uint32 replicate identity, independent of batches or worker scheduling. No global RNG is changed. Cross-platform floating outputs use tolerances rather than universal bitwise claims.

PlotSpec contains series, axes, interval semantics, annotations, provenance and figure dimensions. Browser SVG and Matplotlib consume those values; neither fits a model. Histograms carry explicit bin widths. Timeline frames reveal stored checkpoints or recompute scheduled core specifications; they never interpolate inference. Native sibling adapters and all G–L algorithms remain outside this build.
