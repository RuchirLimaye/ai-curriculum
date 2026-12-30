# 01 - Terminal and OS: Worksheet

Do it without looking at the notes first. Then check `solutions.md`.

## Part A: Concepts (answer in 1-3 sentences)
1. Name the difference between a program and a process.
2. What does the kernel do that a normal program cannot?
3. Why might a Python script be "Killed" without a traceback?
4. Explain virtual memory in one sentence.
5. Difference between a terminal and a shell.
6. What are file descriptors 0, 1 and 2?
7. What does `cmd1 && cmd2 || cmd3` do?
8. Why is `0.1 + 0.2 == 0.3` false in most languages?
9. Why does `"héllo"` take 6 bytes in UTF-8 but have 5 characters?
10. How much memory do 2 million float32 vectors of dimension 384 take (in GB, decimal)?
11. What are `PATH` and `which` for?
12. Why must `.env` files be git-ignored?
13. What is the difference between `'$HOME'` and `"$HOME"`?
14. What does a shebang line do?
15. A container shares what with the host?

## Part B: Hands-on tasks
Work in `~/sandbox/w01`.
1. Create this tree with a single command: `proj/{src,tests,docs,data/raw,data/processed}`.
2. Create three empty files in `proj/src`: `main.py utils.py config.py`.
3. Write the text `hello` into `proj/docs/a.txt` using `echo`, then append `world`; show with `cat`.
4. Copy `proj/docs` to `proj/docs_backup` recursively. Move `a.txt` from `docs` to `data/raw`.
5. List all files in `proj` (including hidden) sorted by size, human-readable.
6. Show the 5 most recently used commands from history.
7. Print your PATH one directory per line.
8. Run `ls /nonexistent` and capture only the error into `err.txt` and nothing into the terminal.
9. Run `ls /etc /nonexistent` with both streams into `both.txt`.
10. Show the exit code of the failing command above.
11. Set an env variable `MODE=dev` for one command only that prints it using `bash -c 'echo $MODE'`; show it is not set afterwards.
12. Count how many entries exist in `/etc` using a pipe.
13. Print the bytes of the string `Hi` in hex.
14. Compute SHA-256 of the string `hello` (without a trailing newline).
15. Find where the `python3` executable lives and its version.

## Part C: Debug it
1. You type `Ls` and get `command not found`. Why?
2. `./run.sh` gives `Permission denied`. List two possible causes.
3. `cat my notes.txt` fails. Why and how to fix (two ways)?
4. `echo $HOME/*.txt > list` and the file contains `/home/u/a.txt /home/u/b.txt` on one line. Why? How would you print one per line?
5. A script written on Windows fails with `/bin/bash^M: bad interpreter`. What is wrong and how to fix?
6. `cd data` then `cd ..` then `cd -` : where do you end up?
7. `rm -rf /tmp/work /` (typo with space). What risk? How to protect yourself?

## Part D: Challenge
Without GUI tools, produce a report in `report.txt` containing: current date, kernel version, CPU count, total RAM, free disk on `/`, the 3 biggest directories in your home, and your 5 most used commands. (MP1 automates this.)

## Self-check
Score yourself: 0-2 items in a part wrong = good; 3+ = re-read the matching sections of `notes.md`.
