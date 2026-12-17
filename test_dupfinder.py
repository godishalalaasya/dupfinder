"""Automatic checks for dupfinder.py using temporary folders."""

import io
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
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

    def duplicate_groups(self) -> list[tuple[int, str, list[Path]]]:
        """Run the same steps as main() and return the duplicate groups."""
        files = dupfinder.list_files(self.folder)
        size_groups = dupfinder.group_by_size(files)
        return dupfinder.group_by_hash(size_groups)

    def run_delete(self, answers: list[str]) -> tuple[int, str, str, list[str]]:
        """Run main() with --delete, feeding answers to input()."""
        remaining = list(answers)
        prompts: list[str] = []

        def fake_input(prompt: str = "") -> str:
            prompts.append(prompt)
            if not remaining:
                raise EOFError
            return remaining.pop(0)

        stdout = io.StringIO()
        stderr = io.StringIO()
        with (
            mock.patch.object(
                sys, "argv", ["dupfinder.py", str(self.folder), "--delete"]
            ),
            mock.patch("builtins.input", side_effect=fake_input),
            redirect_stdout(stdout),
            redirect_stderr(stderr),
        ):
            exit_code = dupfinder.main()
        return exit_code, stdout.getvalue(), stderr.getvalue(), prompts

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

    def test_unique_size_file_is_ignored(self):
        first = self.write("one.txt", "same")
        second = self.write("two.txt", "same")
        self.write("unique.txt", "a different length")

        groups = self.duplicate_groups()

        self.assertEqual(len(groups), 1)
        self.assertEqual(set(groups[0][2]), {first, second})

    def test_report_prints_freed_space(self):
        for name in ("one.txt", "two.txt", "three.txt"):
            self.write(name, "0123456789")  # 10 bytes each
        stdout = io.StringIO()

        with mock.patch.object(sys, "argv", ["dupfinder.py", str(self.folder)]):
            with redirect_stdout(stdout):
                exit_code = dupfinder.main()

        output = stdout.getvalue()
        self.assertEqual(exit_code, 0)
        self.assertIn("Group 1 (3 files, 10 bytes each)", output)
        self.assertIn("Duplicate groups: 1", output)
        self.assertIn("Space you could free: 20 bytes", output)

    def test_delete_yes_keeps_first_and_deletes_others(self):
        for name in ("one.txt", "two.txt", "three.txt"):
            self.write(name, "same content")
        group_paths = self.duplicate_groups()[0][2]
        keep, *extras = group_paths

        exit_code, output, _stderr, prompts = self.run_delete(["y", "y"])

        self.assertEqual(exit_code, 0)
        self.assertTrue(keep.exists())
        self.assertFalse(any(extra.exists() for extra in extras))
        self.assertIn(f"Keeping: {keep}", output)
        self.assertEqual(
            [prompt.rstrip() for prompt in prompts],
            [f"Delete {extra}? [y/N/q]" for extra in extras],
        )

    def test_delete_no_and_enter_keep_copies(self):
        paths = [
            self.write(name, "same content")
            for name in ("one.txt", "two.txt", "three.txt")
        ]

        exit_code, _output, _stderr, prompts = self.run_delete(["n", ""])

        self.assertEqual(exit_code, 0)
        self.assertTrue(all(path.exists() for path in paths))
        self.assertEqual(len(prompts), 2)

    def test_delete_only_lowercase_y_deletes(self):
        paths = [
            self.write(name, "same content") for name in ("one.txt", "two.txt")
        ]

        exit_code, _output, _stderr, _prompts = self.run_delete(["Y"])

        self.assertEqual(exit_code, 0)
        self.assertTrue(all(path.exists() for path in paths))

    def test_delete_q_quits_without_deleting_more(self):
        paths = [
            self.write(name, "same content")
            for name in ("one.txt", "two.txt", "three.txt")
        ]

        exit_code, _output, _stderr, prompts = self.run_delete(["q"])

        self.assertEqual(exit_code, 0)
        self.assertTrue(all(path.exists() for path in paths))
        self.assertEqual(len(prompts), 1)

    def test_delete_skips_when_contents_changed(self):
        first = self.write("one.txt", "same")
        second = self.write("two.txt", "same")
        # Two hashes for grouping, then a mismatch when re-checking.
        hashes = iter(["same", "same", "same", "changed"])
        stdout = io.StringIO()

        with (
            mock.patch.object(
                dupfinder, "sha256_file", side_effect=lambda _path: next(hashes)
            ),
            mock.patch.object(
                sys, "argv", ["dupfinder.py", str(self.folder), "--delete"]
            ),
            mock.patch("builtins.input", return_value="y"),
            redirect_stdout(stdout),
        ):
            exit_code = dupfinder.main()

        self.assertEqual(exit_code, 0)
        self.assertTrue(first.exists())
        self.assertTrue(second.exists())
        self.assertIn("Skipping", stdout.getvalue())

    def test_delete_skips_same_file_on_disk(self):
        first = self.write("one.txt", "same")
        second = self.write("two.txt", "same")
        stdout = io.StringIO()

        with (
            mock.patch.object(dupfinder.os.path, "samefile", return_value=True),
            mock.patch.object(
                sys, "argv", ["dupfinder.py", str(self.folder), "--delete"]
            ),
            mock.patch("builtins.input", return_value="y"),
            redirect_stdout(stdout),
        ):
            exit_code = dupfinder.main()

        self.assertEqual(exit_code, 0)
        self.assertTrue(first.exists())
        self.assertTrue(second.exists())
        self.assertIn("same file", stdout.getvalue())

    def test_missing_folder_shows_friendly_error(self):
        missing = self.folder / "does_not_exist"
        stderr = io.StringIO()

        with mock.patch.object(sys, "argv", ["dupfinder.py", str(missing)]):
            with redirect_stderr(stderr):
                exit_code = dupfinder.main()

        self.assertEqual(exit_code, 1)
        self.assertIn("folder not found", stderr.getvalue())

    def test_file_path_is_not_a_folder(self):
        file_path = self.write("plain.txt", "not a folder")
        stderr = io.StringIO()

        with mock.patch.object(sys, "argv", ["dupfinder.py", str(file_path)]):
            with redirect_stderr(stderr):
                exit_code = dupfinder.main()

        self.assertEqual(exit_code, 1)
        self.assertIn("not a folder", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
