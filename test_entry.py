"""Local gate for THE WORLD, 5 December 2026.

Checks the entry the way the bounty gate does, plus the facts the image
must carry: PNG/JPEG limits, 1024x1024, byte-identical double run, the
date and all seven headlines documented, a five-item ticker, and a
non-blank render with a dark ticker band.

Run: python3 test_entry.py
"""

import hashlib
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
MAIN = HERE / "main.py"

sys.path.insert(0, str(HERE))
import main as entry  # noqa: E402


def _run(out_dir):
    env = dict(os.environ)
    env["MAKEFUN_OUTPUT_DIR"] = str(out_dir)
    result = subprocess.run(
        [sys.executable, str(MAIN)], env=env,
        capture_output=True, text=True, timeout=120,
    )
    assert result.returncode == 0, f"main.py failed: {result.stderr}"
    return out_dir / "entry.png"


def _sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_determinism():
    first = _run(HERE / ".test-out-a")
    second = _run(HERE / ".test-out-b")
    assert _sha256(first) == _sha256(second), "two runs differ"
    return first


def test_gate(path):
    raw = path.read_bytes()
    assert raw[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    assert len(raw) <= 1_048_576, f"too big: {len(raw)} bytes"
    with Image.open(path) as img:
        assert img.size == (1024, 1024), f"wrong size: {img.size}"
        assert img.mode == "RGB"
        colors = img.getcolors(maxcolors=1_000_000)
        assert colors is not None and len(colors) > 50, "image looks blank"
        ticker = img.getpixel((512, 938))
        assert all(c < 60 for c in ticker), f"ticker band not dark: {ticker}"
        paper = img.getpixel((512, 1010))
        assert all(c > 220 for c in paper), f"footer area not paper: {paper}"


def test_facts_documented():
    assert entry.DATE_STR == "SATURDAY, 5 DECEMBER 2026"
    assert len(entry.HEADLINES) == 7, "need seven headlines"
    for headline in entry.HEADLINES:
        assert headline == headline.upper(), f"headline not caps: {headline}"
        assert len(headline) >= 20, f"headline too short: {headline}"
    assert len(entry.TICKER_ITEMS) == 5, "ticker needs five items"
    for item in entry.TICKER_ITEMS:
        assert len(item) >= 20, f"ticker item too short: {item}"
    assert "HAVANA" in entry.HEADLINES[0]
    assert "REKO DIQ" in entry.HEADLINES[1]
    assert "KYIV" in entry.HEADLINES[2]
    assert "62" in entry.HEADLINES[3]
    assert "SAROV" in entry.HEADLINES[4] or "NUCLEAR" in entry.HEADLINES[4]
    assert "FORT HOOD" in entry.HEADLINES[5]
    assert "6%" in entry.HEADLINES[6]


def test_repo_copy_matches(path):
    local = HERE / "entry.png"
    assert local.exists(), "repo entry.png missing"
    assert _sha256(local) == _sha256(path), "repo copy differs from output"


CHECKS = [
    ("determinism: two runs byte-identical", test_determinism),
    ("gate: PNG, <=1 MiB, 1024x1024, non-blank, dark ticker", None),
    ("facts: date, 7 headlines, 5 ticker items", test_facts_documented),
    ("repo copy matches output", None),
]


def main():
    passed = 0
    rendered = test_determinism()
    passed += 1
    print("PASS determinism: two runs byte-identical")
    test_gate(rendered)
    passed += 1
    print("PASS gate: PNG, <=1 MiB, 1024x1024, non-blank, dark ticker")
    test_facts_documented()
    passed += 1
    print("PASS facts: date, 7 headlines, 5 ticker items")
    test_repo_copy_matches(rendered)
    passed += 1
    print("PASS repo copy matches output")
    print(f"{passed}/4 checks passed")


if __name__ == "__main__":
    main()
