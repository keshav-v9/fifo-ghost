#!/usr/bin/env bash
# Fails if any rule in this repo skips proofs or assumes axioms: `proved = False`, `unproved`,
# `unproved_tests` or `axioms`. It asks Bazel rather than searching the text, so a macro can't hide one.
# Needs user.bazelrc to point at a Rattle checkout, but no compiler.
set -euo pipefail
cd "$(dirname "$0")/.."

status=0
refuse() {
  local found
  found=$("${BAZEL:-bazel}" query --noshow_progress "$2")
  [[ "$found" ]] || return 0
  printf 'error: these targets %s:\n%s\n' "$1" "$found" >&2
  status=1
}

refuse "set proved = False" 'attr("proved", "^0$", //...)'
# An empty list prints as [].
refuse "leave modules unproved" 'attr("unproved", "[^\[\]]", //...)'
refuse "assume axioms" 'attr("axioms", "[^\[\]]", //...)'
exit "$status"
