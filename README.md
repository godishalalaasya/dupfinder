# dupfinder

I kept ending up with the same files saved in different folders, so I'm using this as a reason to learn some Python. It looks through a folder and tells you which files are exact copies, even if they have different names.

By default it only reads files. With `--delete`, it can remove extra copies, but it asks before every single one.

## Setting it up on another PC

1. **Install Python 3.10 or newer** from https://www.python.org/downloads/. On Windows, tick **Add python.exe to PATH** in the installer.
2. **Get the code** — either clone the repo:

   ```bash
   git clone https://github.com/godishalalaasya/dupfinder.git
   cd dupfinder
   ```

   or download the ZIP from https://github.com/godishalalaasya/dupfinder, extract it, and open a terminal in that folder.
3. **Check Python** with `python --version` (on macOS/Linux try `python3 --version` if `python` isn't found).
4. **Run the tests** (optional) with `python -m unittest` — it should end with `OK`.
5. **Scan a folder** with `python dupfinder.py path/to/folder` (put quotes around paths with spaces).
6. **Delete extra copies** (optional) with `python dupfinder.py path/to/folder --delete` and answer `y`, `N`, or `q` at each prompt.

If `python` opens the Microsoft Store on Windows, install Python from python.org with **Add python.exe to PATH** ticked, then reopen your terminal. On macOS/Linux, use `python3` anywhere these steps say `python`.

## Running it

You need Python 3.10 or newer. There's nothing to install.

```bash
python dupfinder.py path/to/folder
```

You'll get something like this:

```text
Group 1 (2 files, 12 bytes each)
  test_folder/notes.txt
  test_folder/old/notes-copy.txt

Duplicate groups: 1
Space you could free: 12 bytes
```

## Deleting duplicates

```bash
python dupfinder.py path/to/folder --delete
```

For each group, the first file listed is kept. For every other copy you'll be asked:

```text
Keeping: test_folder/notes.txt
Delete test_folder/old/notes-copy.txt? [y/N/q]
```

Only `y` deletes. Pressing Enter skips the file, and `q` quits. Right before deleting, it checks that both files still have the same contents and aren't the same file on disk.

**Careful:** deleted files don't go to the Recycle Bin or Trash, so they can't easily be recovered. Try it on a test folder first.

## How it works

Comparing every file with every other file would be slow. Instead, it first groups files by size, since files of different sizes can't be the same. Then it takes a SHA-256 hash of the ones that share a size and matches those up.

Shortcuts (symbolic links) are skipped. If a file can't be read, you'll get a message and it carries on.

## Tests

```bash
python -m unittest
```

## Things I might add

- Sizes in KB and MB
- An option to ignore tiny files
- Saving the results to a CSV file

## My to-do list

I'm building this one step at a time, and ticking things off as I get them working.

- [x] Read the folder path from the command line, and complain nicely if it doesn't exist
- [x] List every file, including the ones in subfolders
- [x] Group files by size and drop the sizes that only appear once
- [x] Hash the files that are left, reading big ones in chunks
- [x] Print the groups and how much space I could free
- [x] Add `--delete`, asking about one file at a time and always keeping one copy
- [x] Before deleting, check the contents still match and it isn't the same file
- [x] Write tests (same contents, same size but different, empty files, missing folder, answering no, always keeping one copy)
- [x] Clean up the code and run the tests again
