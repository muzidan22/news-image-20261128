"""Deliver the finished front page as the entry image.

The front page was drawn before this program runs and lives at
assets/entry.png: a 1024 by 1024 newspaper page that sums up Saturday
28 November 2026 in thirty seven checked stories, with three hero
stories, ten smaller drawn stories, a dotted world map and twenty four
short briefs. This program moves that one file into the output folder
the harness reads. It checks the file first, then copies it, then
checks the copy, so a run either produces an exact copy or fails loudly.
Nothing here needs the network or anything outside the standard library.
"""

from pathlib import Path
import hashlib
import os
import struct
import sys

EXPECTED_SIZE = (1024, 1024)
MAX_BYTES = 1024 * 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def read_header(source):
    with source.open("rb") as handle:
        head = handle.read(33)
    if len(head) < 33 or head[:8] != PNG_MAGIC:
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def sha256_of(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            block = handle.read(1 << 16)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def main():
    root = Path(__file__).resolve().parent
    source = root / "assets" / "entry.png"
    if not source.is_file():
        fail("assets/entry.png is missing")
    if read_header(source) != EXPECTED_SIZE:
        fail("assets/entry.png is not a 1024x1024 PNG")
    if source.stat().st_size > MAX_BYTES:
        fail("assets/entry.png is larger than 1 MiB")
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    target.write_bytes(source.read_bytes())
    if target.stat().st_size != source.stat().st_size:
        fail("the copied entry.png has the wrong size")
    if read_header(target) != EXPECTED_SIZE:
        fail("the copied entry.png is not a 1024x1024 PNG")
    if sha256_of(target) != sha256_of(source):
        fail("the copied entry.png does not match the source")


if __name__ == "__main__":
    main()
