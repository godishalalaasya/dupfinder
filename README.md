# Duplicate File Finder

A small Python program that finds files with **identical contents**, even when their names differ. It only reads your files. It never deletes, moves or changes them.

## What it will look like

This is example output for the finished program:

```text
$ python dupfinder.py test_folder

Group 1 (2 files, 12 bytes each)
  test_folder/notes.txt
  test_folder/old/notes-copy.txt

Duplicate groups: 1
Space you could free: 12 bytes
```

## How it works

1. **Collect** every file in the folder and its subfolders.
2. **Group by size.** Files of different sizes can't be identical.
3. **Fingerprint** files that share a size, using SHA-256.
4. **Report** files whose fingerprints match.

## What you need

- Python 3.10 or newer (check with `python --version`; on some computers the command is `python3`)
- OpenCode
- No extra packages

## Files you'll end up with

```text
dupfinder/
├── dupfinder.py        the program
├── test_dupfinder.py   automatic checks
└── README.md           this guide
```

## How to run it

```bash
python dupfinder.py path/to/folder
python -m unittest        # run the checks
```

These work once you've finished the tasks below.

## Rules for OpenCode

Paste this once at the start:

```text
Read README.md. I'm a beginner. We'll do the tasks one at a time.
Use only the Python standard library. Never delete, move or change
scanned files. After each task, show me how to check it, explain the
code in plain English, and stop until I say "next".
```

## Tasks

### Task 1: Read the folder path
- [x] Done

**Prompt:** `Do Task 1: create dupfinder.py that takes a folder path using argparse. Show a friendly error if the folder doesn't exist.`

**Check:** run it with a real folder, then with a made-up one.

**You learn:** command-line arguments.

### Task 2: List all files
- [x] Done

**Prompt:** `Do Task 2: print every file in the folder and its subfolders. Skip symbolic links. Report folders that can't be opened and continue.`

**Check:** put a file inside a subfolder and confirm it appears.

**You learn:** paths and loops.

### Task 3: Group by size
- [x] Done

**Prompt:** `Do Task 3: group files by size and keep only groups with two or more files.`

**Check:** two files of equal size should be grouped. A file with a unique size should disappear.

**You learn:** dictionaries.

### Task 4: Fingerprint the files
- [x] Done

**Prompt:** `Do Task 4: within each size group, group files by SHA-256 hash. Read in chunks. Report unreadable files and continue.`

**Check:** `cat` and `dog` are the same size but must **not** match.

**You learn:** hashing and error handling.

### Task 5: Print a clear report
- [x] Done

**Prompt:** `Do Task 5: print the groups like the example in README.md. Freed space is (copies - 1) × file size per group. If there are none, say so.`

**Check:** three copies of a 10-byte file should show 20 bytes.

**You learn:** formatting output.

### Task 6: Add automatic checks
- [x] Done

**Prompt:** `Do Task 6: write test_dupfinder.py with unittest and temporary folders. Test different names with same contents, same size with different contents, empty files, subfolders and a missing folder.`

**Check:** `python -m unittest` ends with `OK`.

**You learn:** testing.

### Task 7: Tidy up
- [x] Done

**Prompt:** `Do Task 7: review the code for readability and bugs. List suggested changes and wait for my OK before editing.`

**Check:** run the tests again.

## If something breaks

Send OpenCode this:

```text
I ran: <command>
I expected: <what should happen>
I got: <full error message>
Explain the cause first, then make the smallest fix.
```

## Ideas for later

- Show sizes in KB or MB
- Add `--min-size` to ignore tiny files
- Save the report to a CSV file
