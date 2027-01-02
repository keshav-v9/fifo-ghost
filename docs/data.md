# Market data

fifo-ghost replays Nasdaq TotalView-ITCH 5.0 sample days from Nasdaq's public server, <https://emi.nasdaq.com/ITCH/Nasdaq%20ITCH/>. [`data/manifest.yaml`](../data/manifest.yaml) lists the days, and [`scripts/fetch_itch.sh`](../scripts/fetch_itch.sh) downloads one at a time:

```sh
export FIFO_GHOST_DATA_DIR=/mnt/itch   # optional; the default is data/ in this repo
scripts/fetch_itch.sh 07302019         # the primary day
scripts/fetch_itch.sh 01302019
scripts/fetch_itch.sh 01302020
```

## Where it lives

The Rattle tools run only on x86-64 Linux, so run the script on that machine and keep the data directory there, on a local disk rather than a network share. The script needs `curl` and the usual GNU tools.

Never commit data. `.gitignore` covers everything in `data/` except the manifest, but not a `FIFO_GHOST_DATA_DIR` elsewhere inside the repo, so put that outside it.

## Disk space

Budget 15-20 GB for each day, 47 GB for all three:

| Date | `.gz` | Decompressed | Both |
|---|---|---|---|
| 2019-07-30 | 3.7 GB | 8.7 GB | 12.3 GB |
| 2019-01-30 | 4.8 GB | 11.2 GB | 16.0 GB |
| 2020-01-30 | 5.6 GB | 13.0 GB | 18.5 GB |

The script checks the free space before it downloads. Once a day is done you can delete its `.gz`; the script won't download it again while the decompressed file is there.

## The files' format

Each message follows a 2-byte big-endian length, which is Nasdaq's [BinaryFILE](https://m.nasdaqtrader.com/content/technicalSupport/specifications/dataproducts/binaryfile.pdf) format. That says that a length of 0 ends the session, and that a file without one is incomplete. The sample days have none, though they run to the last system event (`C`). So the parser accepts a file that ends after any whole message, and reports whether the marker was there.

`tools/itch_stats` counts a file's messages, and [`results/msg_counts/`](../results/README.md) has the counts of each day. `tools/replay_book` replays a file through the book, and [`edge_cases.md`](edge_cases.md) has what real days do that the specification doesn't lead you to expect.

## Why decompress once

The parser streams the raw file. gunzip is much slower than the parser should be, so decompressing on every run would hide the parser's speed, and a benchmark that includes gunzip measures gunzip. The script writes the raw file once and every tool and benchmark reads that. None of them should read the `.gz`.

## The days

| Date | Regime | Why |
|---|---|---|
| 2019-07-30 (primary) | calm | First day of an FOMC meeting, with no announcement. The S&P 500 fell 0.3% and the VIX closed at 13.9. |
| 2019-01-30 | volatile | FOMC statement at 14:00 ET, when the Fed said it would be patient on rates. The S&P 500 rose 1.55%. |
| 2020-01-30 | volatile | Coronavirus news. Stocks fell, then closed higher after WHO comments. |

The tags come from index moves and the VIX, not from the ITCH data. Check them against the spreads and realized volatility of the symbols you trade once the book replay works.

To add a day, copy an entry in the manifest, choose its regime, take `filename` and `compressed_bytes` from the server's listing, and leave the other three values `null`.

## What is verified

1. The download's size against `compressed_bytes`.
2. gzip's own checksum while decompressing.
3. The size and SHA-256 of both files against the manifest. The first download fills in the `null`s; commit them, so that every later download has to match.

Nasdaq's listing shows `.md5sum` files too, but the server answers 404 for them (checked on 2026-12-25), so nothing independent confirms the first download beyond its size and gzip's checksum.

The decompressed file gets its final name only after all of that, so a file without `.part` at the end is complete. An interrupted download leaves a `.part` file, and running the script again resumes it. For a finished day the script checks only the size; to check the contents, compare `sha256sum` with `uncompressed_sha256`.
