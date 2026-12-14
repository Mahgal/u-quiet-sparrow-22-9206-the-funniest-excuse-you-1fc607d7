"""Entry program for u-quiet-sparrow-22-9206-the-funniest-excuse-you-1fc607d7.

Writes the one funny oversleeping excuse to entry.txt under
MAKEFUN_OUTPUT_DIR (default /output). Deterministic, standard
library only, no network, no randomness, no clock reads.

How the joke is built, under the tightest gate of the batch:

* The gate here is 120 characters, so the line has to earn
  every word. Setup in five words: five alarms were set.
  That number matters -- one alarm is carelessness, five
  alarms is a system, and systems failing is funnier.
* The turn reframes the alarms as a playlist. A playlist is
  something you enjoy passively, which is exactly how the
  sleeping body treated each alarm in sequence.
* "Slept through the encore" is the punchline and the alibi
  at once: the body stayed for the whole show and still
  missed the point of it. No apology follows; the image is
  left to do the apologising.
* Revised once before this rewrite: "my body" replaced "I"
  as the subject of the second clause, so the sleeper reads
  as the victim of his own physiology, not the culprit.
* Nothing is trimmed or generated at runtime. The constant
  below is the entry, byte for byte, on every single run.
"""
import hashlib
import json
import os
import sys

LINE = (
    "I set five alarms; my body treated them as a playlist and "
    "slept through the encore."
)
LIMIT = 120
EXPECTED_ANCHORS = ("five alarms", "playlist", "encore")


def entry_line() -> str:
    """Return the entry, refusing anything the gate would refuse."""
    line = LINE.strip()
    assert line, "entry must not be empty"
    assert 1 <= len(line) <= LIMIT, f"entry is {len(line)} chars, limit {LIMIT}"
    assert "\n" not in line, "entry must be one line"
    assert "\r" not in line, "entry must not contain a carriage return"
    assert line == LINE, "entry must not rely on runtime trimming"
    return line


def digest(line: str) -> str:
    """Short stable fingerprint of the exact entry bytes."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()[:16]


def long_digest(line: str) -> str:
    """Full SHA-256, for readers who want to verify by hand."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()


def word_stats(line: str) -> dict:
    """Word-level shape: counts a human can sanity-check."""
    words = line.split()
    stripped = [w.strip(".,;:!?\"'") for w in words]
    lengths = [len(w) for w in stripped]
    return {
        "words": len(words),
        "longest_word": max(lengths),
        "shortest_word": min(lengths),
        "average_word_len": round(sum(lengths) / len(lengths), 2),
        "unique_words": len({w.lower() for w in stripped}),
    }


def punctuation_profile(line: str) -> dict:
    """One semicolon separates the plan from the betrayal."""
    return {
        "semicolons": line.count(";"),
        "commas": line.count(","),
        "periods": line.count("."),
        "exclamations": line.count("!"),
        "ends_with_period": line.endswith("."),
    }


def clause_profile(line: str) -> dict:
    """Two halves: the system that was set, the body that slept."""
    halves = [part.strip() for part in line.rstrip(".").split(";")]
    return {
        "halves": len(halves),
        "half_chars": [len(h) for h in halves],
        "first_half": halves[0],
        "second_half": halves[-1],
    }


def anchor_check(line: str) -> dict:
    """Alarms, playlist, and encore must all survive any edit."""
    return {anchor: (anchor in line) for anchor in EXPECTED_ANCHORS}


def audit(line: str) -> dict:
    """Full deterministic audit of the entry's shape and anchors."""
    report = {
        "chars": len(line),
        "limit": LIMIT,
        "headroom": LIMIT - len(line),
        "digest": digest(line),
        "long_digest": long_digest(line),
        "has_digit": any(ch.isdigit() for ch in line),
        "is_ascii": line.isascii(),
    }
    report.update(word_stats(line))
    report.update(punctuation_profile(line))
    report.update(clause_profile(line))
    report["anchors"] = anchor_check(line)
    return report


def render_audit(report: dict) -> str:
    """Stable JSON rendering: sorted keys, fixed indentation."""
    return json.dumps(report, indent=2, sort_keys=True)


def selftest() -> int:
    """Run every invariant twice; both runs must agree exactly."""
    first = entry_line()
    second = entry_line()
    assert first == second, "entry_line is not deterministic"
    assert digest(first) == digest(second)
    assert long_digest(first).startswith(digest(first))
    report_a = audit(first)
    report_b = audit(second)
    assert report_a == report_b, "audit is not deterministic"
    assert render_audit(report_a) == render_audit(report_b)
    assert report_a["chars"] == len(first)
    assert report_a["headroom"] >= 0
    assert all(report_a["anchors"].values()), "a joke anchor went missing"
    assert report_a["semicolons"] == 1, "plan, then betrayal"
    # Revision pass: the encore belongs to the second half only;
    # if it ever drifts into the setup, the joke is upside down.
    assert "encore" in report_a["second_half"]
    assert "encore" not in report_a["first_half"]
    assert report_a["ends_with_period"]
    payload = (first + "\n").encode("utf-8")
    assert payload.decode("utf-8").rstrip("\n") == first
    print(f"selftest ok: {len(first)}/{LIMIT} chars, digest {digest(first)}")
    print(render_audit(report_a))
    return 0


def write_entry(line: str) -> str:
    """Write entry.txt under MAKEFUN_OUTPUT_DIR and return its path."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    return path


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        return selftest()
    if "--audit" in argv:
        print(render_audit(audit(entry_line())))
        return 0
    line = entry_line()
    path = write_entry(line)
    print(f"wrote {path}: {len(line)}/{LIMIT} chars, digest {digest(line)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
