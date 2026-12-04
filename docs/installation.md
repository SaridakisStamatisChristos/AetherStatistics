# Installation, offline use and recovery

The installers require an existing Python 3.11/3.12 and venv support. They never use sudo, alter global execution policy/PATH, or download external executables. `-Dev`/`--dev` installs editable source after the hashed development lock. Normal mode installs one built wheel plus the hashed runtime lock. Every subprocess failure returns nonzero. Repeated pip installation is idempotent and preserves projects.

For offline installation, prepare a wheelhouse with the same OS, CPU architecture and Python version: `python -m pip download --only-binary=:all: --require-hashes -r requirements.lock --dest PATH`, then copy `dist/aetherstatistics-0.1.0-py3-none-any.whl` there. Transfer the lock, installer and wheelhouse together. On the target use `-Wheelhouse PATH` or `--wheelhouse PATH`. There is no runtime dependency acquisition.

Paths with spaces and Unicode are supported; quote them. Environments may live outside the source checkout. Set `AETHERSTATS_ENV` for wrappers. The browser workspace defaults to `workspace`; choose a trusted directory through `serve --workspace PATH`. The server binds 127.0.0.1 only and fails explicitly on port conflict. Do not expose it through a public proxy.

Install FFmpeg/ffprobe independently if MP4 is needed. `doctor --json` reports their actual availability. No binary/codec license is inferred merely from invoking a user-installed executable; this project does not redistribute FFmpeg. Use a directory output for PNG frame sequences when the encoder is unavailable.

Back up with `project pack`; restore only into a new directory with `project unpack`. Verification checks content hashes, references and schema versions. Unknown future major versions cannot be overwritten. Before removing a stale `.writer.lock`, stop all project writers, preserve a backup, inspect the lock PID and verify the current manifest/history. A staged orphan object is not a committed result and must not be shown as successful.

Deleting the environment removes installed software, not user projects. Uninstall never automatically deletes workspace data. No automatic migration or damaged-file repair is attempted.
