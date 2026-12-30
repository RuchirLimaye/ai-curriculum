# 03 - Shell Scripting: Worksheet

Work in `~/sandbox/w03`. Run every script through `shellcheck`.

## Part A: Concepts
1. What do `-e`, `-u` and `-o pipefail` each protect against?
2. Why quote `"$var"`? Give a failing example when unquoted.
3. Difference between `$@` and `$*` when quoted.
4. What does `${file##*/}` return for `/a/b/c.txt`? And `${file%.txt}`?
5. Difference between `[ ]` and `[[ ]]`.
6. Why does `cmd | while read ...; do count=$((count+1)); done` leave `count` unchanged after the loop?
7. What does `trap '...' EXIT` guarantee?
8. What is the output of `a=5; (( a > 3 )) && echo big || echo small`?
9. When should output go to stderr?
10. What is idempotency; give a bash example of idempotent vs not.
11. What is a here-doc with a quoted delimiter (`<<'EOF'`) for?
12. Why is `for f in $(ls)` bad?
13. Why can `set -o pipefail` break `cmd | head -n1`?
14. What does `exit 127` usually mean?
15. What is wrong with `rm -rf $DIR/*` if DIR is unset?

## Part B: Write scripts

### B1 `greet.sh`
Takes `-n NAME` (default "world") and `-u` (uppercase output). Prints a greeting. `-h` prints usage. Invalid option exits 2.

### B2 `backup.sh`
`backup.sh SRC DEST` creates `DEST/backup-YYYYmmdd-HHMMSS.tar.gz`, keeps only the newest 5, refuses if SRC missing, logs to stderr, exit codes: 0 ok, 1 runtime error, 2 usage.

### B3 `retry.sh`
`retry.sh N DELAY cmd args...` runs the command up to N times with DELAY*attempt seconds backoff; exits with the command's last status.

### B4 `csvsum.sh`
Reads a CSV with header (`id,category,amount`) from a file or stdin; prints total per category sorted by total descending (use awk).

### B5 `rename_ext.sh`
`rename_ext.sh DIR OLD NEW` renames `*.OLD` to `*.NEW` in DIR, handles spaces in names, supports `--dry-run`.

### B6 `wait_port.sh`
`wait_port.sh HOST PORT [TIMEOUT]` waits until a TCP port accepts connections (use `/dev/tcp` or `nc -z`), exit 0 on success, 1 on timeout.

### B7 `dupes.sh`
Find duplicate files in a directory tree by sha256 and print groups (hint: `find -type f -print0 | xargs -0 sha256sum | sort | uniq -w64 -D`).

### B8 `Makefile`
Targets: `help`, `lint` (shellcheck all scripts), `test` (runs a `tests.sh` you write), `clean`.

## Part C: Debug these
```bash
# 1
name = "Ada"
echo $name
# 2
files=$(ls *.txt)
for f in $files; do echo "$f"; done      # breaks with spaces
# 3
if [ $x == 5 ]; then echo five; fi       # fails when x is empty
# 4
count=0
cat data.txt | while read -r l; do count=$((count+1)); done
echo "$count"
# 5
cd /some/dir
rm -rf *                                  # what if cd failed?
# 6
function add() { sum=$(( $1 + $2 )); }
add 1 2; echo $sum                        # works but what's the style problem?
```

## Part D: Challenge
Write `healthwatch.sh` that every N seconds checks a list of URLs (file argument) using `curl -fsS -o /dev/null -w '%{http_code} %{time_total}'`, prints a colour-free table (URL, status, time), logs failures to `failures.log` with timestamp, and exits non-zero on SIGINT after printing a summary (use trap).

## Part E: Quick quiz
1. `echo $?` after `false || true` -> ?
2. Result of `${v:-x}` when `v=""`? When `v` unset?
3. How to make a variable available to child processes?
4. What does `set -x` do?
5. Which is safer for temp files: `/tmp/out.txt` or `$(mktemp)`?
