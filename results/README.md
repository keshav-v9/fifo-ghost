# results

What the tools measured, committed so that later runs can be compared with it.

## `msg_counts/`

One file for each sample day, written by `tools/itch_stats`:

```sh
bazel run //tools/itch_stats -- "$FIFO_GHOST_DATA_DIR/07302019.NASDAQ_ITCH50" "$PWD/results/msg_counts/2019-07-30.json"
```

`distinct_locates` leaves out 0, which is for messages about no stock. `backward_steps` counts the messages that are earlier than the one before them.

**How these files were made:** before there was a built Rattle compiler, from `itch_stats`'s source with its contracts removed, compiled as Rust. A count by type from a separate 10-line C program gave the same numbers, and the input's SHA-256 is the manifest's. The proved Rattle binary has since written the same file, byte for byte, for 2019-07-30. The other two days haven't been run again.
