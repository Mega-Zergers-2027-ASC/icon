#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root/.work/ASC26-icon/icon-model"
wrapper=${ICON_WRAPPER:-$root/config/asc/gcc.sh}
[[ -x $wrapper ]] || { echo "Set ICON_WRAPPER to an executable CPU wrapper" >&2; exit 1; }
"$wrapper" "$@"
make -j "${JOBS:-4}"
test -x bin/icon
