"""Hand the v7 front page over to the make.fun harness.

The entry is the finished newspaper page stored at assets/entry.png:
one 1024 by 1024 page that sums up Saturday 28 November 2026 in
thirty seven stories, every one checked against a live source for that
day. Three large drawn stories lead, ten smaller drawn stories follow
— two of them, the Kyiv drone story and the Riyadh interception story,
were redrawn for this version so their pictures no longer look alike —
and twenty four short briefs fill the lower half beside a dotted world
map. A panel of five numbers sits next to the lead stories.

The program itself draws nothing and never touches the network. It
only copies the finished page into the output folder the harness
reads, after proving the file it found is really the v7 page and the
copy came out byte for byte identical.
"""

import hashlib
import os
import struct
import sys
from pathlib import Path

# The exact v7 page. If assets/entry.png hashes to anything else, the
# run stops rather than handing the harness the wrong version.
EXPECTED_HASH = "2164d5192032f2e858ca867ce6105fa6"
EXPECTED_SIZE = (1024, 1024)
MAX_BYTES = 1024 * 1024
SIGNATURE = b"\x89PNG\r\n\x1a\n"
# A complete PNG ends with these 12 bytes. Their absence means the
# file was cut short, so the run treats that as a broken entry.
TAIL = b"\x00\x00\x00\x00IEND\xaeB`\x82"


def read_size(handle):
    """Return (width, height) from the IHDR chunk of an open PNG."""
    head = handle.read(24)
    if len(head) < 24 or head[:8] != SIGNATURE:
        return None
    if head[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def digest(path):
    """Hex md5 of a file, read in 64 KiB pieces."""
    total = hashlib.md5()
    with path.open("rb") as handle:
        while True:
            piece = handle.read(65536)
            if not piece:
                break
            total.update(piece)
    return total.hexdigest()


def tail_is_iend(path):
    """True when the final 12 bytes of the file are an IEND chunk."""
    with path.open("rb") as handle:
        handle.seek(-12, 2)
        return handle.read(12) == TAIL


def stop(why):
    """Print the reason on stderr and report failure to the shell."""
    print("main.py: " + why, file=sys.stderr)
    return 1


def main():
    base = Path(__file__).resolve().parent
    original = base / "assets" / "entry.png"
    if not original.is_file():
        return stop("assets/entry.png is missing")
    if original.stat().st_size > MAX_BYTES:
        return stop("assets/entry.png is larger than 1 MiB")
    with original.open("rb") as handle:
        if read_size(handle) != EXPECTED_SIZE:
            return stop("assets/entry.png is not a 1024x1024 PNG")
    if digest(original) != EXPECTED_HASH:
        return stop("assets/entry.png is not the v7 front page")
    if not tail_is_iend(original):
        return stop("assets/entry.png is truncated: no IEND chunk")

    folder = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    folder.mkdir(parents=True, exist_ok=True)
    written = folder / "entry.png"
    written.write_bytes(original.read_bytes())

    if written.stat().st_size != original.stat().st_size:
        return stop("output entry.png has the wrong byte size")
    with written.open("rb") as handle:
        if read_size(handle) != EXPECTED_SIZE:
            return stop("output entry.png is not a 1024x1024 PNG")
    if digest(written) != EXPECTED_HASH:
        return stop("output entry.png differs from assets/entry.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
