#!/usr/bin/env bash
set -euo pipefail
[[ $# == 2 && -s $1 && -s $2 && -f $1 && -f $2 && ! $1 -ef $2 ]] ||
  { echo "Provide separate, nonempty baseline and candidate output files" >&2; exit 2; }
if cmp -s -- "$1" "$2"; then
  echo "Byte-identical output"
else
  echo "Outputs differ or could not be read. Inspect scientific fields before approval." >&2
  exit 1
fi
