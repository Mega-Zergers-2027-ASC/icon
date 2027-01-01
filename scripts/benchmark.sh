#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
: "${MPI_RANKS:?Set MPI_RANKS}" "${OMP_NUM_THREADS:?Set OMP_NUM_THREADS}" "${COMPILER:?Set COMPILER}" "${BUILD_FLAGS?Set BUILD_FLAGS}"
mkdir -p .work/results
out=$(mktemp -d .work/results/run-XXXXXXXX)
echo "Recording run in $out"
{
  git rev-parse HEAD
  cat upstream/icon.lock
  date -u
  lscpu
  printf 'compiler=%s\nflags=%s\nranks=%s\nthreads=%s\n' "$COMPILER" "$BUILD_FLAGS" "$MPI_RANKS" "$OMP_NUM_THREADS"
  printf 'launcher=%q\n' "$@"
} > "$out/metadata"
TIMEFORMAT='wall_seconds=%3R'
{ time scripts/run.sh start "$@" > "$out/run.log" 2>&1; } 2> "$out/timing"
cat "$out/timing"
