# Study Plan (Session-Based)

A session is one focused sitting. Do not rush; move on when the checkpoint is satisfied, not when a date arrives. Section numbers refer to each module's `notes.md`.

| Session | Module | Do | Checkpoint (you can...) |
|---|---|---|---|
| 1 | 01 Terminal and OS | Notes 1-4 (hardware, OS, processes, memory) | explain what happens when `python app.py` runs |
| 2 | 01 | Notes 5-12 (files, shell, env, streams, data, safety); cheatsheet | use Ctrl+R, Tab, pipes, exit codes |
| 3 | 01 | Worksheet; MP1 | complete the treasure hunt; read `sysreport.sh` output |
| 4 | 02 Linux | Notes 1-5 (hierarchy, files, search, text tools, permissions) | `chmod 600` a key and explain why |
| 5 | 02 | Notes 6-10 (processes, packages, monitoring, disks, SSH) | find and stop the process on port 8000 |
| 6 | 02 | Notes 11-15; worksheet; MP2 | `setup.sh` runs twice with no `[change]` lines |
| 7 | 03 Shell scripting | Notes 1-6 (anatomy, variables, tests, loops, functions) | write a script with options and error handling |
| 8 | 03 | Notes 7-15 (I/O, traps, arrays, debugging, Makefile); worksheet | ShellCheck-clean scripts |
| 9 | 03 | MP3 | `bash tests/tests.sh` passes; read the report |
| 10 | 04 Git and GitHub | Notes 1-6 (model, setup, cycle, ignore, branches, merge) | draw the graph from `git log --graph` |
| 11 | 04 | Notes 7-12 (rebase, remotes, PRs, undo, workflows, tags) | recover a lost commit with reflog |
| 12 | 04 | Notes 13-16; worksheet; MP4 | solve all Git Lab scenarios |
| 13 | 05 Networking | Notes 1-5 (layers, IP, ports, DNS, HTTP) | explain a URL request end to end |
| 14 | 05 | Notes 6-13 (TLS, proxies, security, tools); worksheet | diagnose "connection refused" vs timeout |
| 15 | 05 | MP5 | raw-socket HTTP server answers `curl`; tests pass |
| 16 | 06 Python basics | Notes 1-6 (setup, types, strings, control flow, structures, functions) | solve 10 small problems |
| 17 | 06 | Notes 7-11 (modules, files, errors, OOP, Pythonic tools) | write a class, a generator and a decorator |
| 18 | 06 | Notes 12-16; worksheet; MP6 | todo CLI tests pass; explain the layers |
| 19 | 07 Python data stack | Notes 1-4 (Jupyter, NumPy, pandas, loading and cleaning) | vectorise a loop; clean a messy table |
| 20 | 07 | Notes 5-9 (transform, aggregate, visualise, EDA, statistics); worksheet | produce 5 meaningful charts |
| 21 | 07 | Notes 10-13; MP7 | regenerate the report from raw data in one command |
| 22 | 08 Software engineering | Notes 1-6 (packaging, deps, types, pydantic, pytest, tooling) | typed function with tests |
| 23 | 08 | Notes 7-12 (logging, errors, concurrency, asyncio, design, performance) | 50 concurrent tasks with a limit and retries |
| 24 | 08 | Notes 13-15; worksheet; MP8 | `make check` green; explain injected dependencies |
| 25 | 09 ML, DL and math | Notes 1-6 (problem, math, optimisation, classical ML, generalisation, metrics) | explain train/val/test, overfitting, metrics |
| 26 | 09 | Notes 7-12 (features, backprop, training, architectures, embeddings, LLMs) | explain attention and backprop at a high level |
| 27 | 09 | Notes 13-16; worksheet; MP9 | tests pass; derive softmax cross-entropy gradient |

## After finishing
Move on to `02-data`, `06-apis-backend` and `07-devops-mlops/docker`, then project P01 in `09-projects`.

## Spaced review
- After each module: redo five worksheet questions after 3 days and again after 10 days.
- Weekly: scan your `TIL.md`; turn recurring mistakes into cheatsheet entries.

## Sanity checkpoints
```mermaid
flowchart LR
    A[After 03: can automate tasks on Linux] --> B[After 04: can collaborate on code]
    B --> C[After 06: can write programs]
    C --> D[After 08: can ship tested, typed code]
    D --> E[After 09: can reason about ML models]
```
