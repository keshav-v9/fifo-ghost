# Thin wrapper around CMake presets and the Python tooling.
# Usage: make [build|test|bench|format|format-check|tidy|py-install|py-test|clean] [PRESET=debug]

PRESET ?= debug
PYTHON ?= python3
CXX_SOURCES = $(shell git ls-files --cached --others --exclude-standard '*.cpp' '*.hpp')

.PHONY: all configure build test bench format format-check tidy py-install py-test clean

all: test

configure:
	cmake --preset $(PRESET)

build: configure
	cmake --build --preset $(PRESET)

test: build
	ctest --preset $(PRESET)

bench:
	$(MAKE) build PRESET=release
	./build/release/bench/fifo_ghost_bench

format:
	clang-format -i $(CXX_SOURCES)

format-check:
	clang-format --dry-run --Werror $(CXX_SOURCES)

# Uses the debug tree: sanitizer presets skip the benchmarks, so their
# compile_commands.json has no entries for bench/.
tidy:
	cmake --preset debug
	clang-tidy -p build/debug $(filter %.cpp,$(CXX_SOURCES))

py-install:
	$(PYTHON) -m pip install -e '.[dev]'

py-test:
	$(PYTHON) -m pytest

clean:
	rm -rf build
