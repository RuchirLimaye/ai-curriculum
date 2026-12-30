# MP1 - Terminal Treasure Hunt and System Report

**Module:** 01 Terminal and OS | **Type:** guided game + small tool | **Prerequisite:** notes + worksheet

## Goal
Practise navigation, listing, sorting, searching, pipes and redirection by solving a hunt, then read and understand a script that reports on the machine.

## Files
| File | Purpose |
|---|---|
| `make_hunt.sh` | generates a puzzle directory with clues |
| `sysreport.sh` | prints a system report (host, CPU, memory, disk, processes, GPU) |

## Part 1: The treasure hunt

### Run
```bash
cd mini-project
bash make_hunt.sh            # creates ./hunt  (pass a name to get a different secret)
cd hunt && cat README.txt
```
Follow the clues using only terminal commands. At the end:
```bash
bash check.sh <the-code-you-found>
```
Hints (read only if stuck):
1. `ls -a`
2. `ls -lS depths` then `head -n 1 depths/<file>`
3. `grep -rn TREASURE logs` (and be careful about decoys in `archive`)
4. `ls -l archive` shows `latest.log` is a symlink: what does it point to?

### How it works (read after finishing)
```mermaid
flowchart TD
    A[make_hunt.sh] --> V{name valid?<br/>regex check}
    V -->|no| X[exit 2]
    V -->|yes| B[rm -rf old hunt, mkdir tree]
    B --> C[code = first 8 chars of sha256 of 'treasure-name']
    C --> D[write README + hidden clue]
    D --> E[depths: 4 files, biggest has clue 3]
    E --> F[logs: 500 generated lines, line 317 holds the code]
    F --> G[archive: decoy + symlink]
    G --> H[check.sh stores only the HASH of the code]
```
- `set -euo pipefail`: stop on any error, undefined variable or failing pipe. Safer scripts.
- The name is validated with a regex before `rm -rf` runs: never delete a path built from unchecked input.
- `head -c N /dev/zero | tr '\0' 'x'`: `/dev/zero` outputs endless zero bytes; `head` limits to N bytes; `tr` converts NUL bytes into printable characters. This builds files of specific size.
- The secret is derived with `sha256sum`: deterministic for a name, so the hunt is reproducible. `check.sh` embeds only the hash of the code, so reading `check.sh` does not reveal the code (a hash cannot be reversed easily).
- The here-doc `<<'EOF'` (quoted) writes text literally with no variable expansion; the unquoted `<<EOF` for `check.sh` expands `$code_hash` while writing, and `\$` escapes the variables that should be evaluated later.
- `seq 1 500` loops; `printf '%02d'` zero-pads; line 317 is replaced with the secret.
- `ln -s ../logs/app.log archive/latest.log` creates a symlink with a relative target.

## Part 2: System report

### Run
```bash
bash sysreport.sh                 # to screen
bash sysreport.sh report.txt      # to screen and file (tee)
```

### How it works
- `section()` is a small function for headings: functions avoid repetition.
- `report()` groups all output so that one `tee` can send it to both screen and file.
- Data sources: `uname` (kernel), `/etc/os-release` (distro), `uptime -p`, `nproc` (cores), `/proc/cpuinfo` and `/proc/loadavg` (kernel exposes info as files), `free -h` (memory), `df -h /` (disk), `du ... | sort -rh | head` (largest folders), `ps --sort=-%mem` (processes), `nvidia-smi` if present (GPU).
- `command -v nvidia-smi` checks if a tool exists without running it.
- `|| true` stops `set -e` from killing the script when an optional command fails.

## Tasks to extend (pick at least two)
1. Add a section listing listening ports (`ss -tulpn`).
2. Make the hunt harder: add a clue that requires `find -name`, one that requires `find -mtime`, and one that needs `cut`/`awk`.
3. Add `--help` and `--json` options to `sysreport.sh` (JSON via `jq -n`).
4. Add a function that warns if disk usage > 80% or memory free < 10%.
5. Create a cron entry (module 02) that saves a report daily into `~/reports/YYYY-MM-DD.txt`.

## Acceptance checklist
- [ ] Solved the hunt without a file manager
- [ ] Can explain every line of `make_hunt.sh` in your own words
- [ ] `sysreport.sh` runs without errors; you understand each section's source
- [ ] At least two extension tasks done
- [ ] Both scripts pass `shellcheck`

## Reflection
Which commands did you reach for? Add three to your own cheatsheet.
