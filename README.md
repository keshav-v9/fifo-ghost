# 👻 fifo-ghost

**How much do ordinary backtests overstate market-making profits?**

fifo-ghost rebuilds Nasdaq's full order book from raw TotalView-ITCH 5.0 messages in Rattle, places a *ghost* order — a virtual market-maker quote — at its exact position in the real FIFO queue, and measures how much naive and Level-2 fill assumptions inflate backtested PnL, and why.

> 📈 *Headline figure (cumulative intraday PnL: Naive vs. L2 vs. Hazard-L2 vs. Queue-Exact) lands here — see #48.*

## What's inside (planned)

- **ITCH 5.0 parser** — streams a day through one reusable buffer, with generic dispatch and no dynamic calls
- **Cache-aware order book** — flat hash map, sorted price vectors, 32-bit pooled orders, verified against a simple reference book
- **Queue-aware simulator** with four fill models: naive touch, proportional L2, empirical cancel-hazard L2, and queue-exact (L3)
- **Avellaneda-Stoikov market maker** with latency-modeled cancels and an optional Order Flow Imbalance signal
- **Research outputs** — exact PnL decomposition, queue-position markout valuation, latency sweeps, a 2×2 OFI ablation, and multi-day regime checks
- **Tail-latency benchmarks** — p50 / p99 / p99.9 with `perf stat` counters for every optimization step

## Building

The engine (parser, order book, simulator, fill models, benchmarks) is written in [Rattle](https://github.com/anthropics/rattle), a Rust-like language whose builds prove memory safety and any contracts down to the x86 executable. The analysis and charts are Python.

Requirements: x86-64 Linux with AVX2, 16 GiB of memory, [Bazelisk](https://bazel.build/install/bazelisk) as `bazel`, gcc, and Python 3.11+. Rattle has no package registry, so you need a local Rattle checkout with a built compiler:

```sh
git clone https://github.com/anthropics/rattle ~/rattle
(cd ~/rattle/antt && rustup target add x86_64-unknown-linux-musl)
(cd ~/rattle/rattle && ./bootstrap.sh)   # one-time, 4-6 h; writes build/rattle
cp user.bazelrc.example user.bazelrc    # then set the path to ~/rattle/rattle
```

Rattle's README asks for 32 GiB to bootstrap the compiler. The result is one static executable, so you can build it once on a bigger Linux machine and copy `rattle/build/rattle` over.

```sh
make build        # bazel build //...  proves every crate; fails on any open goal
make dev          # fast loop: compile and list open proof goals
make test         # bazel test //...   runs #[test] functions
make bench        # optimized (o3) benchmark binaries only
make format       # Rattle's formatter
make py-install py-test   # analysis env (polars, pandas, numpy, scipy, matplotlib)
```

CI runs the proving build, the tests, the formatter and the Python checks on every pull request; [docs/ci.md](docs/ci.md) describes it and the pinned toolchain in `rattle.pin`.

Correctness and speed are never measured in the same build: `make build`/`make test` prove and test, and benchmarks run only from `o3` binaries.

## Layout

| Path | Contents |
|---|---|
| `src/` | the `fifo_ghost` engine crate (`lib.rt` is its root; `#[test]`s sit beside the code) |
| `specs/`, `proofs/` | AnTT specifications and proofs for the crate (`.antt` files only) |
| `bench/` | benchmark binaries (`rattle_binary`, `o3 = True`) |
| `tools/` | command-line replayers, validators, fixture writers |
| `tests/` | cross-crate scenario tests; `tests/python/` holds pytest tests |
| `analysis/` | Python analysis package (`fifo_ghost_analysis`) |
| `scripts/` | data download and helper scripts |
| `data/` | `manifest.yaml`, the list of sample days; downloads land here too but are never committed ([docs/data.md](docs/data.md)) |
| `configs/` | experiment and strategy configs |
| `results/` | what the tools measured ([results/README.md](results/README.md)) |
| `docs/` | design notes, optimization report, write-up |

## Research question

How much do naive and Level-2-style fill models overstate the PnL of a market-making strategy relative to an exact, queue-aware simulation on order-level data; how does that gap depend on liquidity, latency, and market regime; and how much of the L2 gap can an empirical cancel-hazard model eliminate?

## Roadmap — ship by Jan 19, 2027

| Phase | Dates | Issues | Done when |
|---|---|---|---|
| 1 – Data & Parser | Dec 20–22 | #1–#8 | Message counts verified on the full primary day |
| 2 – Reference Book | Dec 23–25 | #9–#13 | Parser throughput measured; invariants pass a full day |
| 3 – Optimization & Tail Latency | Dec 26–29 | #14–#20 | `perf stat` table with L1d/LLC misses and p50/p99/p99.9 |
| 4 – Simulator Core | Dec 30–Jan 2 | #21–#26 | Queue-exact scenario tests all pass |
| 5 – Fill Models | Jan 3–5 | #27–#31 | Hazard curve fitted; all 4 fill models run the same strategy |
| 6 – Strategy & PnL | Jan 6–9 | #32–#36 | First headline cumulative PnL + decomposition chart |
| 7 – Experiment Grid | Jan 10–14 | #37–#44 | Grid complete; markout vs. queue-position plot |
| 8 – Write-up & Polish | Jan 15–19 | #45–#48 | Paper PDF, README, micro-replay |
| Stretch | only if ahead | #49–#50 | MoldUDP64 wire-to-quote latency |

**If behind schedule:** drop issues labeled `cut-if-behind` first (#19, #30, #43, #44, #46). The minimum shippable version is a verified parser + book with throughput, p99 latency and a `perf stat` table, plus a single-symbol (AAPL or SPY) naive-vs-queue-exact PnL chart.

Each issue lists prerequisites, a todo checklist, and a ready-to-use Codex / Claude Code prompt.
