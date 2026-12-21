# Thin wrapper around Bazel (Rattle engine) and the Python analysis tooling.
# Usage: make [build|dev|test|bench|format|py-install|py-test|clean]
# Needs user.bazelrc pointing at a Rattle checkout with a built compiler; see README.md.

BAZEL ?= bazel
PYTHON ?= python3
RT_SOURCES = $(shell git ls-files --cached --others --exclude-standard '*.rt' | xargs -r realpath)

.PHONY: all build dev test bench format py-install py-test clean

all: test

# A full build proves every crate, tests included, and fails on any open goal.
build:
	$(BAZEL) build //...

# Fast loop: compiles and lists open proof goals without a verdict.
dev:
	$(BAZEL) run //:fifo_ghost.dev

test:
	$(BAZEL) test //...

bench:
	$(BAZEL) run //bench:version_bench

# Rattle's formatter needs full paths.
format:
	test -n "$(RT_SOURCES)" && $(BAZEL) run @rattle//tools/format/cli:rattle_format -- $(RT_SOURCES)

py-install:
	$(PYTHON) -m pip install -e '.[dev]'

py-test:
	$(PYTHON) -m pytest

clean:
	$(BAZEL) clean
