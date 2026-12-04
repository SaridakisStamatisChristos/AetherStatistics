#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
python_exe="${PYTHON_EXE:-python3}"
environment="${AETHERSTATS_ENV:-$root/.venv}"
wheelhouse=""
dev=0
while (($#)); do
  case "$1" in
    --wheelhouse) wheelhouse="$2"; shift 2 ;;
    --python) python_exe="$2"; shift 2 ;;
    --environment) environment="$2"; shift 2 ;;
    --dev) dev=1; shift ;;
    *) echo "Unknown installer option: $1" >&2; exit 2 ;;
  esac
done
"$python_exe" -c 'import sys; assert sys.version_info[:2] in ((3,11),(3,12)), "Python 3.11 or 3.12 required"'
if [[ ! -x "$environment/bin/python" ]]; then "$python_exe" -m venv "$environment"; fi
target="$environment/bin/python"
lock="$root/requirements.lock"
if ((dev)); then lock="$root/requirements-dev.lock"; fi
args=(-m pip install --only-binary=:all: --require-hashes -r "$lock")
if [[ -n "$wheelhouse" ]]; then args+=(--no-index --find-links "$wheelhouse"); fi
"$target" "${args[@]}"
if ((dev)); then
  "$target" -m pip install --no-deps --no-build-isolation -e "$root"
else
  wheel_location="${wheelhouse:-$root/dist}"
  shopt -s nullglob
  wheels=("$wheel_location"/aetherstatistics-*.whl)
  if ((${#wheels[@]} != 1)); then echo 'Expected one built AetherStatistics wheel; use --dev for source development.' >&2; exit 2; fi
  "$target" -m pip install --no-deps "${wheels[0]}"
fi
"$target" -m aetherstats doctor --json
printf 'Installed environment: %s. Projects are preserved.\n' "$environment"
