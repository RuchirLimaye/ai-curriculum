# 02 - Linux: Worksheet

Work in `~/sandbox/w02`. Answers in `solutions.md`.

## Part A: Concepts
1. Explain `755` and `640` in words (owner/group/others).
2. Difference between a hard link and a symlink; what happens to each if the original is deleted?
3. Why is a directory's `x` permission needed to read a file inside it?
4. SIGTERM vs SIGKILL: when would you use each?
5. What does "load average 12.0" mean on a 4-core machine?
6. In `free -h`, which column tells you how much memory programs can still use, and why?
7. What is the difference between `apt update` and `apt upgrade`?
8. Why should you never `sudo pip install`?
9. What does `rsync -a src/ dst/` do differently from `rsync -a src dst/`?
10. Why does cron often fail to find commands that work in your terminal?
11. How do namespaces and cgroups relate to containers?
12. What is `/dev/shm` and why can it matter for PyTorch in Docker?
13. Explain what `ssh -L 8888:localhost:8888 gpu` does.
14. Why is `chmod 777` a bad idea?
15. How can a disk be "full" while `df -h` shows free space? (hint: inodes)

## Part B: Hands-on
1. Create `data.csv` with columns `id,name,score` and 8 rows (any content) using a here-doc.
2. Show only the `name` column sorted alphabetically.
3. Compute the average score using awk (skip header).
4. Show the three highest scores with names.
5. Create 20 files `f01.txt`...`f20.txt` with a loop/brace expansion; delete those with an even number using `find`/`xargs` or a loop.
6. Make a script `hello.sh`, make it executable, run it, and show its permissions.
7. Create a file only you can read and write; verify with `ls -l`.
8. Start `python3 -m http.server 8123 &`, find its PID via `ss`, check it with `curl -I`, then stop it gracefully.
9. Show the 5 processes using the most memory.
10. Run `sleep 300` in the background, list jobs, bring it to foreground, stop it with Ctrl+C.
11. Create `archive.tgz` of your `w02` directory excluding `*.log`, list its contents, extract into `/tmp/restore`.
12. Using `find`, list files over 1 MB in your home modified in the last 30 days (suppress errors).
13. Generate an ed25519 SSH key pair in `/tmp/keytest` with an empty passphrase (only for this exercise); show fingerprints and set correct permissions.
14. Create a cron expression for "every weekday at 07:30" and for "every 15 minutes" (write them in a file; do not install).
15. Print the number of listening TCP ports on your machine.

## Part C: Debug
1. `bash: ./deploy.sh: Permission denied` yet the file exists. Give 2 causes and fixes.
2. `ssh: Permissions 0644 for 'id_ed25519' are too open.` Fix?
3. A cron job runs `python3 script.py` but fails with `ModuleNotFoundError`, works manually. Why?
4. `df -h` shows 100% on `/`. Outline your investigation, with commands.
5. `Address already in use` starting a server on 8000. Find and handle.
6. `rm: cannot remove 'x': Permission denied` for a file you own. What else could prevent deletion?
7. `nvidia-smi` works on the host but not in Docker. List two things to check.

## Part D: Challenge
Write a one-liner (pipeline) that prints the 5 largest files under `/var/log` (readable ones), with human-readable sizes, ignoring permission errors.

## Part E: Mini quiz (true/false)
1. `kill -9` allows the process to clean up.
2. A symlink to a deleted file is still valid.
3. `>>` overwrites a file.
4. `chmod 600` on an ssh private key is required.
5. `sudo` should be your default way to run commands.
