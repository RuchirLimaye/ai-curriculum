# MP2 - Idempotent Dev-Machine Setup and Health Check

**Module:** 02 Linux | **Prerequisite:** notes + worksheet | **Needs:** Ubuntu/Debian (or WSL2). Use a VM or fresh WSL instance if possible.

## Goal
Automate "turn a blank machine into my dev machine" with a script that is **safe to run repeatedly**, then write a **health check** that other tools (cron, CI) can use via exit codes.

## Files
| File | Purpose |
|---|---|
| `setup.sh` | installs packages, creates directories, manages ssh key and a block in `~/.bashrc` |
| `packages.txt` | list of apt packages (comments allowed) |
| `bashrc_block.sh` | aliases/env inserted between markers in `.bashrc` |
| `health.sh` | checks disk, memory, load, failed services, ports, GPU temperature; returns 0/1/2 |

## Run
```bash
cd mini-project
bash setup.sh --dry-run            # see what would happen
bash setup.sh --skip-apt --home /tmp/fakehome   # safe test without touching your real home
bash setup.sh                      # real run (asks for sudo password when installing)
bash setup.sh                      # run again: no [change] lines should appear
bash health.sh --ports 22,8000
echo "exit code: $?"
```

## How it works

### Idempotency
Idempotent = running N times has the same final state as running once. The pattern for every step is **check state, then change only if needed**.

```mermaid
flowchart TD
    S[step: ensure X] --> C{X already in desired state?}
    C -->|yes| OK[log ok, do nothing]
    C -->|no| CH[log change, apply]
    CH --> V[(desired state)]
    OK --> V
```

| Helper | Check | Change |
|---|---|---|
| `ensure_dir` | `[[ -d dir ]]` | `mkdir -p`, then set mode |
| `ensure_pkg` | `dpkg -s pkg` succeeds? | `sudo apt-get install -y pkg` |
| `ensure_ssh_key` | key file exists? | `ssh-keygen` only in an interactive terminal; fixes permissions to 600 |
| `ensure_block` | markers found? | strips old block with `awk`, appends the new one |

### Dry-run
`run()` is a wrapper: with `--dry-run` it prints the command instead of executing. All state-changing commands go through it, which is a common safety pattern.

### Managed block in `.bashrc`
The script owns only the text between `# >>> dev-setup >>>` and `# <<< dev-setup <<<`. `awk` copies every line except those between the markers into a temp file; the new block is appended. Your own lines are untouched; editing `bashrc_block.sh` and re-running updates the block instead of duplicating it.

### Reading `packages.txt`
`while IFS= read -r line` reads lines safely; `${line%%#*}` strips comments; `${pkg//[[:space:]]/}` removes whitespace; empty lines are skipped.

### Health check design
```mermaid
flowchart LR
    A[Read /proc and df] --> B[Compare with thresholds]
    B --> C{level}
    C -->|OK| D[print or silent with --quiet]
    C -->|WARN| E[STATUS=1]
    C -->|FAIL| F[STATUS=2]
    E --> X[exit STATUS]
    F --> X
    D --> X
```
- Memory uses `MemAvailable` from `/proc/meminfo` (not "free").
- Load is normalised per core: `load1 / nproc`.
- Port check parses `ss -ltn` output.
- Exit codes make it usable in cron/CI: `bash health.sh --quiet || notify`.
- `set -uo pipefail` is used without `-e` on purpose: a failing check must be reported, not abort the script.

## Tasks
Core (required):
1. Run `--dry-run`, then run for real, then run again and show that nothing changes.
2. Add 3 packages to `packages.txt` and one alias to the bashrc block; re-run.
3. Schedule `health.sh --quiet` every 5 minutes with cron, logging to `~/reports/health.log`.

Extensions (choose 2):
- Add a `--uninstall` option that removes the managed block.
- Add a `flock` guard in the cron line to avoid overlaps.
- Add a check for the oldest uncleared file in `/tmp`, or for a service name passed via `--service`.
- Add JSON output (`--json`).
- Port the setup to Fedora (`dnf`) by detecting the package manager.

## Acceptance checklist
- [ ] Second run prints no `[change]` lines (only `[ok]`, `[skip]` and `[info]`)
- [ ] `--dry-run` changes nothing (verify with `ls`/`diff`)
- [ ] `health.sh` returns `2` when you ask for a port that is not listening
- [ ] Both scripts pass `shellcheck`
- [ ] You can explain idempotency and why exit codes matter

## Troubleshooting
| Problem | Fix |
|---|---|
| `sudo: a terminal is required` | run in a normal terminal, not through a pipe |
| apt lock held | wait for the other apt process |
| `ss: command not found` | `sudo apt install iproute2` |
| ssh key step skipped | stdin not a TTY; run `ssh-keygen` manually |
