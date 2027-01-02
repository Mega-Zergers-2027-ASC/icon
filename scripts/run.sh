#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root/.work/ASC26-icon/icon-model"
name=ape_from_spinup
trial=${APE_TRIAL:-}
[[ -z $trial || $trial =~ ^[A-Za-z0-9][A-Za-z0-9_-]*$ ]] ||
  { echo "Invalid APE_TRIAL name" >&2; exit 2; }
experiments=experiments${trial:+/$trial}
dir=$experiments/$name
restart=${name}_restart_atm_19790701T000000Z.nc
case ${1:-} in
  prepare)
    shift
    if [[ $# == 1 && $1 == --openmpi ]]; then
      ranks=${MPI_RANKS:-}
      threads=${OMP_NUM_THREADS:-1}
      [[ $ranks =~ ^[1-9][0-9]*$ && $threads =~ ^[1-9][0-9]*$ ]] ||
        { echo "Set positive MPI_RANKS and OMP_NUM_THREADS" >&2; exit 2; }
      set -- jobs.ksh=/bin/bash "jobs.run.cpus_per_node=$((ranks * threads))" \
        "jobs.run.threads_per_task=$threads" \
        "MPI.command=mpirun --bind-to core --map-by slot:PE=$threads --report-bindings"
    elif (( $# )); then
      echo "Usage: $0 prepare [--openmpi]" >&2
      exit 2
    fi
    data=$(cd "${TESTCASE_DIR:-$root/.work/ASC26-icon/testcase}" && pwd)
    [[ -x bin/icon && -d $data/pool/data && -f $data/$name.date && -d $data/$restart ]] ||
      { echo "Missing ICON executable or test data" >&2; exit 1; }
    config=run/$name.config
    if [[ -n $trial ]]; then
      config=$experiments/$name.config
      mkdir -p "$experiments"
      set -- "EXPERIMENTS_SUBDIR=$experiments" "$@"
      if [[ -n ${APE_IO_RANKS:-} ]]; then
        if [[ ! $APE_IO_RANKS =~ ^(0|[1-9][0-9]*)$ ]] || (( APE_IO_RANKS >= ${ranks:-0} )); then
          echo "Use --openmpi and reserve fewer I/O ranks than MPI_RANKS" >&2
          exit 2
        fi
        set -- "$@" "namelists.NAMELIST_atm.parallel_nml.num_io_procs=$APE_IO_RANKS"
      fi
      if [[ -n ${APE_NPROMA+x} ]]; then
        [[ $APE_NPROMA =~ ^[1-9][0-9]*$ ]] ||
          { echo "Set APE_NPROMA to a positive integer" >&2; exit 2; }
        set -- "$@" "namelists.NAMELIST_atm.parallel_nml.nproma=$APE_NPROMA"
      fi
    elif [[ -n ${APE_STEPS:-}${APE_IO_RANKS:-}${APE_NPROMA+x} ]]; then
      echo "Use APE_TRIAL for local experiments" >&2
      exit 2
    fi
    [[ ! -e $dir && ! -e $config ]] || { echo "Existing case. Preserve it before preparing another." >&2; exit 1; }
    python3 - "$data" "$name" "$config" "${APE_STEPS:-}" <<'PY'
from datetime import datetime, timedelta
import pathlib, re, sys
data, name, config, steps = sys.argv[1:]
cfg = (pathlib.Path(data) / (name + ".config")).read_text()
settings = {"INPUT_ROOT": f"{data}/pool/data"}
if steps:
    if not steps.isdecimal() or not 1 <= int(steps) <= 89280:
        raise SystemExit("APE_STEPS must be between 1 and 89280")
    stop = datetime(1979, 7, 1) + timedelta(minutes=int(steps))
    # ICON anchors checkpoint events at the experiment start, before the restart.
    delta = stop - datetime(1979, 1, 1)
    interval = f"PT{delta // timedelta(minutes=1)}M" if delta.seconds else f"P{delta.days}D"
    settings.update(FINAL_DATE=stop.isoformat(), INTERVAL=interval)
for key, value in settings.items():
    cfg, count = re.subn(rf"(?m)^{key}[ \t]*=.*$", lambda _: f"{key} = {value}", cfg)
    if count != 1:
        raise SystemExit(f"Expected one {key}")
with open(config, "x") as out:
    out.write(cfg)
PY
    if [[ -n $trial ]]; then
      set -- -p run "$config" "$@"
    else
      set -- "$config" "$@"
    fi
    ./utils/mkexp/mkexp "$@"
    cp "$data/$name.date" "$dir/scripts/"
    mkdir -p "$dir/work"
    cp -R "$data/$restart" "$dir/work/"
    echo "Inspect $dir/scripts/$name.run before launch"
    ;;
  start)
    # mkexp removes a previous run directory for the same dates.
    if [[ -n $trial && -L $dir/scripts/$name.run.log ]]; then
      echo "This trial has already started. Use a fresh APE_TRIAL." >&2
      exit 1
    fi
    cd "$dir/scripts"
    shift
    exec "$@" "./$name.run"
    ;;
  *) echo "Usage: $0 prepare [--openmpi] | start [launcher ...]" >&2; exit 2 ;;
esac
