"""Writes ITCH 5.0 files, so that a notebook or a test can build the exact stream it needs.

This is ``src/itch_writer.rt`` and ``src/fixtures.rt`` in Python. Keep them in step:
``tests/python/test_fixtures.py`` compares what both write.
"""

import struct

OPEN = 34_200_000_000_000
"""09:30:00, in nanoseconds since midnight."""

CLOSE = 57_600_000_000_000
"""16:00:00, in nanoseconds since midnight."""


class ItchWriter:
    """Appends framed messages to a buffer.

    Each message is about the stock that ``stock`` chose last and happens at the time that ``at``
    set last. Prices are integers with 4 implied decimals. What the engine never reads, such as
    tracking numbers, is 0.
    """

    def __init__(self) -> None:
        self._bytes = bytearray()
        self._stock_locate = 1
        self._symbol = b"TEST    "
        self._timestamp = 0

    def to_bytes(self) -> bytes:
        """The file so far."""
        return bytes(self._bytes)

    def at(self, timestamp: int) -> None:
        """Sets the time of later messages, in nanoseconds since midnight."""
        if not 0 <= timestamp < 1 << 48:
            raise ValueError(f"timestamp needs 48 bits: {timestamp}")
        self._timestamp = timestamp

    def stock(self, stock_locate: int, symbol: str) -> None:
        """Sets the stock of later messages."""
        encoded = symbol.encode("ascii")
        if len(encoded) > 8:
            raise ValueError(f"symbol is longer than 8 characters: {symbol}")
        self._stock_locate = stock_locate
        self._symbol = encoded.ljust(8)

    def system_event(self, event_code: str) -> None:
        """``S``. It is about no stock, so its locate is 0."""
        self._message("S", "c", event_code.encode(), stock_locate=0)

    def stock_directory(self, round_lot_size: int) -> None:
        """``R``, for an ordinary live stock on the Global Select market."""
        self._message(
            "R", "8s2sI9sIc", self._symbol, b"QN", round_lot_size, b"NCZ PNN1N", 0, b"N"
        )

    def trading_action(self, trading_state: str) -> None:
        """``H``, with no reason."""
        self._message("H", "8sc5s", self._symbol, trading_state.encode(), b" " * 5)

    def add(self, order_ref: int, side: str, shares: int, price: int) -> None:
        """``A``"""
        self._message("A", "QcI8sI", order_ref, side.encode(), shares, self._symbol, price)

    def add_mpid(
        self, order_ref: int, side: str, shares: int, price: int, attribution: str
    ) -> None:
        """``F``"""
        self._message(
            "F",
            "QcI8sI4s",
            order_ref,
            side.encode(),
            shares,
            self._symbol,
            price,
            attribution.encode("ascii").ljust(4),
        )

    def execute(self, order_ref: int, shares: int, match_number: int) -> None:
        """``E``"""
        self._message("E", "QIQ", order_ref, shares, match_number)

    def execute_with_price(
        self, order_ref: int, shares: int, match_number: int, price: int
    ) -> None:
        """``C``, printable"""
        self._message("C", "QIQcI", order_ref, shares, match_number, b"Y", price)

    def cancel(self, order_ref: int, shares: int) -> None:
        """``X``. ``shares`` is how many to remove."""
        self._message("X", "QI", order_ref, shares)

    def delete(self, order_ref: int) -> None:
        """``D``"""
        self._message("D", "Q", order_ref)

    def replace(
        self, original_order_ref: int, new_order_ref: int, shares: int, price: int
    ) -> None:
        """``U``"""
        self._message("U", "QQII", original_order_ref, new_order_ref, shares, price)

    def trade(self, shares: int, price: int, match_number: int) -> None:
        """``P``. Nasdaq sends order number 0 and side ``B``."""
        self._message("P", "QcI8sIQ", 0, b"B", shares, self._symbol, price, match_number)

    def cross_trade(self, shares: int, price: int, match_number: int, cross_type: str) -> None:
        """``Q``"""
        self._message(
            "Q", "Q8sIQc", shares, self._symbol, price, match_number, cross_type.encode()
        )

    def end_session(self) -> None:
        """The empty frame that ends a session."""
        self._bytes += b"\0\0"

    def _message(
        self, kind: str, layout: str, *fields: int | bytes, stock_locate: int | None = None
    ) -> None:
        locate = self._stock_locate if stock_locate is None else stock_locate
        # The tracking number is 0.
        header = struct.pack(">cHH", kind.encode(), locate, 0)
        # struct has no 48-bit integer.
        timestamp = struct.pack(">Q", self._timestamp)[2:]
        message = header + timestamp + struct.pack(">" + layout, *fields)
        self._bytes += struct.pack(">H", len(message)) + message


def queue() -> bytes:
    """One price level: what each message does to a queue."""
    writer = ItchWriter()
    writer.at(OPEN)
    writer.stock_directory(100)
    writer.add(1, "B", 100, 100_0000)
    writer.at(OPEN + 1)
    writer.add(2, "B", 200, 100_0000)
    writer.at(OPEN + 2)
    writer.add_mpid(3, "B", 300, 100_0000, "NITE")
    writer.at(OPEN + 3)
    writer.execute(1, 40, 1001)
    writer.at(OPEN + 4)
    writer.cancel(2, 50)
    writer.at(OPEN + 5)
    writer.execute(1, 60, 1002)
    writer.end_session()
    return writer.to_bytes()


def replace() -> bytes:
    """Both sides of a book: replaces, a delete, and an execution at another price."""
    writer = ItchWriter()
    writer.at(OPEN)
    writer.stock_directory(100)
    writer.add(1, "B", 100, 99_9900)
    writer.add(2, "B", 100, 99_9900)
    writer.add(3, "S", 500, 100_0100)
    writer.add(4, "S", 400, 100_0200)
    writer.at(OPEN + 1)
    writer.replace(1, 5, 100, 99_9900)
    writer.at(OPEN + 2)
    writer.replace(4, 6, 300, 100_0100)
    writer.at(OPEN + 3)
    writer.execute_with_price(3, 200, 1001, 100_0000)
    writer.at(OPEN + 4)
    writer.delete(2)
    writer.end_session()
    return writer.to_bytes()


def session() -> bytes:
    """A whole day of two stocks, with both auctions and a trade against a hidden order."""
    writer = ItchWriter()
    writer.at(11_000_000_000_000)
    writer.system_event("O")
    writer.stock(1, "AAPL")
    writer.stock_directory(100)
    writer.stock(2, "SPY")
    writer.stock_directory(100)
    writer.at(14_400_000_000_000)
    writer.system_event("S")

    writer.stock(1, "AAPL")
    writer.add(10, "B", 100, 200_0000)
    writer.add(11, "S", 100, 200_0500)
    writer.stock(2, "SPY")
    writer.add(20, "B", 1000, 300_0000)
    writer.add(21, "S", 1000, 300_0100)

    writer.at(OPEN)
    writer.system_event("Q")
    writer.stock(1, "AAPL")
    writer.cross_trade(5000, 200_0200, 1, "O")
    writer.at(OPEN + 1_000)
    writer.execute(11, 100, 2)
    writer.stock(2, "SPY")
    writer.trade(50, 300_0050, 3)

    writer.at(CLOSE)
    writer.system_event("M")
    writer.cross_trade(7000, 300_0000, 4, "C")
    writer.delete(21)
    writer.at(72_000_000_000_000)
    writer.system_event("E")
    writer.at(72_300_000_000_000)
    writer.system_event("C")
    writer.end_session()
    return writer.to_bytes()
