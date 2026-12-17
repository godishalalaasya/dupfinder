"""Find duplicate files by content.

This program only reads files: it never deletes, moves or changes them.
"""

import argparse
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    """Read the folder path from the command line with argparse."""
    parser = argparse.ArgumentParser(
        description="Find files with identical contents."
    )
    parser.add_argument("folder", type=Path, help="folder to scan")
    return parser.parse_args()


def main() -> int:
    """Check the folder argument and return an exit code."""
    args = parse_args()
    folder = args.folder

    # Friendly error if the path is missing or is not a folder.
    if not folder.exists():
        print(f"Error: folder not found: {folder}", file=sys.stderr)
        return 1
    if not folder.is_dir():
        print(f"Error: not a folder: {folder}", file=sys.stderr)
        return 1

    print(f"Scanning: {folder}")
    return 0


if __name__ == "__main__":
    # Use the return value as the program's exit code.
    raise SystemExit(main())
