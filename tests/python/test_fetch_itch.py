"""Runs scripts/fetch_itch.sh against a small local server."""

import gzip
import hashlib
import os
import re
import shutil
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[2] / "scripts" / "fetch_itch.sh"
NAME = "01302019.NASDAQ_ITCH50"
RAW = bytes(range(256)) * 4096
GZ = gzip.compress(RAW, mtime=0)

pytestmark = pytest.mark.skipif(sys.platform != "linux", reason="the script needs GNU tools")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class Repo:
    """A copy of the script with its own manifest, data directory and server."""

    def __init__(self, root: Path) -> None:
        self.files = {
            f"/{NAME}.gz": GZ,
            f"/{NAME}.gz.md5sum": f"MD5 ({NAME}.gz) = {hashlib.md5(GZ).hexdigest()}\r\n".encode(),
        }
        self.requests: list[tuple[str, str | None]] = []
        self.manifest = root / "data" / "manifest.yaml"
        self.manifest.parent.mkdir()
        self.write_manifest(len(GZ))
        self.script = root / "scripts" / SCRIPT.name
        self.script.parent.mkdir()
        shutil.copy(SCRIPT, self.script)
        self.data = root / "big disk"
        self.data.mkdir()
        self.url = ""

    def write_manifest(self, compressed_bytes: int) -> None:
        day = (
            "  - date: {date}\n    filename: {name}.gz\n    regime: calm\n"
            "    compressed_bytes: {size}\n    compressed_sha256: null\n"
            "    uncompressed_bytes: null\n    uncompressed_sha256: null\n"
        )
        self.manifest.write_text(
            "days:\n"
            + day.format(date="2019-07-30", name="other", size=1)
            + day.format(date="2019-01-30", name=NAME, size=compressed_bytes)
        )

    def fetch(self, date: str = "01302019") -> subprocess.CompletedProcess[str]:
        env = os.environ | {
            "FIFO_GHOST_DATA_DIR": str(self.data),
            "FIFO_GHOST_ITCH_URL": self.url,
            "no_proxy": "127.0.0.1",
        }
        return subprocess.run([self.script, date], env=env, capture_output=True, text=True)


@pytest.fixture
def repo(tmp_path: Path):
    repo = Repo(tmp_path)

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            byte_range = self.headers.get("Range")
            repo.requests.append((self.path, byte_range))
            body = repo.files.get(self.path)
            if body is None:
                self.send_error(404)
                return
            start = int(re.fullmatch(r"bytes=(\d+)-", byte_range)[1]) if byte_range else 0
            self.send_response(206 if byte_range else 200)
            if byte_range:
                self.send_header("Content-Range", f"bytes {start}-{len(body) - 1}/{len(body)}")
            self.send_header("Content-Length", str(len(body) - start))
            self.end_headers()
            self.wfile.write(body[start:])

        def log_message(self, *args: object) -> None:
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    repo.url = f"http://127.0.0.1:{server.server_port}"
    yield repo
    server.shutdown()
    server.server_close()


def test_downloads_records_and_then_does_nothing(repo: Repo) -> None:
    result = repo.fetch()
    assert result.returncode == 0, result.stderr
    assert (repo.data / NAME).read_bytes() == RAW

    other, day = repo.manifest.read_text().split("  - date: 2019-01-30\n")
    assert other.count("null") == 3
    assert f"    compressed_sha256: {sha256(GZ)}\n" in day
    assert f"    uncompressed_bytes: {len(RAW)}\n" in day
    assert f"    uncompressed_sha256: {sha256(RAW)}\n" in day

    repo.requests.clear()
    recorded = repo.manifest.read_text()
    (repo.data / f"{NAME}.gz").unlink()
    assert repo.fetch().returncode == 0
    assert repo.requests == []
    assert repo.manifest.read_text() == recorded


def test_resumes_an_interrupted_download(repo: Repo) -> None:
    (repo.data / f"{NAME}.gz.part").write_bytes(GZ[:100])
    result = repo.fetch()
    assert result.returncode == 0, result.stderr
    assert (f"/{NAME}.gz", "bytes=100-") in repo.requests
    assert (repo.data / NAME).read_bytes() == RAW


def test_rejects_a_bad_md5(repo: Repo) -> None:
    repo.files[f"/{NAME}.gz.md5sum"] = b"0" * 32
    result = repo.fetch()
    assert result.returncode == 1
    assert "Nasdaq says" in result.stderr
    assert not (repo.data / NAME).exists()
    assert not (repo.data / f"{NAME}.gz.part").exists()


def test_rejects_a_file_that_differs_from_the_manifest(repo: Repo) -> None:
    text = repo.manifest.read_text()
    wrong = f" compressed_sha256: {'0' * 64}"
    repo.manifest.write_text(text.replace(" compressed_sha256: null", wrong))
    result = repo.fetch()
    assert result.returncode == 1
    assert "delete it and run this again" in result.stderr
    assert not (repo.data / NAME).exists()


def test_records_nothing_for_a_corrupt_gzip(repo: Repo) -> None:
    corrupt = GZ[:-8] + bytes(8)  # a wrong CRC, with no MD5 to catch it first
    repo.files = {f"/{NAME}.gz": corrupt}
    before = repo.manifest.read_text()
    assert repo.fetch().returncode != 0
    assert repo.manifest.read_text() == before
    assert not (repo.data / NAME).exists()


def test_rejects_a_short_download(repo: Repo) -> None:
    repo.write_manifest(len(GZ) + 1)
    result = repo.fetch()
    assert result.returncode == 1
    assert "run this again to resume" in result.stderr


@pytest.mark.parametrize(("date", "code"), [("01312019", 1), ("2019-01-30", 2)])
def test_rejects_unknown_dates(repo: Repo, date: str, code: int) -> None:
    assert repo.fetch(date).returncode == code
    assert repo.requests == []
