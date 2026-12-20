# 👻 fifo-ghost

**How much do ordinary backtests overstate market-making profits?**

fifo-ghost rebuilds Nasdaq's full order book from raw TotalView-ITCH 5.0 messages in C++20, places a *ghost* order — a virtual market-maker quote — at its exact position in the real FIFO queue, and measures how much naive and Level-2 fill assumptions inflate backtested PnL, and why.

> 📈 *Headline figure (cumulative intraday PnL: Naive vs. L2 vs. Hazard-L2 vs. Queue-Exact) lands here — see #48.*

## What's inside (planned)

- **Zero-copy ITCH 5.0 parser** — `mmap` + template dispatch, no virtual calls
- **Cache-aware order book** — flat hash map, sorted price vectors, 32-bit pooled orders, verified against a `std::` oracle
- **Queue-aware simulator** with four fill models: naive touch, proportional L2, empirical cancel-hazard L2, and queue-exact (L3)
- **Avellaneda-Stoikov market maker** with latency-modeled cancels and an optional Order Flow Imbalance signal
- **Research outputs** — exact PnL decomposition, queue-position markout valuation, latency sweeps, a 2×2 OFI ablation, and multi-day regime checks
- **Tail-latency benchmarks** — p50 / p99 / p99.9 with `perf stat` counters for every optimization step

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
