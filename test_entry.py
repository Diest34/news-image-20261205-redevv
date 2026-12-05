#!/usr/bin/env python3
"""Local checks for the news-image-20261205 entry.

Runs main.py twice into scratch directories and checks the gate's
limits, determinism (both runs write identical bytes), and that the
date and every headline the front page carries are documented in
main.py. Run from the repository root:  python3 test_entry.py
"""
import hashlib
import os
import shutil
import struct
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENTRY = HERE / "entry.png"
MAIN = HERE / "main.py"

BYTE_LIMIT = 1_048_576
SIDE_LIMIT = 1024
PNG_SIG = b"\x89PNG\r\n\x1a\n"
JPEG_SIG = b"\xff\xd8\xff"

CHECKS = []


def check(name, ok):
    CHECKS.append((name, bool(ok)))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    return bool(ok)


def jpeg_dimensions(blob):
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
            h, w = struct.unpack(">HH", blob[pos + 5:pos + 9])
            return w, h
        if marker in (0xD9, 0xDA):
            return None
        pos += 2 + struct.unpack(">H", blob[pos + 2:pos + 4])[0]
    return None


def run_main(out_dir):
    env = dict(os.environ, MAKEFUN_OUTPUT_DIR=str(out_dir))
    return subprocess.run([sys.executable, str(MAIN)], env=env,
                          capture_output=True, text=True)


def main():
    blob = ENTRY.read_bytes() if ENTRY.exists() else b""
    check("entry.png exists", ENTRY.exists())
    check("entry.png is non-empty", len(blob) > 0)
    check(f"entry.png size {len(blob):,} <= 1 MiB", len(blob) <= BYTE_LIMIT)
    check("entry.png is a JPEG (first bytes ff d8 ff)",
          blob[:3] == JPEG_SIG)
    check("entry.png ends with JPEG EOI marker",
          blob.endswith(b"\xff\xd9"))
    dims = jpeg_dimensions(blob) if blob[:3] == JPEG_SIG else None
    check("dimensions readable from JPEG header", dims is not None)
    if dims:
        check(f"width {dims[0]} <= 1024", dims[0] <= SIDE_LIMIT)
        check(f"height {dims[1]} <= 1024", dims[1] <= SIDE_LIMIT)
        check(f"dimensions are 1024x1024", dims == (1024, 1024))
    else:
        check("width <= 1024 (no dims)", False)
        check("height <= 1024 (no dims)", False)
        check("dimensions are 1024x1024 (no dims)", False)

    outs = []
    for i in (1, 2):
        d = HERE / f".test-out-{i}"
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir()
        r = run_main(d)
        check(f"run {i} exits 0", r.returncode == 0)
        out = d / "entry.png"
        check(f"run {i} writes entry.png", out.exists())
        if out.exists():
            outs.append(out.read_bytes())
        shutil.rmtree(d, ignore_errors=True)
    if len(outs) == 2:
        check("two runs write identical bytes", outs[0] == outs[1])
        check("output bytes equal entry.png", outs[0] == blob)
        check("output sha256 matches entry.png",
              hashlib.sha256(outs[0]).hexdigest()
              == hashlib.sha256(blob).hexdigest())
    else:
        check("two runs write identical bytes (missing output)", False)
        check("output bytes equal entry.png (missing output)", False)
        check("output sha256 matches entry.png (missing output)", False)

    src = MAIN.read_text(encoding="utf-8")
    for text in ("Saturday 5 December 2026",
                 "Mystery plane drops leaflets over Havana",
                 "Hostages taken at Reko Diq mine",
                 "Russian strikes kill 25 in Kyiv",
                 "Papua unrest toll rises to 62",
                 "Blast kills five at nuclear centre",
                 "Hasan execution set for Saturday",
                 "RBI lifts repo rate to 6%"):
        check(f"main.py documents {text!r}", text in src)

    readme = (HERE / "README.md").read_text(encoding="utf-8") \
        if (HERE / "README.md").exists() else ""
    check("README exists and names the bounty",
          "news-image-20261205" in readme)
    check("README carries referral code y12bs3e6", "y12bs3e6" in readme)
    lic = (HERE / "LICENSE").read_text(encoding="utf-8") \
        if (HERE / "LICENSE").exists() else ""
    check("LICENSE exists and opens with SPDX MIT",
          lic.startswith("SPDX-License-Identifier: MIT"))
    owner = (HERE / ".makefun" / "owner.json").read_text(encoding="utf-8") \
        if (HERE / ".makefun" / "owner.json").exists() else ""
    check("owner.json names the @redevv wallet",
          "UYLCUHahBoWhzg24PBp2od9VfzLuJx2f8pqukcT1HrV" in owner)

    passed = sum(1 for _, ok in CHECKS if ok)
    print(f"\n{passed}/{len(CHECKS)} checks passed")
    return 0 if passed == len(CHECKS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
