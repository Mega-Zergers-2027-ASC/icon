#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root"
pin=$(cat upstream/icon.lock)
[[ $pin =~ ^[0-9a-f]{40}$ ]] || { echo "Invalid ICON pin" >&2; exit 1; }
url=https://github.com/ASC-Competition/ASC26-icon.git
case ${1:-} in
  --check) check=true ;;
  '') check=false ;;
  *) echo "Usage: $0 [--check]" >&2; exit 2 ;;
esac
src=$root/.work/ASC26-icon
if [[ ! -d $src/.git ]]; then
  git init -q "$src"
  git -C "$src" remote add origin "$url"
fi
cd "$src"
[[ $(git remote get-url origin) == "$url" ]] || { echo "Unexpected upstream" >&2; exit 1; }
if ! git cat-file -e "$pin^{commit}" 2>/dev/null; then
  git fetch --filter=blob:none --depth=1 origin "$pin"
fi
# Build the expected tree in an isolated index so failed checks leave local edits alone.
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
build_index() (
  export GIT_INDEX_FILE=$tmp/index
  git read-tree "$pin"
  shopt -s nullglob
  for patch in "$root"/patches/*.patch; do
    [[ ${patch##*/} =~ ^[0-9]{4}-.+\.patch$ ]] || { echo "Use NNNN-description.patch" >&2; exit 1; }
    git apply --cached --whitespace=error "$patch"
  done
  if ! git diff --cached --quiet "$pin" -- . ':(exclude)icon-model/**'; then
    echo "Patches must only change icon-model/" >&2
    exit 1
  fi
  if ! "$check"; then git write-tree --missing-ok > "$tmp/tree"; fi
)
build_index
if "$check"; then
  echo "Patch series applies to $pin"
  exit 0
fi
git lfs install --local
if ! git rev-parse --verify --quiet HEAD >/dev/null; then
  GIT_LFS_SKIP_SMUDGE=1 git checkout --detach "$pin"
fi
[[ $(git rev-parse HEAD) == "$pin" ]] || { echo "Pin changed. Save your work and move $src aside." >&2; exit 1; }
if [[ $(git write-tree) != "$(cat "$tmp/tree")" ]]; then
  if ! git diff --quiet || ! git diff --cached --quiet; then
    echo "Preserve your edits and move $src aside before changing patches." >&2
    exit 1
  fi
  git diff --binary "$pin" "$(cat "$tmp/tree")" | git apply --index
fi
git diff --quiet --ignore-submodules=all || { echo "Unstaged source changes" >&2; exit 1; }
git submodule update --init --recursive --depth=1 --jobs=4
git lfs pull
git lfs fsck
echo "ICON checkout ready at $src"
