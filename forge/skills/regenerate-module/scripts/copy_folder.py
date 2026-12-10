#!/usr/bin/env python3
# Copy the complete contents of one folder into another, recursively.
#
# Usage: copy_folder.py [--mirror] <source> <destination>
#
# The destination folder is created if it does not exist. If it already
# exists, the source contents are merged into it and files with the same
# name are overwritten - the same semantics as `cp -r <source>/* <dest>/`
# on unix, but working identically on macOS, Linux and Windows.
#
# --mirror makes the destination an exact copy: whatever it holds and the
# source does not is deleted first, so nothing from an earlier copy is left
# behind. The source is checked before anything is deleted, and a source and
# destination that are the same folder, or one inside the other, are refused.
#
# Exits 0 on success, 1 on error (source missing or not a directory, a failed
# copy or delete, or overlapping folders with --mirror).
#
# Requires Python 3.8+ (shutil.copytree dirs_exist_ok).

import argparse
import shutil
import sys
from pathlib import Path


def prune(source: Path, destination: Path) -> None:
    """Delete what `destination` holds and `source` does not hold as the same kind of entry."""
    for entry in destination.iterdir():
        twin = source / entry.name
        if entry.is_symlink():
            # copytree writes real files and folders, so a link here is never its work, and
            # copying into a linked folder would write outside the destination.
            entry.unlink()
        elif entry.is_dir():
            if twin.is_dir():
                prune(twin, entry)
            else:
                shutil.rmtree(entry)
        elif not twin.is_file():
            entry.unlink()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Copy the complete contents of a folder to a destination folder."
    )
    parser.add_argument(
        "--mirror",
        action="store_true",
        help="delete from the destination whatever the source does not hold",
    )
    parser.add_argument("source", help="folder to copy from")
    parser.add_argument("destination", help="folder to copy into")
    args = parser.parse_args()

    source = Path(args.source)
    destination = Path(args.destination)

    if not source.exists():
        print(f"error: source does not exist: {source}", file=sys.stderr)
        return 1
    if not source.is_dir():
        print(f"error: source is not a directory: {source}", file=sys.stderr)
        return 1

    try:
        if args.mirror and destination.is_dir():
            src = source.resolve()
            dst = destination.resolve()
            if src == dst or src in dst.parents or dst in src.parents:
                print(
                    f"error: source and destination overlap: {source} and {destination}",
                    file=sys.stderr,
                )
                return 1
            prune(source, destination)
        shutil.copytree(source, destination, dirs_exist_ok=True)
    except OSError as exc:
        print(f"error: copy failed: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
