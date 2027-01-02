from collections.abc import Callable
from pathlib import Path

import pytest
from fifo_ghost_analysis import fixtures
from fifo_ghost_analysis.fixtures import ItchWriter

GOLDEN = Path(__file__).parent.parent / "fixtures"


@pytest.mark.parametrize("build", [fixtures.queue, fixtures.replace, fixtures.session])
def test_matches_the_engines_writer(build: Callable[[], bytes]) -> None:
    assert build() == (GOLDEN / f"{build.__name__}.itch").read_bytes()


def test_writes_these_bytes() -> None:
    writer = ItchWriter()
    writer.at(34_200_000_000_001)
    writer.delete(258)
    header = bytes([0, 19]) + b"D" + bytes([0, 1, 0, 0, 0x1F, 0x1A, 0xCE, 0xD9, 0xF0, 0x01])
    assert writer.to_bytes() == header + bytes([0, 0, 0, 0, 0, 0, 1, 2])


def test_writes_a_trading_action() -> None:
    writer = ItchWriter()
    writer.trading_action("P")
    assert writer.to_bytes() == bytes([0, 25]) + b"H" + bytes([0, 1] + [0] * 8) + b"TEST    P     "


def test_refuses_what_does_not_fit() -> None:
    writer = ItchWriter()
    with pytest.raises(ValueError, match="48 bits"):
        writer.at(1 << 48)
    with pytest.raises(ValueError, match="longer than 8"):
        writer.stock(1, "TOOLONGNAME")
