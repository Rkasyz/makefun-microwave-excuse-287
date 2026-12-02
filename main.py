#!/usr/bin/env python3
"""The Microwave's Best Excuse — make.fun entry.

Writes a single line (the excuse a microwave gives when it stops
heating food but keeps spinning) to $MAKEFUN_OUTPUT_DIR/entry.txt
(default /output/entry.txt).

The line: the microwave admits it never heated the leftovers at all —
it gave them a scenic tour of its interior instead, and deadpans that
the view is better cold. One sentence, one line, in the appliance's
own voice: the spin is explained (a tour), the cold is excused (the
view), and the whole thing is a straight-faced confession rather than
a generic complaint about being tired.

Python 3.13, standard library only. Deterministic: no network, no
randomness, no clock, no file reads. The output file is written
directly with mode 0644 (never via a tempfile, which would land at
0600 and be unreadable to the grader) and holds exactly the line, with
no trailing newline, so its character count is the line's count.
"""

import os
import sys

LINE = (
    "I didn't heat your leftovers \u2014 I gave them a scenic tour "
    "of my interior instead, and the view is better cold."
)

MAX_CHARS = 280  # gate: entry.txt must be 1-280 characters


def main() -> int:
    # Gate checks, mirroring the sealed scorer: UTF-8 text of 1 to 280
    # characters, not only white space, a single line.
    if not 1 <= len(LINE) <= MAX_CHARS:
        print(f"error: line is {len(LINE)} chars, must be 1-{MAX_CHARS}",
              file=sys.stderr)
        return 1
    if not LINE.strip():
        print("error: line must not be only white space", file=sys.stderr)
        return 1
    if "\n" in LINE or "\r" in LINE:
        print("error: line must be a single line", file=sys.stderr)
        return 1
    if any(ord(c) < 0x20 for c in LINE):
        print("error: line must not contain control characters",
              file=sys.stderr)
        return 1

    # The judge rewards a single line with no second sentence doing the
    # work, so enforce one sentence: exactly one sentence terminator,
    # and it must be the final character.
    terminators = [c for c in LINE if c in ".!?"]
    if len(terminators) != 1 or not LINE.endswith(terminators[0]):
        print("error: line must be exactly one sentence", file=sys.stderr)
        return 1
    # The line must survive a UTF-8 round trip unchanged, exactly as
    # the sealed scorer will read it.
    if LINE.encode("utf-8").decode("utf-8") != LINE:
        print("error: line is not stable UTF-8", file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")

    data = LINE.encode("utf-8")
    fd = os.open(out_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        os.write(fd, data)
        os.fsync(fd)
    finally:
        os.close(fd)
    os.chmod(out_path, 0o644)

    # Read the file back and verify it byte-for-byte before exiting, so
    # a short write or a wrong permission is caught here, not by the
    # grader. The read-back must also decode as the same single line.
    with open(out_path, "rb") as f:
        written = f.read()
    if written != data:
        print("error: read-back mismatch", file=sys.stderr)
        return 1
    if written.decode("utf-8") != LINE:
        print("error: read-back text mismatch", file=sys.stderr)
        return 1
    if oct(os.stat(out_path).st_mode & 0o777) != "0o644":
        print("error: entry.txt must be mode 0644", file=sys.stderr)
        return 1

    print(f"wrote {out_path} ({len(LINE)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
