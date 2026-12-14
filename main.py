"""Entry program for u-quiet-sparrow-22-9206-the-funniest-excuse-you-1fc607d7.

Writes the one funny oversleeping excuse to entry.txt under
MAKEFUN_OUTPUT_DIR (default /output). Deterministic, standard
library only, no network.
"""
import hashlib
import os
import sys

# The excuse: five alarms treated as a playlist, encore and all.
# Short gate (120
# chars), so the line stays tight -- setup, turn, encore.
# Revised once: "my body" replaced "I" so the sleeper is the
# victim of his own physiology, not the culprit.
LINE = (
    "I set five alarms; my body treated them as a playlist and "
    "slept through the encore."
)
LIMIT = 120


def entry_line() -> str:
    line = LINE.strip()
    assert 1 <= len(line) <= LIMIT, f"entry is {len(line)} chars, limit {LIMIT}"
    assert "\n" not in line, "entry must be one line"
    return line


def digest(line: str) -> str:
    return hashlib.sha256(line.encode("utf-8")).hexdigest()[:16]


def audit(line: str) -> dict:
    """Small deterministic audit of the entry's shape."""
    words = line.split()
    return {
        "chars": len(line),
        "words": len(words),
        "longest_word": max(len(w.strip(".,;")) for w in words),
        "has_digit": any(ch.isdigit() for ch in line),
        "digest": digest(line),
    }


def main(argv: list[str]) -> int:
    line = entry_line()
    if "--selftest" in argv:
        again = entry_line()
        assert again == line and digest(again) == digest(line)
        report = audit(line)
        assert report["chars"] == len(line)
        print(f"selftest ok: {len(line)}/{LIMIT} chars, digest {digest(line)}")
        return 0
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(line + "\n")
    print(f"wrote {path}: {len(line)}/{LIMIT} chars, digest {digest(line)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
