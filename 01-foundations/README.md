# 01 - Foundations: Systems, Networking, Tooling, Python & Software Engineering

Six core modules that take you from terminal & OS fundamentals to production-grade Python software engineering. Linux administration & operations has moved to [10-devops-mlops/01-linux-operations](../10-devops-mlops/01-linux-operations/notes.md); Mathematics, Classical ML, and Deep Learning now live in dedicated tracks [02-mathematics-for-ai](../02-mathematics-for-ai/README.md), [03-classical-ml](../03-classical-ml/README.md), and [04-deep-learning](../04-deep-learning/README.md).

## Module layout

| File | Purpose | When to use |
|---|---|---|
| `README.md` | Module overview and asset index | Start here |
| `notes.md` | Detailed explanations with examples and diagrams | First pass; re-read later |
| `cheatsheet.md` | One-page quick reference | While coding; print it |
| `worksheet.md` | Concept questions, hands-on tasks, debugging challenges | After the notes; no peeking at solutions |
| `solutions.md` (+ `solutions_code.py` where code is involved) | Answers and explanations; runnable reference code | After you attempted the worksheet |
| `mini-project/` | A complete project: README (how it works), code, tests, extensions | After the worksheet |

## Modules

```mermaid
flowchart TD
    M1[01 Computer Systems & OS] --> M2[02 Networking Fundamentals]
    M1 --> M3[03 Git, Shell & Tooling]
    M3 --> M4[04 Python Programming]
    M4 --> M5[05 Python Scientific Computing]
    M4 --> M6[06 Software Engineering]
    M2 --> M6
    M5 --> MATH[02 Mathematics for AI]
    M6 --> APIS[09 APIs & Backend]
```

| # | Module | Notes | Cheatsheet | Worksheet | Solutions | Mini-project |
|---|---|---|---|---|---|---|
| 01 | Computer Systems & OS | [notes](01-computer-systems-and-os/notes.md) | [sheet](01-computer-systems-and-os/cheatsheet.md) | [ws](01-computer-systems-and-os/worksheet.md) | [sol](01-computer-systems-and-os/solutions.md) | [MP1](01-computer-systems-and-os/mini-project/README.md): treasure hunt + system report |
| 02 | Networking Fundamentals | [notes](02-networking-fundamentals/notes.md) | [sheet](02-networking-fundamentals/cheatsheet.md) | [ws](02-networking-fundamentals/worksheet.md) | [sol](02-networking-fundamentals/solutions.md) | [MP5](02-networking-fundamentals/mini-project/README.md): echo + HTTP server from sockets |
| 03 | Git, Shell & Tooling | [notes](03-git-shell-and-tooling/notes.md) · [git](03-git-shell-and-tooling/git-github/notes.md) | [sheet](03-git-shell-and-tooling/cheatsheet.md) | [ws](03-git-shell-and-tooling/worksheet.md) | [sol](03-git-shell-and-tooling/solutions.md) | [MP3](03-git-shell-and-tooling/mini-project/README.md) · [MP4](03-git-shell-and-tooling/git-github/mini-project/README.md) |
| 04 | Python Programming | [notes](04-python-programming/notes.md) | [sheet](04-python-programming/cheatsheet.md) | [ws](04-python-programming/worksheet.md) | [sol](04-python-programming/solutions.md) | [MP6](04-python-programming/mini-project/README.md): todo CLI |
| 05 | Python Scientific Computing | [notes](05-python-scientific-computing/notes.md) | [sheet](05-python-scientific-computing/cheatsheet.md) | [ws](05-python-scientific-computing/worksheet.md) | [sol](05-python-scientific-computing/solutions.md) | [MP7](05-python-scientific-computing/mini-project/README.md): sales EDA |
| 06 | Software Engineering | [notes](06-software-engineering/notes.md) | [sheet](06-software-engineering/cheatsheet.md) | [ws](06-software-engineering/worksheet.md) | [sol](06-software-engineering/solutions.md) | [MP8](06-software-engineering/mini-project/README.md): healthwatch package |

All mini-projects are indexed in [../12-projects/00-mini-projects/](../12-projects/00-mini-projects/). Legacy ML/DL/Math mini-project is archived at [MP9-ml-dl-math-legacy](../12-projects/00-mini-projects/MP9-ml-dl-math-legacy/mini-project/README.md).

## Extra material

- [study-plan.md](study-plan.md): session-by-session order of work with checkpoints
- [glossary.md](glossary.md): terms used across all modules
- [resources.md](resources.md): books and courses worth using (free ones marked)

## How to study (the loop)

```mermaid
flowchart LR
    R[Read notes: 1 section] --> T[Type every example]
    T --> W[Do matching worksheet items]
    W --> C[Check solutions, note gaps in TIL.md]
    C --> M[Mini-project]
    M --> E[Extend: do 1 extension task]
    E --> N[Next module]
```

Rules:
1. Type commands; do not copy-paste during the first pass.
2. Predict the output before you run something.
3. When stuck, read the error message fully, then `man`/`--help`, then search.
4. Put every mini-project in its own Git repo once you have finished module 04. Before that, keep them in folders.
5. Record every mistake in `TIL.md`; revisit weekly.

## Setup (once)
- Linux (Ubuntu) or WSL2; macOS is fine for most things.
- VS Code with Python, GitLens, ShellCheck extensions.
- GitHub account with 2FA and an SSH key (module 04 walks through it).
- Install: `git`, `python3`, `python3-venv`, `python3-pip`, `curl`, `jq`, `tmux`, `tree`, `netcat`, `shellcheck`, `make`, `build-essential`.

```bash
sudo apt update && sudo apt install -y git python3 python3-venv python3-pip curl jq tmux tree netcat-openbsd shellcheck make build-essential
```
Python projects use their own virtual environment (`python3 -m venv .venv`); each mini-project README lists its dependencies.

## Verification status
The code in every mini-project was executed while writing these materials: shell scripts (MP1-MP3), Python tests (MP5-MP9: 11 + 14 + 9 + 14 + 22 tests), reference solutions (`solutions_code.py` in modules 06-09, all assertions pass). Exception: MP4 (Git Lab) could only be syntax-checked because `git` was not installed on the authoring machine; run it and fix anything that misbehaves.
