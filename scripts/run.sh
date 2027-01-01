#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root/.work/ASC26-icon/icon-model"
name=ape_from_spinup
dir=experiments/$name
restart=${name}_restart_atm_19790701T000000Z.nc
case ${1:-} in
  prepare)
    data=$(cd "${TESTCASE_DIR:-$root/.work/ASC26-icon/testcase}" && pwd)
    [[ -x bin/icon && -d $data/pool/data && -f $data/$name.date && -d $data/$restart ]] ||
      { echo "Missing ICON executable or test data" >&2; exit 1; }
    [[ ! -e $dir && ! -e run/$name.config ]] || { echo "Existing case. Preserve it before preparing another." >&2; exit 1; }
    python3 - "$data" "$name" <<'PY'
import pathlib, re, sys
data, name = sys.argv[1:]
cfg = (pathlib.Path(data) / (name + ".config")).read_text()
cfg, count = re.subn(r"(?m)^INPUT_ROOT[ \t]*=.*$", lambda _: f"INPUT_ROOT = {data}/pool/data", cfg)
if count != 1:
    raise SystemExit("Expected one INPUT_ROOT")
with open(f"run/{name}.config", "x") as out:
    out.write(cfg)
PY
    ./utils/mkexp/mkexp "run/$name.config"
    cp "$data/$name.date" "$dir/scripts/"
    mkdir -p "$dir/work"
    cp -R "$data/$restart" "$dir/work/"
    echo "Inspect $dir/scripts/$name.run before launch"
    ;;
  start)
    cd "$dir/scripts"
    shift
    exec "$@" "./$name.run"
    ;;
  *) echo "Usage: $0 prepare | start [launcher ...]" >&2; exit 2 ;;
esac
