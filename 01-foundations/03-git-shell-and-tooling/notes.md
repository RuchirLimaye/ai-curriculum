# 03 - Shell Scripting (Bash): Notes

Goal: write reliable Bash scripts to automate tasks, glue tools together, and understand the shell that CI pipelines, Dockerfiles and Makefiles use.

## Contents
1. When to use Bash (and when not)
2. Script anatomy and safe defaults
3. Variables, quoting, expansion
4. Conditionals and tests
5. Loops
6. Functions, arguments, options
7. Input/output, pipes, here-docs, process substitution
8. Exit codes, errors, traps, cleanup
9. Text processing inside scripts (grep, sed, awk, jq)
10. Arrays and associative arrays
11. Files, temp files, locking, idempotency
12. Debugging and linting
13. Makefile and task runners
14. Patterns and anti-patterns
15. Portability: bash vs sh, macOS vs Linux

---

## 1. When to use Bash (and when not)

| Use Bash for | Use Python instead when |
|---|---|
| gluing commands, pipelines | you need data structures beyond arrays |
| quick automation, CI steps, Dockerfile RUN | you parse JSON/YAML heavily (use `jq` in Bash or Python) |
| env setup, cron jobs | logic > ~100 lines, needs tests, cross-platform support |
| system tasks (files, processes) | you need libraries (HTTP, ML, DB drivers) |

## 2. Script anatomy and safe defaults

```bash
#!/usr/bin/env bash
# Description: one line purpose.  Usage: ./script.sh <arg>
set -euo pipefail
IFS=$'\n\t'

main() {
  local name="${1:-world}"
  echo "Hello, ${name}"
}

main "$@"
```
- **Shebang** picks the interpreter. `#!/usr/bin/env bash` finds bash on PATH.
- `chmod +x script.sh && ./script.sh` or `bash script.sh`.
- `set -e` exit on error; `-u` error on unset variables; `-o pipefail` a pipeline fails if any stage fails. Use together.
  - Gotcha: with `pipefail`, `cmd | head -1` can fail with SIGPIPE (exit 141) because `head` closes the pipe early. Use `awk 'NR==1'` or `|| true`.
  - Gotcha: `set -e` does not trigger inside `if cmd`, `cmd || ...`, `cmd && ...` conditions.
- `main "$@"` pattern keeps globals tidy and allows sourcing the file for tests.

## 3. Variables, quoting, expansion

```bash
name="Ada"            # NO spaces around =
echo "$name" "${name}_x" "${#name}"      # value, brace form, length
readonly PI=3.14159
export API_URL="https://example.com"     # visible to child processes
```
Quoting rules:
| Quote | Behaviour |
|---|---|
| `"$var"` | expands, keeps as one word (almost always use this) |
| `'$var'` | literal |
| `$var` unquoted | word-split on whitespace and glob-expanded (bug source) |

Expansions:
```bash
${var:-default}      # default if unset/empty
${var:=default}      # assign default
${var:?message}      # error if unset
${var#prefix} ${var##*/}   # remove shortest/longest prefix (basename)
${var%suffix} ${var%%.*}   # remove suffix
${var/old/new} ${var//old/new}   # replace first/all
${var^^} ${var,,}              # upper/lower (bash 4+)
${var:2:5}                     # substring
$(command)                     # command substitution
$((a + b * 2))                 # arithmetic
{1..5} {a,b,c} file{1,2}.txt   # brace expansion
```
Special variables: `$0` script name, `$1..$9` args, `$#` count, `$@` all args (each quoted with `"$@"`), `$*`, `$?` last exit code, `$$` PID, `$!` last background PID, `$RANDOM`, `$LINENO`, `${BASH_SOURCE[0]}`.

Word-splitting bug demo:
```bash
f="my file.txt"
rm $f        # tries to remove 'my' and 'file.txt'
rm "$f"      # correct
```

## 4. Conditionals and tests

```bash
if [[ -f "$path" ]]; then echo file
elif [[ -d "$path" ]]; then echo dir
else echo other; fi

[[ -z "$s" ]]   empty        [[ -n "$s" ]]  non-empty
[[ -e p ]] exists  [[ -f p ]] regular  [[ -d p ]] dir  [[ -r/-w/-x p ]] perms  [[ -s p ]] non-empty file
[[ "$a" == "$b" ]]  [[ "$a" != "$b" ]]  [[ "$a" == abc* ]] (glob)  [[ "$a" =~ ^[0-9]+$ ]] (regex)
(( n > 3 ))  (( n % 2 == 0 ))      # arithmetic tests
[[ -f a && -r a ]]   [[ x || y ]]   [[ ! -d d ]]

case "$1" in
  start)  echo starting ;;
  stop|halt) echo stopping ;;
  *)      echo "usage: $0 {start|stop}" >&2; exit 2 ;;
esac
```
Prefer `[[ ]]` (bash) over `[ ]` (POSIX): safer with spaces and has `&&`, `=~`. Run commands as conditions: `if grep -q ERROR log; then ...`. `cmd1 && cmd2 || cmd3` is not a true if/else.

## 5. Loops

```bash
for i in 1 2 3; do echo "$i"; done
for i in {1..10}; do ...; done
for ((i=0; i<5; i++)); do ...; done
for f in *.csv; do [[ -e "$f" ]] || continue; wc -l "$f"; done
while read -r line; do echo "$line"; done < file.txt
while IFS=, read -r id name score; do ...; done < data.csv
until ping -c1 -W1 host >/dev/null 2>&1; do sleep 1; done
```
- `read -r` prevents backslash mangling; `IFS=` preserves leading spaces.
- Loop over find output safely: `find . -type f -print0 | while IFS= read -r -d '' f; do ...; done`.
- A `while` fed by a pipe runs in a subshell: variables set inside vanish. Use redirect or process substitution: `while ...; done < <(cmd)`.
- `break`, `continue`, `break 2`.

## 6. Functions, arguments, options

```bash
log() { printf '[%s] %s\n' "$(date +%T)" "$*" >&2; }

add() {
  local a="$1" b="$2"      # local scope!
  echo $(( a + b ))        # "return" values via stdout
}
result="$(add 2 3)"

usage() { cat <<EOF
Usage: ${0##*/} [-v] [-n NUM] FILE
EOF
}

verbose=0 num=10
while getopts ":vn:h" opt; do
  case "$opt" in
    v) verbose=1 ;;
    n) num="$OPTARG" ;;
    h) usage; exit 0 ;;
    \?) echo "bad option -$OPTARG" >&2; usage >&2; exit 2 ;;
    :) echo "-$OPTARG needs a value" >&2; exit 2 ;;
  esac
done
shift $((OPTIND - 1))
file="${1:?FILE required}"
```
Functions return an **exit status** (0-255) via `return`; data goes through stdout (`$(...)`) or global variables. Always use `local` for variables in functions. Long options: use a `while [[ $# -gt 0 ]]; case "$1" in --flag) ...; shift; esac` loop.

## 7. Input/output, pipes, here-docs, process substitution

```bash
echo "text"; printf '%s\n' "text"     # prefer printf for portability
cmd > f; cmd >> f; cmd 2> e; cmd &> all; cmd 2>&1 | tee log
cmd < f
cat <<'EOF' > out.txt      # quoted: no expansion
literal $text
EOF
cat <<EOF                  # unquoted: variables expand
home is $HOME
EOF
grep x <<< "$var"          # here-string
diff <(sort a) <(sort b)   # process substitution
read -rp "Continue? [y/N] " ans
echo "msg" >&2             # write to stderr
exec > >(tee -a run.log) 2>&1   # log everything from here
```
Rule: send **data** to stdout and **diagnostics** to stderr so pipes carry only data.

## 8. Exit codes, errors, traps, cleanup

```bash
cmd || { echo "cmd failed" >&2; exit 1; }
if ! cmd; then echo "failed"; fi
trap 'echo "error on line $LINENO" >&2' ERR
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT          # always cleanup
trap 'echo interrupted; exit 130' INT TERM
```
Conventions: 0 success; 1 general error; 2 misuse (bad arguments); 126 not executable; 127 not found; 128+N killed by signal N (130 = Ctrl+C, 143 = SIGTERM). Design scripts to return meaningful codes (CI and cron rely on them).

Retry with backoff:
```bash
retry() {
  local n=0 max="$1" delay="$2"; shift 2
  until "$@"; do
    (( ++n >= max )) && return 1
    sleep $(( delay * n ))
  done
}
retry 5 1 curl -fsS https://example.com/health
```

## 9. Text processing inside scripts

```bash
grep -q "pattern" f && echo found
grep -c ERROR f ; grep -o '[0-9]\+' f
sed -n '2,4p' f ; sed 's/a/b/g' f ; sed -E 's/([0-9]+)/<\1>/g' f
awk -F, 'NR>1 {sum[$1]+=$3} END {for (k in sum) print k, sum[k]}' f.csv
cut -d: -f1 /etc/passwd ; sort | uniq -c | sort -nr
tr -s ' ' ; tr -d '\r'
jq -r '.items[] | "\(.id)\t\(.name)"' data.json
curl -fsS "$url" | jq '.status'
printf '%s\n' "${arr[@]}" | sort -u
```
Parsing tip: avoid `ls` output parsing; use globs or `find -print0`. Avoid parsing HTML/JSON with regex; use proper tools.

## 10. Arrays and associative arrays

```bash
arr=(apple banana "cherry pie")
echo "${arr[0]}" "${arr[@]}" "${#arr[@]}"
arr+=(date)
for x in "${arr[@]}"; do echo "$x"; done

declare -A count          # bash 4+
count[foo]=1; (( count[foo]++ ))
for k in "${!count[@]}"; do echo "$k=${count[$k]}"; done
mapfile -t lines < file.txt     # read file into array
```

## 11. Files, temp files, locking, idempotency

- Temp: `mktemp` and `mktemp -d` (never fixed names in /tmp: race and security risk).
- Atomic write: write to temp then `mv` into place.
- Lock: `flock -n /tmp/job.lock cmd` or `exec 9>/tmp/job.lock; flock -n 9 || exit 1`.
- Idempotent operations: `mkdir -p`, `ln -sfn`, `grep -q line f || echo line >> f`, `cp -n`, `rsync`.
- Config files: `source ./config.env` (trusted files only) or `set -a; . .env; set +a` to export.
- Never `rm -rf "$var/"` when `$var` may be empty: `${var:?}` protects.

## 12. Debugging and linting

```bash
bash -n script.sh            # syntax check
bash -x script.sh            # trace each command
set -x ; ... ; set +x        # trace part
PS4='+ ${BASH_SOURCE}:${LINENO}: ' bash -x script.sh
shellcheck script.sh         # static analysis: use always
shfmt -w script.sh           # format
```
Print variables with `declare -p var`. Add `--help` and a `--dry-run` mode for risky scripts.

## 13. Makefile and task runners

```make
.DEFAULT_GOAL := help
.PHONY: help setup test lint run clean

help:  ## show targets
	@grep -E '^[a-zA-Z_-]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "%-12s %s\n", $$1, $$2}'

setup: ## install deps
	python3 -m venv .venv && .venv/bin/pip install -r requirements.txt

test: ## run tests
	.venv/bin/pytest -q

lint: ## shellcheck
	shellcheck scripts/*.sh
```
- Recipes need a **TAB** indent. `$$` escapes `$` for the shell. `.PHONY` marks non-file targets. Variables: `NAME ?= default`; `make NAME=x target`.
- Alternatives: `just`, `task`, npm scripts.

## 14. Patterns and anti-patterns

| Do | Avoid |
|---|---|
| quote every expansion `"$x"` | unquoted variables |
| `set -euo pipefail` | ignoring errors silently |
| `local` in functions | globals everywhere |
| `[[ ]]`, `$(...)` | backticks, `[ ]` with unquoted vars |
| `mktemp` + `trap` cleanup | fixed temp names |
| `printf` for output | `echo -e` portability issues |
| shellcheck in CI | trusting "it works on my machine" |
| arrays for lists | strings with spaces as lists |
| `--dry-run` for destructive scripts | direct `rm -rf` on computed paths |
| small scripts calling functions | 500-line scripts |
| exit codes, stderr for errors | printing "error" and exiting 0 |

Security: never `eval` untrusted input; validate user-provided paths/names; do not put secrets in arguments (visible in `ps`); use file permissions for secrets; be careful with `curl | bash`.

## 15. Portability

- `sh` (dash on Debian) is POSIX-only: no `[[ ]]`, arrays or `${var//}`. Use `#!/usr/bin/env bash` if you use bash features.
- macOS ships bash 3.2 and BSD tools: `sed -i ''` (not `-i`), no `readlink -f`, no associative arrays; install GNU tools via Homebrew (`gsed`, `gawk`).
- Alpine containers have `ash`/busybox: install bash explicitly or write POSIX.
- Windows: use WSL2.
