"""Entry program for the make.fun bounty news-image-20261205.

The bounty asks for one image summing up the world news of Saturday
5 December 2026. The image is stored in this repository as entry.png
(JPEG bytes under that name, which the bounty rules allow: the format
is told apart by its first bytes, not the name). It is a newspaper
front page, "THE WORLD", dated Saturday 5 December 2026, with seven
stories -- the lead plus six panels:

  1. Mystery plane drops leaflets over Havana (Cuba calls it a
     "flagrant violation"; a jet was scrambled)
  2. Hostages taken at Reko Diq mine (militants storm Barrick's
     copper-gold camp in Balochistan, Pakistan)
  3. Russian strikes kill 25 in Kyiv (German embassy damaged)
  4. Papua unrest toll rises to 62 (police, Indonesia)
  5. Blast kills five at nuclear centre (Sarov, Russia)
  6. Hasan execution set for Saturday (Fort Hood, first US Army
     execution in 65 years)
  7. RBI lifts repo rate to 6% (India's central bank)

plus a ticker: Bolton jailed for six months; Iran president open to
US talks; 23 migrants die off Tunisia; Madagascar warrant for
ex-president; AI principles unveiled.

This program copies that image to /output/entry.png. It needs no
network and reads nothing outside this repository, so the grader's
two runs write identical bytes.

Local run (MAKEFUN_OUTPUT_DIR stands in for /output outside the
grader's container):

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
    python3 test_entry.py

The gate limits -- a whole PNG or JPEG, at most 1 MiB, at most
1024 by 1024 pixels -- are checked here on the file actually
written, so a bad copy is removed instead of being left behind.
"""

import hashlib
import os
import struct
import sys
from pathlib import Path

BYTE_LIMIT = 1_048_576
SIDE_LIMIT = 1024

PNG_SIG = b"\x89PNG\r\n\x1a\n"
JPEG_SIG = b"\xff\xd8\xff"
JPEG_END = b"\xff\xd9"


def read_dimensions(blob: bytes) -> tuple[int, int] | None:
    """(width, height) read from PNG/JPEG headers, or None if unreadable."""
    if blob[:8] == PNG_SIG and len(blob) >= 24 and blob[12:16] == b"IHDR":
        return struct.unpack(">II", blob[16:24])
    if blob[:3] != JPEG_SIG:
        return None
    pos = 2
    while pos + 9 <= len(blob) and blob[pos] == 0xFF:
        marker = blob[pos + 1]
        if marker == 0xFF:
            pos += 1
            continue
        if marker == 0x01 or 0xD0 <= marker <= 0xD9:
            pos += 2
            continue
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", blob[pos + 5:pos + 9])
            return width, height
        if marker in (0xD9, 0xDA):
            return None
        seg_len = struct.unpack(">H", blob[pos + 2:pos + 4])[0]
        pos += 2 + seg_len
    return None


def ends_cleanly(blob: bytes) -> bool:
    """True when the file is whole: PNG ends with IEND, JPEG with EOI."""
    if blob[:8] == PNG_SIG:
        return blob[-12:] == b"\x00\x00\x00\x00IEND\xaeB`\x82"
    if blob[:3] == JPEG_SIG:
        return blob.rstrip(b"\x00").endswith(JPEG_END) or blob.endswith(JPEG_END)
    return False


def gate_problems(blob: bytes) -> list[str]:
    """Every gate limit the picture is past, as plain strings."""
    problems = []
    if len(blob) > BYTE_LIMIT:
        problems.append(f"picture cap: {len(blob):,} bytes (max {BYTE_LIMIT:,})")
    dims = read_dimensions(blob)
    if dims is None:
        problems.append("picture: neither a PNG nor a JPEG whose size can be read")
    else:
        w, h = dims
        if w > SIDE_LIMIT or h > SIDE_LIMIT:
            problems.append(
                f"picture cap: {w}x{h} pixels (max {SIDE_LIMIT}x{SIDE_LIMIT})")
    if not ends_cleanly(blob):
        problems.append("picture: file does not end cleanly (truncated?)")
    return problems


def main() -> int:
    here = Path(__file__).resolve().parent
    src = here / "entry.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out = out_dir / "entry.png"
    blob = src.read_bytes()
    problems = gate_problems(blob)
    out_dir.mkdir(parents=True, exist_ok=True)
    out.write_bytes(blob)
    written = out.read_bytes()
    if written != blob:
        out.unlink(missing_ok=True)
        print("main.py: copy mismatch, output removed", file=sys.stderr)
        return 1
    if problems:
        out.unlink(missing_ok=True)
        print("main.py: copied entry.png, but the gate refuses it:",
              file=sys.stderr)
        for p in problems:
            print(f"  {p}", file=sys.stderr)
        return 1
    dims = read_dimensions(blob)
    print(f"main.py: wrote {out} ({len(blob):,} bytes, "
          f"{dims[0]}x{dims[1]}, sha256 "
          f"{hashlib.sha256(blob).hexdigest()[:16]}...)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
