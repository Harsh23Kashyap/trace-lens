"""Fetch bounded members from the authors' public ZIP without full archive download."""

from __future__ import annotations
import argparse
import hashlib
import io
import json
import re
import subprocess
import tempfile
import zipfile
from pathlib import Path

ARCHIVE_SIZE = 15_307_627_970
URL = "https://drive.usercontent.google.com/download?id=1LIALLWzi2dZsdDwu3ehNlj852LNBmeuJ&export=download&confirm=t"
ROOT = Path(__file__).resolve().parents[1]


class RangeReader(io.RawIOBase):
    def __init__(self, limit=64 * 1024 * 1024):
        self.position = 0
        self.transferred = 0
        self.limit = limit
        self.cache = []
        self.requests = []
        tail = ROOT / "source/results-zip-tail.bin"
        if tail.exists():
            data = tail.read_bytes()
            self.cache.append((ARCHIVE_SIZE - len(data), data))

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=0):
        self.position = (
            offset
            if whence == 0
            else self.position + offset
            if whence == 1
            else ARCHIVE_SIZE + offset
        )
        if self.position < 0 or self.position > ARCHIVE_SIZE:
            raise ValueError("Invalid archive offset")
        return self.position

    def read(self, n=-1):
        if n < 0:
            n = ARCHIVE_SIZE - self.position
        n = min(n, ARCHIVE_SIZE - self.position)
        if not n:
            return b""
        start, end = self.position, self.position + n - 1
        for cached_start, data in self.cache:
            if cached_start <= start and end < cached_start + len(data):
                self.position += n
                return data[start - cached_start : start - cached_start + n]
        if n > 16 * 1024 * 1024 or self.transferred + n > self.limit:
            raise ValueError(
                f"Acquisition budget exceeded: request {n}, total {self.transferred}"
            )
        with tempfile.TemporaryDirectory() as folder:
            headers, body = Path(folder) / "headers", Path(folder) / "body"
            subprocess.run(
                [
                    "curl",
                    "-4",
                    "--retry",
                    "2",
                    "--connect-timeout",
                    "10",
                    "--max-time",
                    "90",
                    "--max-filesize",
                    str(n),
                    "-fLs",
                    "--range",
                    f"{start}-{end}",
                    "-D",
                    str(headers),
                    URL,
                    "-o",
                    str(body),
                ],
                check=True,
            )
            response = headers.read_text()
            content_ranges = re.findall(
                r"(?im)^content-range:\s*bytes\s+(\d+)-(\d+)/(\d+)", response
            )
            if not content_ranges or tuple(map(int, content_ranges[-1])) != (
                start,
                end,
                ARCHIVE_SIZE,
            ):
                raise ValueError("Server did not honor exact range")
            data = body.read_bytes()
        if len(data) != n:
            raise ValueError("Short range response")
        self.cache.append((start, data))
        self.transferred += n
        self.requests.append(
            {
                "start": start,
                "end": end,
                "bytes": n,
                "sha256": hashlib.sha256(data).hexdigest(),
            }
        )
        self.position += n
        return data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--member", action="append", default=[])
    parser.add_argument("--selected", action="store_true")
    args = parser.parse_args()
    (ROOT / "source").mkdir(exist_ok=True)
    remote = RangeReader()
    frozen_members = {}
    frozen_hashes = {}
    if args.selected:
        args.member = [
            x["path"]
            for x in json.loads(
                (ROOT / "results/acquisition-selection.json").read_text()
            )
        ]
        frozen_members = {
            item["path"]: item
            for item in json.loads(
                (ROOT / "results/acquisition-selection.json").read_text()
            )
        }
        if (ROOT / "results/summary.json").exists():
            frozen_hashes = {
                item["path"]: item["sha256"]
                for item in json.loads((ROOT / "results/summary.json").read_text())[
                    "inputs"
                ]
            }
    with zipfile.ZipFile(remote) as archive:
        if not args.member:
            rows = [
                {
                    "path": v.filename,
                    "compressed": v.compress_size,
                    "bytes": v.file_size,
                    "crc32": f"{v.CRC:08x}",
                }
                for v in archive.infolist()
            ]
            (ROOT / "source/results-zip-inventory.json").write_text(
                json.dumps(rows, indent=2) + "\n"
            )
            print(
                json.dumps(
                    {
                        "members": len(rows),
                        "central_directory_bytes_fetched": remote.transferred,
                    }
                )
            )
        for name in args.member:
            info = archive.getinfo(name)
            if name in frozen_members:
                frozen = frozen_members[name]
                if (info.file_size, info.compress_size, f"{info.CRC:08x}") != (
                    frozen["bytes"],
                    frozen["compressed"],
                    frozen["crc32"],
                ):
                    raise ValueError("Archive member differs from frozen selection")
            if info.file_size > 128 * 1024 * 1024:
                raise ValueError("Member uncompressed size exceeds budget")
            destination = ROOT / "source/released" / name
            if (
                destination.resolve().is_relative_to(
                    (ROOT / "source/released").resolve()
                )
                is False
            ):
                raise ValueError("Unsafe archive member path")
            destination.parent.mkdir(parents=True, exist_ok=True)
            remote.seek(info.header_offset)
            remote.read(
                30
                + len(name.encode("utf-8"))
                + len(info.extra)
                + info.compress_size
                + 128
            )
            data = archive.read(
                info
            )  # zipfile checks member CRC without executing payloads
            if (
                name in frozen_hashes
                and hashlib.sha256(data).hexdigest() != frozen_hashes[name]
            ):
                raise ValueError("Acquired input differs from the recorded source hash")
            destination.write_bytes(data)
            print(
                json.dumps(
                    {
                        "member": name,
                        "bytes": len(data),
                        "sha256": hashlib.sha256(data).hexdigest(),
                    }
                )
            )
    log = ROOT / "source/range-requests.jsonl"
    with log.open("a") as output:
        for row in remote.requests:
            output.write(json.dumps(row) + "\n")


if __name__ == "__main__":
    main()
