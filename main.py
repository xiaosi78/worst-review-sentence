#!/usr/bin/env python3
"""Write the worst sentence in a code review to a text file.

The entry for make.fun's "The Worst Sentence in a Code Review":
a single line, exactly 85 characters, written with no trailing
newline. The script verifies the file afterwards so the bytes on
disk are identical to the line in this source.
"""

import argparse
import hashlib
import sys
from pathlib import Path

LINE = 'I left 47 comments on this PR, and the only one you resolved was the typo in my name.'

DEFAULT_OUT = Path("/output/entry.txt")


def write_entry(out_path: Path) -> tuple[int, str]:
    """Write LINE (no trailing newline) and verify the result."""
    data = LINE.encode("utf-8")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(data)

    written = out_path.read_bytes()
    if written != data:
        raise SystemExit(
            f"verification failed: {out_path} does not match the review line "
            f"(wrote {len(data)} bytes, found {len(written)} bytes)"
        )
    return len(data), hashlib.sha256(data).hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Write the worst sentence in a code review to a file."
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT,
        help="destination file (default: /output/entry.txt)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="only verify an existing file against the review line, without writing",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="suppress the success messages; still exit non-zero on any failure",
    )
    args = parser.parse_args(argv)

    if args.check:
        data = LINE.encode("utf-8")
        try:
            existing = args.out.read_bytes()
        except FileNotFoundError:
            print(f"missing: {args.out} does not exist", file=sys.stderr)
            return 1
        if existing != data:
            print(
                f"mismatch: {args.out} is {len(existing)} bytes, "
                f"expected {len(data)} bytes",
                file=sys.stderr,
            )
            return 1
        if not args.quiet:
            print(f"ok: {args.out} matches ({len(data)} bytes, "
                  f"sha256 {hashlib.sha256(data).hexdigest()})")
        return 0

    size, digest = write_entry(args.out)
    if not args.quiet:
        print(f"wrote {size} bytes to {args.out}")
        print(f"sha256: {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
