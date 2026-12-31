#!/usr/bin/env bash
# Sets up the Rattle toolchain pinned in rattle.pin, and points user.bazelrc at it.
#
# Usage: scripts/setup_rattle.sh [--source-only] DIR
#   DIR            where to check out Rattle
#   --source-only  skip the compiler; enough for `bazel query` and `bazel build --nobuild`
set -euo pipefail

source_only=
if [[ "${1:-}" == --source-only ]]; then
  source_only=1
  shift
fi
[[ $# == 1 ]] || { echo "usage: $0 [--source-only] DIR" >&2; exit 2; }

mkdir -p "$1"
rattle=$(realpath "$1")
cd "$(dirname "$0")/.."
source ./rattle.pin

if [[ ! "$source_only" && ! "$RATTLE_SHA256" ]]; then
  echo "error: no prebuilt Rattle compiler is published yet: RATTLE_SHA256 in rattle.pin is empty." >&2
  echo "Nothing can be proved or tested without one. docs/ci.md says how to publish it." >&2
  exit 1
fi

if [[ -e user.bazelrc ]]; then
  echo "error: user.bazelrc already exists; move it away first" >&2
  exit 1
fi

git init --quiet "$rattle"
git -C "$rattle" fetch --quiet --depth 1 https://github.com/anthropics/rattle "$RATTLE_COMMIT"
git -C "$rattle" checkout --quiet --detach "$RATTLE_COMMIT"

if [[ ! "$source_only" ]]; then
  url=https://github.com/keshav-v9/fifo-ghost/releases/download/rattle-${RATTLE_COMMIT:0:12}/rattle
  mkdir -p "$rattle/rattle/build"
  curl --fail --silent --show-error --location --retry 3 --output "$rattle/rattle/build/rattle" "$url"
  echo "$RATTLE_SHA256  $rattle/rattle/build/rattle" | sha256sum --check
  chmod +x "$rattle/rattle/build/rattle"
fi

echo "common --override_module=rattle=$rattle/rattle" > user.bazelrc
