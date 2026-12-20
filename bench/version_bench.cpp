#include <benchmark/benchmark.h>

#include "fifo_ghost/version.hpp"

namespace {

// Smoke benchmark: proves the benchmark target builds, links and runs.
void BM_Version(benchmark::State& state) {
  for (auto _ : state) {  // NOLINT(clang-analyzer-deadcode.DeadStores)
    benchmark::DoNotOptimize(fifo_ghost::version());
  }
}
BENCHMARK(BM_Version);

}  // namespace
