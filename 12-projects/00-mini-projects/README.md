# Foundation Mini-Projects (MP1 to MP9)

One complete mini-project per foundation module. Each lives next to its notes (so the context is fresh), has a README that explains **how it works**, working code, tests where applicable, tasks and extensions, and an acceptance checklist.

```mermaid
flowchart LR
    MP1[MP1 Terminal hunt<br/>+ system report] --> MP2[MP2 Dev machine setup<br/>+ health check]
    MP2 --> MP3[MP3 Log analyser in Bash]
    MP2 --> MP4[MP4 Git Lab]
    MP2 --> MP5[MP5 Sockets: echo + HTTP server]
    MP3 --> MP6[MP6 Todo CLI]
    MP4 --> MP6
    MP6 --> MP7[MP7 Sales EDA]
    MP6 --> MP8[MP8 healthwatch package]
    MP5 --> MP8
    MP7 --> MP9[MP9 ML from scratch]
    MP8 --> MP9
    MP8 --> P01[P01 Dockerised ML API]
    MP9 --> P01
```

| # | Project | Module | Tech | Verified here |
|---|---|---|---|---|
| MP1 | [Terminal treasure hunt + system report](../../01-foundations/01-computer-systems-and-os/mini-project/README.md) | 01 Terminal and OS | bash, coreutils | ran: hunt solvable, report works |
| MP2 | [Idempotent dev-machine setup + health check](../../10-devops-mlops/01-linux-operations/mini-project/README.md) | 02 Linux | bash, apt, awk | ran: dry-run, repeat run, exit codes |
| MP3 | [Access-log analyser](../../01-foundations/03-git-shell-and-tooling/mini-project/README.md) | 03 Shell scripting | bash, awk, make | 12 tests pass |
| MP4 | [Git Lab (8 scenarios with checker)](../../01-foundations/03-git-shell-and-tooling/git-github/mini-project/README.md) | 04 Git and GitHub | bash, git | syntax-checked only (git not installed on the authoring machine) |
| MP5 | [Raw-socket echo and HTTP server](../../01-foundations/02-networking-fundamentals/mini-project/README.md) | 05 Networking | Python sockets | 11 tests pass |
| MP6 | [Todo CLI](../../01-foundations/04-python-programming/mini-project/README.md) | 06 Python basics | argparse, JSON, dataclasses | 14 tests pass |
| MP7 | [Sales EDA pipeline](../../01-foundations/05-python-scientific-computing/mini-project/README.md) | 07 Python data stack | pandas, NumPy, Matplotlib | 9 tests pass |
| MP8 | [healthwatch: async, typed, packaged](../../01-foundations/06-software-engineering/mini-project/README.md) | 08 Software engineering | asyncio, httpx, pydantic, pytest, mypy, ruff | 14 tests, mypy strict, ruff clean |
| MP9 | [ML from scratch](../../12-projects/00-mini-projects/MP9-ml-dl-math-legacy/mini-project/README.md) | 09 ML, DL and math | NumPy, scikit-learn (cross-check) | 22 tests pass |

## How to work through a mini-project
1. Read the project README top to bottom before running anything.
2. Run it; predict output first.
3. Read the code with the "How it works" section next to it.
4. Break something deliberately; observe which test or check fails.
5. Do the **core tasks**, then at least two **extensions**.
6. Put the project in its own Git repo (after MP4) with a README of your own words and a short "what I learned / what broke" log.
7. Tick the acceptance checklist; record it in `10-learning-plan/progress-tracker.md`.

## Portfolio tips
- Keep each repo small, tested, documented with a diagram.
- Add a CI workflow (MP8 has an example) and a badge.
- In the README, describe trade-offs you chose and alternatives you rejected.
