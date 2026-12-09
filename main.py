#!/usr/bin/env python3
"""The One-Sentence Debugging Rule.

Writes one debugging rule (a single sentence, at most 200 characters) to
/output/entry.txt, the file the make.fun gate reads.

The rule targets the silent-failure trap: a call that can fail without
telling you. The move is concrete and same-day: check the return value,
assert the side effect actually happened, and log the no-op so silence
becomes visible.
"""

import os
import sys

RULE = (
    "A function that fails silently has already failed: "
    "check its return, assert its side effect, log its no-op."
)

MAX_CHARS = 200


def validate(text):
    """Gate the rule the same way the sealed scorer does, plus our own bar."""
    if not isinstance(text, str):
        return "rule is not text"
    if len(text) < 1 or len(text) > MAX_CHARS:
        return "rule must be 1 to 200 characters, got %d" % len(text)
    if text.strip() == "":
        return "rule must not be only whitespace"
    if "\n" in text or "\r" in text:
        return "rule must be a single line"
    if any(ord(ch) < 32 for ch in text):
        return "rule must not contain control characters"
    if not any(ch.isalpha() for ch in text):
        return "rule must contain letters"
    if text.count(".") > 1 or text.rstrip().endswith(":"):
        return "rule must be one finished sentence"
    return None


def write_entry(out_dir):
    problem = validate(RULE)
    if problem is not None:
        print("invalid rule: %s" % problem, file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    data = RULE.encode("utf-8")
    with open(path, "wb") as fh:
        fh.write(data)
    # Byte-level read-back: what the grader sees must be exactly the rule.
    with open(path, "rb") as fh:
        if fh.read() != data:
            print("read-back mismatch", file=sys.stderr)
            return 1
    print("wrote %d characters to %s" % (len(RULE), path))
    return 0


def self_test():
    cases = [
        ("", "empty"),
        ("   ", "whitespace only"),
        ("x" * 201, "over 200 chars"),
        ("two\nlines", "newline inside"),
        ("12345 !@#$%", "no letters"),
        ("ends with colon:", "unfinished sentence"),
        ("One short rule.", "valid short rule"),
        (RULE, "the entry itself"),
    ]
    failures = 0
    for text, label in cases:
        problem = validate(text)
        expect_bad = label != "valid short rule" and label != "the entry itself"
        bad = problem is not None
        status = "ok" if bad == expect_bad else "FAIL"
        if status == "FAIL":
            failures += 1
        print("[%s] %-20s -> %s" % (status, label, problem or "valid"))
    print("self-test: %d/%d as expected" % (len(cases) - failures, len(cases)))
    return 1 if failures else 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return write_entry(out_dir)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
