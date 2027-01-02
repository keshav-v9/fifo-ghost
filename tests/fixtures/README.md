# Golden fixtures

Three small ITCH 5.0 files with the books that they have to lead to. `src/fixtures.rt` builds them, and this writes them here:

```sh
bazel run //tools/write_fixture -- "$PWD/tests/fixtures"
```

`tests/python/test_fixtures.py` builds the same files with the Python writer and compares every byte, so a change to one writer alone fails there.

Each file ends with the empty frame that marks the end of a session, which Nasdaq's own sample days lack. An order is written `number × shares`, with the front of the queue first.

## `queue.itch`

252 bytes, 7 messages. One stock, `TEST` (locate 1), with a single bid level. Partial executions and cancels keep an order's place.

| After | Bids at 100.00 |
|---|---|
| The three adds (`A`, `A`, `F`) | 1 × 100, 2 × 200, 3 × 300 |
| `E` of 40 from order 1 | 1 × 60, 2 × 200, 3 × 300 |
| `X` of 50 from order 2 | 1 × 60, 2 × 150, 3 × 300 |
| `E` of 60 from order 1 (the end) | 2 × 150, 3 × 300 |

Nothing is offered.

## `replace.itch`

328 bytes, 9 messages. One stock, `TEST` (locate 1), with both sides. A replaced order goes to the back of its new level, even at the same price.

| After | Bids at 99.99 | Asks at 100.01 | Asks at 100.02 |
|---|---|---|---|
| The four adds | 1 × 100, 2 × 100 | 3 × 500 | 4 × 400 |
| `U` of 1 into 5, same price | 2 × 100, 5 × 100 | 3 × 500 | 4 × 400 |
| `U` of 4 into 6, 300 at 100.01 | 2 × 100, 5 × 100 | 3 × 500, 6 × 300 | none |
| `C` of 200 from order 3, traded at 100.00 | 2 × 100, 5 × 100 | 3 × 300, 6 × 300 | none |
| `D` of 2 (the end) | 5 × 100 | 3 × 300, 6 × 300 | none |

## `session.itch`

504 bytes, 17 messages. A whole day of `AAPL` (locate 1) and `SPY` (locate 2), with the system events `O`, `S`, `Q`, `M`, `E` and `C`. The opening cross, the closing cross and the trade against a hidden order don't change the displayed book.

| When | AAPL | SPY |
|---|---|---|
| Before the open | 10 × 100 bid at 200.00, 11 × 100 offered at 200.05 | 20 × 1000 bid at 300.00, 21 × 1000 offered at 300.01 |
| The end | 10 × 100 bid at 200.00 | 20 × 1000 bid at 300.00 |
