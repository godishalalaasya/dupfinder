"""Automatic checks for dupfinder.py using temporary folders."""

import io
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

import dupfinder


class DupfinderTest(unittest.TestCase):
    def setUp(self):
        # Each test gets its own temporary folder, cleaned up afterwards.
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.folder = Path(self._tmp.name)

    def write(self, relative_path: str, content: str = "") -> Path:
        """Create a file inside the temporary folder and return its path."""
        path = self.folder / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def duplicate_groups(self):
        """Run the same steps as main() and return the duplicate groups."""
        files = dupfinder.list_files(self.folder)
        size_groups = dupfinder.group_by_size(files)
        return dupfinder.group_by_hash(size_groups)

    def test_same_contents_different_names(self):
        first = self.write("notes.txt", "same content")
        second = self.write("copy.txt", "same content")

        groups = self.duplicate_groups()

        self.assertEqual(len(groups), 1)
        self.assertEqual(set(groups[0][2]), {first, second})

    def test_same_size_different_contents(self):
        self.write("cat.txt", "cat")
        self.write("dog.txt", "dog")

        self.assertEqual(self.duplicate_groups(), [])

    def test_empty_files_are_duplicates(self):
        first = self.write("empty1.txt")
        second = self.write("empty2.txt")

        groups = self.duplicate_groups()

        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0][0], 0)  # size is 0 bytes
        self.assertEqual(set(groups[0][2]), {first, second})

    def test_files_in_subfolders(self):
        top = self.write("top.txt", "nested")
        nested = self.write("sub/deeper/copy.txt", "nested")

        groups = self.duplicate_groups()

        self.assertEqual(len(groups), 1)
        self.assertEqual(set(groups[0][2]), {top, nested})

    def test_missing_folder_shows_friendly_error(self):
        missing = self.folder / "does_not_exist"
        stderr = io.StringIO()

        with mock.patch.object(sys, "argv", ["dupfinder.py", str(missing)]):
            with redirect_stderr(stderr):
                exit_code = dupfinder.main()

        self.assertEqual(exit_code, 1)
        self.assertIn("folder not found", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
