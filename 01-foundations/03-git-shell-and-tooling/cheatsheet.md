# 03 - Shell Scripting: Cheatsheet

## Template
```bash
#!/usr/bin/env bash
set -euo pipefail
usage() { echo "Usage: ${0##*/} [-v] FILE" >&2; }
log()   { printf '[%s] %s\n' "$(date +%T)" "$*" >&2; }
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
main() { local file="${1:?FILE required}"; log "processing $file"; }
main "$@"
```

## Variables and expansion
| Syntax | Meaning |
|---|---|
| `x=1` | assign (no spaces) |
| `"$x"` `${x}` | use (quote it) |
| `${x:-d}` | default if unset |
| `${x:?msg}` | error if unset |
| `${x#pre}` `${x##*/}` | strip prefix (short / long) |
| `${x%suf}` `${x%%.*}` | strip suffix |
| `${x/a/b}` `${x//a/b}` | replace first / all |
| `${#x}` | length |
| `${x^^}` `${x,,}` | upper / lower |
| `$(cmd)` | command output |
| `$((1+2))` | arithmetic |
| `$1 $@ $# $? $$ $!` | arg, all args, count, status, pid, last bg pid |

## Tests
| Test | True when |
|---|---|
| `-e f` `-f f` `-d f` | exists / file / dir |
| `-r f` `-w f` `-x f` | readable / writable / executable |
| `-s f` | non-empty file |
| `-z s` `-n s` | empty / non-empty string |
| `a == b` `a != b` | string equal / not |
| `a =~ regex` | regex match |
| `a -eq b` `-ne -lt -le -gt -ge` | integer compare |
| `(( a > b ))` | arithmetic test |

## Control flow
```bash
if cond; then ...; elif cond; then ...; else ...; fi
case "$x" in a|b) ...;; *) ...;; esac
for i in {1..5}; do ...; done
for f in *.txt; do ...; done
while read -r line; do ...; done < file
until cmd; do sleep 1; done
```

## Functions and options
```bash
fn() { local a="$1"; echo "$a"; return 0; }
out="$(fn x)"
while getopts ":vn:" o; do case $o in v) V=1;; n) N=$OPTARG;; esac; done; shift $((OPTIND-1))
```

## I/O
```bash
cmd > f   cmd >> f   cmd 2> e   cmd &> f   cmd 2>&1 | tee f   cmd < f
cat <<'EOF'   literal   EOF
cat <<EOF     expands $var   EOF
diff <(sort a) <(sort b)
echo "err" >&2
```

## Arrays
```bash
a=(x y "z w"); echo "${a[0]}" "${a[@]}" "${#a[@]}"; a+=(q)
declare -A m; m[k]=v; for k in "${!m[@]}"; do echo "$k ${m[$k]}"; done
mapfile -t lines < file
```

## Exit codes
| Code | Meaning |
|---|---|
| 0 | success |
| 1 | general error |
| 2 | misuse / bad args |
| 126 | cannot execute |
| 127 | command not found |
| 130 | Ctrl+C |
| 143 | SIGTERM |

## One-liners
```bash
awk '{print $1}' f | sort | uniq -c | sort -nr | awk 'NR<=10'      # top 10, pipefail-safe
find . -type f -name "*.py" -print0 | xargs -0 wc -l | tail -1
du -sh * | sort -rh | awk 'NR<=5'
grep -rl "TODO" --include="*.py" .
for f in *.jpg; do mv -- "$f" "${f%.jpg}.jpeg"; done
curl -fsS https://api.example.com | jq -r '.items[].name'
ls | wc -l ; ps aux | awk '$3>50'
date +%F ; date -d "yesterday" +%F ; date +%s
sed -i.bak 's/foo/bar/g' *.txt
tr -d '\r' < win.txt > unix.txt
until curl -fsS localhost:8000/healthz; do sleep 1; done
```

## Make
```make
.PHONY: test run
test: ; pytest -q
run:  ; uvicorn app.main:app --reload
```
(tab-indent recipes; `$$` for shell `$`)

## Debug
`bash -n f` syntax, `bash -x f` trace, `shellcheck f`, `set -x`/`set +x`, `declare -p var`, `trap 'echo $LINENO' ERR`.

## Pitfall quick list
1. Unquoted `$var` with spaces/globs.
2. `[ $x = y ]` fails when `x` empty: use `[[ ]]` and quotes.
3. `cd` fails silently: `cd dir || exit 1`.
4. `pipefail` + `head` -> exit 141.
5. Variables set in a piped `while` loop are lost (subshell).
6. `for f in $(ls)` breaks on spaces; use globs.
7. `rm -rf "$DIR/"*` with empty `DIR` is dangerous; use `${DIR:?}`.
8. CRLF line endings break the shebang.
