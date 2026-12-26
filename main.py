#!/usr/bin/env python3
"""Moment of Silence — a one-line excuse for falling asleep in a meeting.

The entry is assembled from clause parts so the joke's timing is explicit:
a startled recovery, an apology, then the deadpan reframe of the nap as
respectful silence for the old budget. The assembled line is validated
against the competition gate before it is written out.
"""

import os
import stat
import sys

# The excuse, built clause by clause. The em dash in the first clause is
# the startle: the speaker surfaces mid-word, as if ending a prayer.
CLAUSES = [
    "Amen\u2014wait,",
    "sorry,",
    "I thought we were still doing that moment of silence",
    "for the old budget.",
]

MIN_CHARS = 1
MAX_CHARS = 160
OUTPUT_PATH = "/output/entry.txt"


def assemble(clauses):
    """Join clause parts into a single line with single spaces."""
    parts = [clause.strip() for clause in clauses]
    parts = [part for part in parts if part]
    return " ".join(parts)


def validate(text):
    """Check the gate: 1-160 chars, one line, no edge whitespace, UTF-8."""
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        raise ValueError(
            "entry must be %d-%d chars, got %d" % (MIN_CHARS, MAX_CHARS, len(text))
        )
    if "\n" in text or "\r" in text or "\t" in text:
        raise ValueError("entry must be a single line without tabs")
    if "  " in text:
        raise ValueError("entry must use single spaces between words")
    if text != text.strip():
        raise ValueError("entry must not have leading/trailing whitespace")
    # Round-trip through UTF-8 to prove the text encodes cleanly.
    if text.encode("utf-8").decode("utf-8") != text:
        raise ValueError("entry is not clean UTF-8")
    return text


def write_entry(text, path=OUTPUT_PATH):
    """Write the entry with no trailing newline and mode 0644."""
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    data = text.encode("utf-8")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        # os.write may accept only part of the buffer; loop until every
        # byte is out so a short write can never truncate the entry.
        view = memoryview(data)
        while view:
            written = os.write(fd, view)
            if written <= 0:
                raise OSError("short write to %s" % path)
            view = view[written:]
    finally:
        os.close(fd)
    # os.open's mode is masked by umask; set 0644 explicitly so the
    # scorer (a different uid) can always read the file.
    os.chmod(path, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    return path


def verify_written(text, path=OUTPUT_PATH):
    """Read the file back and prove it holds exactly the validated text."""
    with open(path, "rb") as handle:
        on_disk = handle.read()
    if on_disk != text.encode("utf-8"):
        raise ValueError("written entry does not match validated text")
    mode = stat.S_IMODE(os.stat(path).st_mode)
    if mode != 0o644:
        raise ValueError("entry mode must be 0644, got %04o" % mode)
    return len(on_disk)


def main():
    text = validate(assemble(CLAUSES))
    path = write_entry(text)
    byte_count = verify_written(text, path)
    print("wrote %d chars (%d bytes) to %s" % (len(text), byte_count, path))
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
