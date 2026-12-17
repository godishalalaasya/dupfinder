# dupfinder

I kept ending up with the same files saved in different folders, so I'm using this as a reason to learn some Python. It looks through a folder and tells you which files are exact copies, even if they have different names.

It only reads files. It won't delete or move anything, so what you do with the copies is up to you.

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

- [ ] Read the folder path from the command line, and complain nicely if it doesn't exist
- [ ] List every file, including the ones in subfolders
- [ ] Group files by size and drop the sizes that only appear once
- [ ] Hash the files that are left, reading big ones in chunks
- [ ] Print the groups and how much space I could free
- [ ] Write tests (same contents, same size but different, empty files, missing folder)
- [ ] Clean up the code and run the tests again
