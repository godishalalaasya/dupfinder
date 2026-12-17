"""Find duplicate files by content.

By default this program only reads files. With --delete it asks before
removing extra copies and always keeps the first file in each group.
"""

import argparse
import hashlib
import os
import sys
from pathlib import Path

# Read files in 64 KB pieces while hashing so memory use stays small.
CHUNK_SIZE = 65536


def list_files(folder: Path) -> list[Path]:
    """Return every regular file in folder and its subfolders."""
    files: list[Path] = []

    def report_error(error: OSError) -> None:
        # Report a folder we cannot open, then keep walking the rest.
        print(
            f"Warning: cannot open folder: {error.filename} ({error.strerror})",
            file=sys.stderr,
        )

    for root, dirs, names in os.walk(folder, onerror=report_error, followlinks=False):
        # Remove symlinked folders so we never leave the scanned folder.
        dirs[:] = [d for d in dirs if not os.path.islink(os.path.join(root, d))]
        for name in names:
            path = Path(root) / name
            # Skip symbolic links to files too; keep only real files.
            if not path.is_symlink():
                files.append(path)

    return files


def group_by_size(files: list[Path]) -> dict[int, list[Path]]:
    """Group files by size, keeping only sizes with two or more files."""
    by_size: dict[int, list[Path]] = {}
    for path in files:
        try:
            size = path.stat().st_size
        except OSError as error:
            print(f"Warning: cannot get size for {path}: {error}", file=sys.stderr)
            continue
        # setdefault gives the existing list, or starts a new one.
        by_size.setdefault(size, []).append(path)

    # Keep only groups that could contain duplicates.
    return {size: paths for size, paths in by_size.items() if len(paths) >= 2}


def sha256_file(path: Path) -> str | None:
    """Return the SHA-256 hex digest of a file, or None if unreadable."""
    digest = hashlib.sha256()
    try:
        with path.open("rb") as handle:
            # Read in fixed-size chunks so big files use little memory.
            while True:
                chunk = handle.read(CHUNK_SIZE)
                if not chunk:
                    break
                digest.update(chunk)
    except OSError as error:
        # Report the problem and let the caller skip this file.
        print(f"Warning: cannot read {path}: {error}", file=sys.stderr)
        return None
    return digest.hexdigest()


def group_by_hash(
    size_groups: dict[int, list[Path]],
) -> list[tuple[int, str, list[Path]]]:
    """Split each size group by SHA-256 hash and keep real duplicates."""
    groups: list[tuple[int, str, list[Path]]] = []
    for size, paths in size_groups.items():
        by_hash: dict[str, list[Path]] = {}
        for path in paths:
            digest = sha256_file(path)
            if digest is None:
                continue  # unreadable file was already reported
            by_hash.setdefault(digest, []).append(path)

        # Files with the same hash have identical contents.
        for digest, matching in by_hash.items():
            if len(matching) >= 2:
                groups.append((size, digest, matching))
    return groups


def delete_duplicates(groups: list[tuple[int, str, list[Path]]]) -> None:
    """Ask about each extra copy and delete only ones the user confirms."""
    for _size, _digest, paths in groups:
        keep = paths[0]
        print(f"Keeping: {keep}")

        for path in paths[1:]:
            try:
                answer = input(f"Delete {path}? [y/N/q] ").strip()
            except EOFError:
                print()
                return

            if answer == "q":
                return
            if answer != "y":
                continue  # Enter or any other answer skips this file

            # Check they are not two names for the same file on disk.
            try:
                if os.path.samefile(keep, path):
                    print(f"Skipping {path}: same file on disk as {keep}.")
                    continue
            except OSError as error:
                print(f"Skipping {path}: cannot compare files ({error}).")
                continue

            # Re-read both files right before deleting to confirm they match.
            keep_hash = sha256_file(keep)
            copy_hash = sha256_file(path)
            if keep_hash is None or copy_hash is None:
                print(f"Skipping {path}: could not read both files to verify.")
                continue
            if keep_hash != copy_hash:
                print(f"Skipping {path}: contents no longer match {keep}.")
                continue

            try:
                path.unlink()
                print(f"Deleted: {path}")
            except OSError as error:
                print(f"Could not delete {path}: {error}", file=sys.stderr)


def parse_args() -> argparse.Namespace:
    """Read the folder path and options from the command line."""
    parser = argparse.ArgumentParser(
        description="Find files with identical contents."
    )
    parser.add_argument("folder", type=Path, help="folder to scan")
    parser.add_argument(
        "--delete",
        action="store_true",
        help="ask before deleting extra copies (always keeps the first file)",
    )
    return parser.parse_args()


def main() -> int:
    """Check the folder, scan it, print duplicates, and return an exit code."""
    args = parse_args()
    folder = args.folder

    # Friendly error if the path is missing or is not a folder.
    if not folder.exists():
        print(f"Error: folder not found: {folder}", file=sys.stderr)
        return 1
    if not folder.is_dir():
        print(f"Error: not a folder: {folder}", file=sys.stderr)
        return 1

    size_groups = group_by_size(list_files(folder))
    duplicate_groups = group_by_hash(size_groups)

    if not duplicate_groups:
        print("No duplicate files found.")
        return 0

    if args.delete:
        delete_duplicates(duplicate_groups)
        return 0

    freed_space = 0
    for number, (size, _digest, paths) in enumerate(duplicate_groups, start=1):
        print(f"\nGroup {number} ({len(paths)} files, {size} bytes each)")
        for path in paths:
            print(f"  {path}")
        # All copies but one could be removed to free this much space.
        freed_space += (len(paths) - 1) * size

    print(f"\nDuplicate groups: {len(duplicate_groups)}")
    print(f"Space you could free: {freed_space} bytes")
    return 0


if __name__ == "__main__":
    # Use the return value as the program's exit code.
    raise SystemExit(main())
