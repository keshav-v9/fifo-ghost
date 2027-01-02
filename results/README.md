# results

What the tools measured, committed so that later runs can be compared with it.

## `msg_counts/`

One file for each sample day, written by `tools/itch_stats`:

```sh
bazel run //tools/itch_stats -- "$FIFO_GHOST_DATA_DIR/07302019.NASDAQ_ITCH50" "$PWD/results/msg_counts/2019-07-30.json"
```

`distinct_locates` leaves out 0, which is for messages about no stock. `backward_steps` counts the messages that are earlier than the one before them.

**How these files were made:** before there was a built Rattle compiler, from `itch_stats`'s source with its contracts removed, compiled as Rust. A count by type from a separate 10-line C program gave the same numbers, and the input's SHA-256 is the manifest's. The proved Rattle binary has since written the same file, byte for byte, for 2019-07-30. The other two days haven't been run again.

## `replay/`

Each day replayed through the reference book by `tools/replay_book`, with the run-time checks on:

```sh
bazel run //tools/replay_book -- "$FIFO_GHOST_DATA_DIR/07302019.NASDAQ_ITCH50" "$PWD/results/replay/2019-07-30.csv" AAPL SPY
```

| Day | Messages | Most live orders | Most price levels | Refused messages | Orders that wrongly cross |
|---|---|---|---|---|---|
| 2019-07-30 | 282,229,684 | 1,964,977 at 15:57:43 | 805,782 at 15:57:59 | 0 | 0 |
| 2019-01-30 | 368,366,634 | 1,742,866 at 15:57:46 | 707,130 at 15:57:46 | 0 | 0 |
| 2020-01-30 | 423,285,709 | 1,925,638 at 15:57:45 | 782,863 at 15:55:44 | 0 | 0 |

Every book is empty at the end of its day. "Levels" counts prices with orders, over all stocks and both sides.

The CSV files have the best prices of AAPL and SPY at every half hour from 04:30 to 20:00, as they are before the first message at or after that time.

**How they were checked:** a separate C program that shares no code with the engine keeps its own book from the same bytes, and wrote the same three CSV files. No outside source of these quotes was found, so they have not been compared with one.

**Speed:** the tool prints messages per second, and got about 2 million here. That is on a shared cloud machine, with the checks on and the input piped from `zcat`, so it is not a benchmark.
