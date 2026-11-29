"""Deliver the finished front page as the competition entry.

The front page is already drawn and kept at assets/entry.png. It is a
single 1024 by 1024 newspaper page that sums up Saturday 28 November
2026 in forty three stories checked against live sources for that day:
three large drawn stories at the top, ten smaller drawn stories below
them, and thirty short briefs along the bottom next to a dotted world
map. The two war minis in the middle row were drawn to look different
from each other on purpose — one is a drone swarm over Kyiv, the other
is a missile interception over Riyadh. A panel of six numbers sits
beside the large stories.

This program draws nothing and reaches no network. It only moves the
finished page into the folder the harness reads, and it refuses to run
if the file it finds is not the v6b page it expects, so a wrong file can
never slip through as the entry by accident.
"""

import hashlib
import os
import sys
from pathlib import Path

PAGE_WIDTH = 1024
PAGE_HEIGHT = 1024
BYTE_LIMIT = 1024 * 1024
# md5 of the v6b front page. The program stops if assets/entry.png does
# not hash to this value, which catches a stale or swapped file.
V6B_MD5 = "74438c2e881dae8088185a39535844dc"
# The 12 bytes of a complete IEND chunk. A PNG missing this tail is
# truncated, so the program checks for it before trusting the file.
PNG_TAIL = b"\x00\x00\x00\x00IEND\xaeB`\x82"


def ends_with_iend(path):
    """True when the file's last 12 bytes are a complete IEND chunk."""
    with path.open("rb") as handle:
        handle.seek(-12, 2)
        return handle.read(12) == PNG_TAIL


def png_dimensions(path):
    """Read (width, height) from a PNG header; None when not a PNG."""
    with path.open("rb") as handle:
        magic = handle.read(8)
        if magic != b"\x89PNG\r\n\x1a\n":
            return None
        handle.read(4)  # chunk length
        if handle.read(4) != b"IHDR":
            return None
        raw = handle.read(8)
    return int.from_bytes(raw[:4], "big"), int.from_bytes(raw[4:], "big")


def md5_of(path):
    """Hex md5 of a file, streamed in 64 KiB blocks."""
    total = hashlib.md5()
    with path.open("rb") as handle:
        while True:
            block = handle.read(65536)
            if not block:
                break
            total.update(block)
    return total.hexdigest()


def fail(reason):
    print("main.py: " + reason, file=sys.stderr)
    return 1


def run():
    root = Path(__file__).resolve().parent
    source = root / "assets" / "entry.png"
    if not source.is_file():
        return fail("assets/entry.png is missing")
    if source.stat().st_size > BYTE_LIMIT:
        return fail("assets/entry.png is larger than 1 MiB")
    if png_dimensions(source) != (PAGE_WIDTH, PAGE_HEIGHT):
        return fail("assets/entry.png is not a 1024x1024 PNG")
    if md5_of(source) != V6B_MD5:
        return fail("assets/entry.png is not the v6b front page")
    if not ends_with_iend(source):
        return fail("assets/entry.png is truncated: no IEND chunk")

    destination_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    destination_dir.mkdir(parents=True, exist_ok=True)
    target = destination_dir / "entry.png"
    target.write_bytes(source.read_bytes())

    if target.stat().st_size != source.stat().st_size:
        return fail("copied entry.png has the wrong size")
    if png_dimensions(target) != (PAGE_WIDTH, PAGE_HEIGHT):
        return fail("copied entry.png is not a 1024x1024 PNG")
    if md5_of(target) != V6B_MD5:
        return fail("copied entry.png is not the v6b front page")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
