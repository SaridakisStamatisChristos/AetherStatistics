#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
environment="${AETHERSTATS_ENV:-$root/.venv}"
if [[ ! -x "$environment/bin/python" ]]; then echo 'Environment missing. Run install.sh or set AETHERSTATS_ENV.' >&2; exit 2; fi
exec "$environment/bin/python" -m aetherstats "$@"
