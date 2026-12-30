# MP3 - Access-Log Analyser in Bash

**Module:** 03 Shell scripting | **Needs:** bash, awk, sort, uniq (and `make`, `shellcheck` optional)

## Goal
Build a command-line tool that turns a raw web server access log into a readable report: traffic, status codes, top clients and paths, slowest endpoints, latency percentiles, hourly load and error hotspots. You also write a tiny test harness and a Makefile.

## Files
| File | Purpose |
|---|---|
| `gen_log.sh` | creates a realistic synthetic log (deterministic by seed) |
| `analyse.sh` | the analyser (options, validation, stdin support, report sections) |
| `tests/fixture.log` | a 6-line log whose results you can verify by hand |
| `tests/tests.sh` | assertion-based tests of the analyser |
| `Makefile` | `make log`, `report`, `test`, `lint`, `clean` |

## Run
```bash
cd mini-project
bash gen_log.sh 20000 42 > access.log        # or: make log
bash analyse.sh access.log                    # or: make report
bash analyse.sh -n 10 access.log
cat access.log | bash analyse.sh -            # stdin
bash tests/tests.sh                           # or: make test
```

## Log format
```
10.0.0.1 - - [15/Jan/2025:10:00:01 +0000] "GET /api/items HTTP/1.1" 200 512 "-" "curl/8.0" 0.120
 $1                $4                         $6    $7         $8     $9  $10          $NF
 ip           date:time (fields split on spaces)  method path   proto status bytes   request time
```
Because awk splits on whitespace, the quoted request line spans `$6 $7 $8`; the status is `$9`; the last field `$NF` is request time (seconds).

## How it works

```mermaid
flowchart TD
    A[parse options with getopts] --> B[validate TOP, args, file readable/non-empty]
    B --> C{FILE is -?}
    C -->|yes| D[copy stdin to mktemp file, trap cleanup]
    C -->|no| E[use file directly]
    D --> F[run report functions]
    E --> F
    F --> S[summary]
    F --> T[status table]
    F --> U[top ips / paths]
    F --> V[slowest paths]
    F --> W[latency percentiles]
    F --> X[hourly histogram]
    F --> Y[5xx by path]
```

### Techniques used (each is a lesson)
| Technique | Where | Why |
|---|---|---|
| `getopts` + `shift $((OPTIND-1))` | top of `analyse.sh` | proper option parsing |
| Input validation with regex `=~` | `TOP`, `gen_log` args | fail early with exit code 2 |
| `mktemp` + `trap ... EXIT` | stdin mode | no stale temp files |
| Small functions per report section | `summary`, `top_ips`, ... | readable, reorderable |
| `export LC_ALL=C` | start | deterministic sort order and faster sorting |
| Frequency table pipeline `sort | uniq -c | sort -nr` | top IPs/paths | classic idiom |
| `awk 'NR <= t'` instead of `head` | top-N | avoids SIGPIPE (exit 141) under `pipefail` |
| Associative arrays in awk | `c[$9]++`, `s[$7] += $NF` | group-by without a database |
| Percentiles via sorted array | `latency()` | sort numerically then index at `NR * 0.95` |
| Text histogram | `hourly()` | scale counts to max bar width of 40 |
| Fixture-based tests | `tests/` | known input, known output |

### The percentile idea
Sort all request times ascending as `a[1..N]`. The p95 is the value at index `int(N * 0.95)`: 95% of requests were at most that slow. Averages hide slow tails; percentiles show them.

### The generator
`gen_log.sh` uses a single `awk` program with a seed (`srand(seed)`) so you can reproduce the same log. It picks paths by weight, skews IP choice (`rand() * rand()`), assigns status codes with chosen probabilities, makes `/api/report` slow and 5xx responses slower, and spreads timestamps with a sine curve so traffic peaks at midday. Changing the weights lets you create other scenarios (an attack from one IP, an outage with many 503s).

## Tasks
Core:
1. Generate a log and read the report; identify the busiest hour, the slowest path, and the error-prone path.
2. Verify `tests/fixture.log` results by hand using only `awk`/`sort`/`uniq`, then run the tests.
3. Add a new report section: **Top user agents** (parse the agent field: it is `$(NF-1)`).

Extensions (pick 2):
- Add `-s STATUS` to filter all sections by a status prefix (e.g. `5`).
- Add `--since HH:MM`/`--until HH:MM` filters.
- Add a **bot detector**: IPs with more than X requests per minute (awk on minute buckets).
- Add `--json` output using `jq -n` or `printf`.
- Write a `watch.sh` that runs the analyser on the last 1000 lines every 10 seconds (`tail -n 1000`).
- Add a `make lint` pass and fix all ShellCheck findings.
- Add a test that fails when the percentile calculation is wrong (use a log with exactly 100 lines of times 0.001..0.100).

## Acceptance checklist
- [ ] `bash tests/tests.sh` passes
- [ ] Works from a file and from stdin; clear error + exit code for missing/empty file or bad option
- [ ] ShellCheck clean
- [ ] You can explain each awk one-liner in the script
- [ ] At least one new report section and one extension added with a test

## Troubleshooting
| Problem | Reason / fix |
|---|---|
| Report shows zeros | log format differs; check which field is the status (`awk '{print $9}'`) |
| `make: command not found` | `sudo apt install make` (included in `build-essential`) |
| Script exits with 141 | `head` closed a pipe under `pipefail`; use `awk 'NR<=n'` |
| Numbers differ from `wc -l` | blank lines or CRLF endings: `tr -d '\r'` first |
