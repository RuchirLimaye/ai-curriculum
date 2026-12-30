# 03 - Shell Scripting: Solutions

## Part A
1. `-e`: exit on a failing command; `-u`: error on unset variables (catches typos); `pipefail`: a failure anywhere in a pipeline fails the pipeline.
2. Unquoted variables are word-split and glob-expanded: `f="my file"; rm $f` removes `my` and `file`.
3. `"$@"` expands to each argument as a separate word; `"$*"` joins all args into one string.
4. `${file##*/}` = `c.txt`; `${file%.txt}` = `/a/b/c`.
5. `[` is a command with POSIX semantics (quote everything); `[[` is a bash keyword with safer parsing, pattern matching, `=~`, `&&`/`||`.
6. Each pipeline stage runs in a subshell; variable changes die with it. Use `while ...; done < file` or `< <(cmd)`.
7. The trap runs when the script exits (normally, via `exit`, or on `set -e` failure), but not on SIGKILL.
8. `big`.
9. Diagnostics, errors, progress, usage: so stdout remains pure data for pipes.
10. Same result no matter how many runs. Idempotent: `mkdir -p d`. Not: `mkdir d` (fails on 2nd run), `echo line >> f` (duplicates).
11. Writes text with no expansion (`$`, backticks stay literal), useful for embedding scripts or SQL.
12. Word splitting breaks on spaces/newlines in names and parsing `ls` is unreliable; use globs or `find -print0`.
13. `head` exits after the first line, producer gets SIGPIPE (141), pipeline reports failure.
14. Command not found.
15. It becomes `rm -rf /*`. Use `${DIR:?}` or check first.

## Part B

### B1 greet.sh
```bash
#!/usr/bin/env bash
set -euo pipefail
usage() { echo "Usage: ${0##*/} [-n NAME] [-u] [-h]" >&2; }
name="world"; upper=0
while getopts ":n:uh" opt; do
  case "$opt" in
    n) name="$OPTARG" ;;
    u) upper=1 ;;
    h) usage; exit 0 ;;
    :) echo "-$OPTARG requires a value" >&2; usage; exit 2 ;;
    \?) echo "unknown option -$OPTARG" >&2; usage; exit 2 ;;
  esac
done
msg="Hello, ${name}!"
(( upper )) && msg="${msg^^}"
printf '%s\n' "$msg"
```

### B2 backup.sh
```bash
#!/usr/bin/env bash
set -euo pipefail
log() { printf '[%s] %s\n' "$(date +%T)" "$*" >&2; }
[[ $# -eq 2 ]] || { echo "Usage: ${0##*/} SRC DEST" >&2; exit 2; }
src="$1"; dest="$2"
[[ -d "$src" ]] || { log "source missing: $src"; exit 1; }
mkdir -p "$dest"
out="$dest/backup-$(date +%Y%m%d-%H%M%S).tar.gz"
tar -czf "$out" -C "$(dirname "$src")" "$(basename "$src")"
log "created $out"
# keep newest 5
mapfile -t old < <(ls -1t "$dest"/backup-*.tar.gz | awk 'NR>5')
for f in "${old[@]}"; do [[ -n "$f" ]] && { rm -- "$f"; log "removed $f"; }; done
```

### B3 retry.sh
```bash
#!/usr/bin/env bash
set -uo pipefail
[[ $# -ge 3 ]] || { echo "Usage: ${0##*/} N DELAY cmd..." >&2; exit 2; }
max="$1"; delay="$2"; shift 2
attempt=1
while true; do
  "$@"; rc=$?
  (( rc == 0 )) && exit 0
  (( attempt >= max )) && exit "$rc"
  sleep $(( delay * attempt )); attempt=$(( attempt + 1 ))
done
```

### B4 csvsum.sh
```bash
#!/usr/bin/env bash
set -euo pipefail
awk -F, 'NR>1 {sum[$2]+=$3} END {for (k in sum) printf "%s,%.2f\n", k, sum[k]}' "${1:-/dev/stdin}" | sort -t, -k2 -nr
```

### B5 rename_ext.sh
```bash
#!/usr/bin/env bash
set -euo pipefail
dry=0; [[ "${1:-}" == "--dry-run" ]] && { dry=1; shift; }
dir="${1:?DIR}"; old="${2:?OLD}"; new="${3:?NEW}"
shopt -s nullglob
for f in "$dir"/*."$old"; do
  target="${f%."$old"}.$new"
  if (( dry )); then echo "mv '$f' '$target'"; else mv -n -- "$f" "$target"; fi
done
```

### B6 wait_port.sh
```bash
#!/usr/bin/env bash
set -uo pipefail
host="${1:?HOST}"; port="${2:?PORT}"; timeout="${3:-30}"
end=$(( SECONDS + timeout ))
until (exec 3<>"/dev/tcp/$host/$port") 2>/dev/null; do
  (( SECONDS >= end )) && { echo "timeout waiting for $host:$port" >&2; exit 1; }
  sleep 1
done
echo "$host:$port is up"
```

### B7 dupes.sh
```bash
#!/usr/bin/env bash
set -euo pipefail
find "${1:-.}" -type f -print0 | xargs -0 sha256sum | sort | uniq -w64 -D
```

### B8 Makefile
```make
.PHONY: help lint test clean
help: ; @echo "targets: lint test clean"
lint: ; shellcheck *.sh
test: ; bash tests.sh
clean: ; rm -rf tmp *.bak
```

## Part C
1. Spaces around `=` make bash run a command called `name`. Use `name="Ada"`; quote the echo: `echo "$name"`.
2. Use a glob in a loop: `for f in *.txt; do echo "$f"; done`, or array via `mapfile`/`shopt -s nullglob`.
3. If `x` is empty it becomes `[ == 5 ]` (syntax error). Use `[[ $x == 5 ]]` or `[ "$x" = 5 ]`; for numbers `(( x == 5 ))`.
4. Prints 0 because of the subshell; use `while ...; done < data.txt`.
5. If `cd` fails you delete files in the current directory. Use `cd /some/dir || exit 1` (or `set -e`) and avoid `rm -rf *`.
6. Style: uses a global variable; use `local` and print the result: `add() { echo $(( $1 + $2 )); }; sum=$(add 1 2)`.

## Part D (sketch)
```bash
#!/usr/bin/env bash
set -uo pipefail
list="${1:?urls file}"; every="${2:-10}"
declare -i checks=0 fails=0
summary() { echo; echo "checks=$checks failures=$fails"; exit 1; }
trap summary INT TERM
while true; do
  while IFS= read -r url; do
    [[ -z "$url" ]] && continue
    out="$(curl -fsS -o /dev/null -w '%{http_code} %{time_total}' "$url" 2>/dev/null)" || out="000 0"
    checks+=1
    printf '%-40s %s\n' "$url" "$out"
    [[ "${out%% *}" =~ ^2 ]] || { fails+=1; echo "$(date -Is) $url $out" >> failures.log; }
  done < "$list"
  sleep "$every"
done
```

## Part E
1. `0` (`true` succeeds).
2. Both `x` (`:-` treats empty as unset); `${v-x}` would differ for empty.
3. `export VAR`.
4. Prints each command (with expansion) before running it.
5. `$(mktemp)`: unique name, safer permissions, no collisions or symlink attacks.
