# tests

Rattle unit tests are `#[test]` functions inside each crate (see `src/tests.rt`) and run with `bazel test //...`. Scenario tests that span crates go in Bazel packages here. `tests/python/` holds the pytest suite for the analysis package.
