# Edge cases in real ITCH data

What the sample days do that a reader of the specification might not expect, and how the engine handles it. Offsets are bytes into the day's decompressed file.

`tools/replay_book` replays a day with the run-time checks on, and fails if anything breaks a rule below. [`results/README.md`](../results/README.md) has its results: **no message is refused, and no order wrongly crosses a book, on any of the three sample days.**

## A halted stock's book is crossed

While a stock is halted, paused or only quoted, orders arrive but nothing trades. So the best bid can be at or above the best ask until an auction matches them.

On 2019-07-30, the book was crossed after 417 new orders in market hours, and locked after 68. All were in such stocks.

- **Handling:** `BookBuilder` follows each stock's trading actions (`H`), and looks for orders that cross the book only in market hours and while the state is `T`.
- **Test:** `allows_a_crossed_book_while_nothing_trades`

## The halt ends before the auction's fills arrive

When an auction ends a pause, Nasdaq sends the cross (`Q`) and then the trading action that says the stock trades again. Only after that come the executions that empty the crossed part of the book. So the book is crossed for a moment while the stock already trades.

SES did this on 2019-07-30 after a volatility pause (`LUDP`), at 11:11:36:

| Offset | Time | Message |
|---|---|---|
| 3067228547 | 40296.761288980 s | `Q`, cross type `H` |
| 3067228589 | 40296.761288980 s | `H`, state `T` |
| 3067228704 | 40296.761728623 s | `C`, the first of at least 20 fills at $5.16, each marked as not printable |

After the first fill, the best bid was still $5.59 and the best ask $5.00.

Other stocks' messages and even new orders in the same stock can arrive between the fills. On 2020-01-30 that happened five times within 1.3 ms of the `H`, and the book was still crossed after the new order:

| Offset | Time | Stock |
|---|---|---|
| 1543882236 | 09:52:29.890473929 | DTSS |
| 1759735577 | 09:57:53.588555122 | DTSS |
| 2243791492 | 10:10:52.950625576 | RKDA |
| 4199909951 | 11:08:16.569166696 | BDTX |
| 8230907544 | 13:54:06.150088977 | ANPC |

None of the five orders reached the other side's best price itself.

- **Handling:** a crossed book is not an error by itself. A new order (`A`, `F`, `U`) is, if its own price reaches the other side's best while the stock trades.
- **Test:** `allows_an_auctions_fills_to_uncross_a_book`

## An execution's price isn't the order's

A `C` trades a displayed order at another price, as the fills above do. There are 135,573 on 2019-07-30. Those marked `N` are also in the volume of a cross, so counting both would double it.

- **Handling:** the order is found by its number, and the price of the `C` changes nothing in the book.
- **Test:** `applies_each_message`

## The file has no end marker

Nasdaq's BinaryFILE format ends a session with an empty frame, and says that a file without one is incomplete. None of the sample days has one. Their last system event is still `C`, the end of messages.

- **Handling:** the parser reports it as `has_end_marker`, and it isn't an error.
- **Test:** `calls_the_method_for_each_type` parses a stream without one, and `stops_at_the_end_of_the_session` one with it.
