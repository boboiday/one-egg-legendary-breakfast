#!/usr/bin/env python3
"""Deliver the breakfast picture for the make.fun image bounty.

The artwork travels inside this repository as entry.png. This program
moves that file to /output/entry.png and checks its fingerprint before
calling the job done, so a damaged copy can never slip through quietly.
Only the standard library is used here.
"""

import hashlib
import shutil
from pathlib import Path

EXPECTED_SHA256 = "eaaf179aae370ce854876bdcdaab3a0383f53074feb18c44f1f7d9a6259d4b2c"
SOURCE_NAME = "entry.png"
DESTINATION = Path("/output/entry.png")


def fingerprint(path):
    """Return the SHA-256 hex digest of the file at the given path."""
    hasher = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def main():
    source = Path(__file__).resolve().parent / SOURCE_NAME
    if not source.is_file():
        raise SystemExit(f"missing artwork beside this program: {source}")
    if source.stat().st_size > 1_048_576:
        raise SystemExit("artwork is over the one-mebibyte ceiling, refusing to ship it")
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, DESTINATION)
    got = fingerprint(DESTINATION)
    if got != EXPECTED_SHA256:
        DESTINATION.unlink(missing_ok=True)
        raise SystemExit(
            f"copied artwork failed its fingerprint check: {got}"
        )
    print(f"wrote {DESTINATION} ({DESTINATION.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
