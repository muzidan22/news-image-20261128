"""Copy the finished front page into the entry output folder.

The image itself (assets/entry.png, 1024x1024) was drawn beforehand: a
dated newspaper front page carrying thirty seven checked stories from
Saturday 28 November 2026 — three large hero stories, ten smaller drawn
stories, a dotted world map and twenty four short briefs. The lead hero
is Taiwan's nuclear referendum passing; the other heroes are the Kunar
school blast and the Coalition landslide ending twelve years of Labor
in Victoria, while the Qatar Grand Prix pole sits among the smaller
stories. Running this program only copies that single file, so
two runs always produce the same bytes. It uses only the standard
library and never touches the network.
"""

import hashlib
import os
import shutil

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


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "assets", "entry.png")
    if not _is_png(source):
        raise SystemExit("assets/entry.png is not a PNG file")
    if os.path.getsize(source) > 1024 * 1024:
        raise SystemExit("assets/entry.png is larger than 1 MiB")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)
    # Confirm the copy is whole: same size, a valid PNG header, and the
    # same sha256 fingerprint as the file it was copied from.
    if os.path.getsize(target) != os.path.getsize(source):
        raise SystemExit("the copied entry.png has the wrong size")
    if not _is_png(target):
        raise SystemExit("the copied entry.png is not a PNG file")
    if _fingerprint(target) != _fingerprint(source):
        raise SystemExit("the copied entry.png does not match the source")


if __name__ == "__main__":
    main()
