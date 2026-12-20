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

## Roadmap

Work is tracked as issues grouped into weekly milestones (Week 1 – Data & Parser → Week 8 – Write-up & Polish, plus stretch goals). Each issue lists prerequisites, a todo checklist, and a ready-to-use Codex / Claude Code prompt.
