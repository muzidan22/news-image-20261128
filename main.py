"""Put the finished front page where the entry image belongs.

The page (assets/entry.png, 1024x1024) was rendered ahead of time: a
dated newspaper front page holding thirty seven checked stories from
Saturday 28 November 2026 — three big hero stories, ten smaller drawn
stories, a dotted world map and twenty four short briefs. The lead hero
is Taiwan voting yes in its nuclear referendum; the other heroes are
the blast beside a school in Kunar and the Coalition landslide that
ends twelve years of Labor rule in Victoria, while the Qatar Grand Prix
pole sits among the smaller stories. Running this program only copies
that one file into the output folder, so every run gives the same bytes.
It needs nothing beyond the standard library and it never touches the
network.
"""

import hashlib
import os
import shutil
import struct

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def _fingerprint(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _is_png(path):
    with open(path, "rb") as stream:
        return stream.read(len(PNG_SIGNATURE)) == PNG_SIGNATURE


def _dimensions(path):
    with open(path, "rb") as stream:
        header = stream.read(33)
    if len(header) < 33 or header[:8] != PNG_SIGNATURE:
        return None
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "assets", "entry.png")
    if not _is_png(source):
        raise SystemExit("assets/entry.png is not a PNG file")
    if os.path.getsize(source) > 1024 * 1024:
        raise SystemExit("assets/entry.png is larger than 1 MiB")
    if _dimensions(source) != (1024, 1024):
        raise SystemExit("assets/entry.png is not 1024x1024")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)
    # Make sure the copy is complete: same size, a valid PNG header, and
    # the same sha256 fingerprint as the file it came from.
    if os.path.getsize(target) != os.path.getsize(source):
        raise SystemExit("the copied entry.png has the wrong size")
    if not _is_png(target):
        raise SystemExit("the copied entry.png is not a PNG file")
    if _fingerprint(target) != _fingerprint(source):
        raise SystemExit("the copied entry.png does not match the source")


if __name__ == "__main__":
    main()
