"""Hand the finished front page to the harness as the entry image.

The page itself is already drawn and stored at assets/entry.png: one
1024 by 1024 newspaper front page covering Saturday 28 November 2026
in forty one stories that were checked against live sources. Three big
drawn stories lead the page, ten smaller drawn stories follow, and
twenty eight short briefs fill the bottom half next to a dotted world
map. This script does not draw anything and does not touch the network;
it only carries that finished file into the folder the harness reads,
proving along the way that the file is a real PNG of the right size and
that the copy is byte for byte identical to the original.
"""

import hashlib
import os
import struct
import sys
from pathlib import Path

WANT_WIDTH = 1024
WANT_HEIGHT = 1024
SIZE_LIMIT = 1024 * 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
# The md5 of the v4b front page this program must deliver. If the file in
# assets ever gets swapped for another version by mistake, the run stops
# here instead of silently submitting the wrong image.
EXPECTED_MD5 = "734768cb36ae2201ac685accabd902d9"
PNG_TRAILER = b"\x00\x00\x00\x00IEND\xaeB`\x82"


def read_png_size(path):
    """Return (width, height) from a PNG header, or None if it is not a PNG."""
    with path.open("rb") as stream:
        head = stream.read(33)
    if len(head) < 33 or head[:8] != PNG_SIGNATURE:
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def file_md5(path):
    """Hex md5 of a whole file, read in blocks."""
    digest = hashlib.md5()
    with path.open("rb") as stream:
        while True:
            chunk = stream.read(65536)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def abort(message):
    print("main.py: " + message, file=sys.stderr)
    return 1


def file_ends_with_iend(path):
    """True when the last 12 bytes are a complete IEND chunk."""
    with path.open("rb") as stream:
        stream.seek(-12, 2)
        return stream.read(12) == PNG_TRAILER


def main():
    here = Path(__file__).resolve().parent
    original = here / "assets" / "entry.png"
    if not original.is_file():
        return abort("assets/entry.png is missing")
    if original.stat().st_size > SIZE_LIMIT:
        return abort("assets/entry.png is bigger than 1 MiB")
    if read_png_size(original) != (WANT_WIDTH, WANT_HEIGHT):
        return abort("assets/entry.png is not a 1024x1024 PNG")
    if file_md5(original) != EXPECTED_MD5:
        return abort("assets/entry.png is not the v4b front page")
    if not file_ends_with_iend(original):
        return abort("assets/entry.png is truncated: no IEND chunk")

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    written = out_dir / "entry.png"
    data = original.read_bytes()
    written.write_bytes(data)

    if written.stat().st_size != original.stat().st_size:
        return abort("output entry.png has the wrong byte size")
    if read_png_size(written) != (WANT_WIDTH, WANT_HEIGHT):
        return abort("output entry.png is not a 1024x1024 PNG")
    if file_md5(written) != file_md5(original):
        return abort("output entry.png differs from assets/entry.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
