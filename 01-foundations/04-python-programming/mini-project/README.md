# MP6 - Todo CLI (argparse + JSON)

**Module:** 06 Python basics | **Needs:** Python 3.10+ (standard library only)

## Goal
Build a real command-line tool that exercises everything from the module: data types, functions, dataclasses, files, JSON/CSV, exceptions, `argparse` sub-commands, exit codes, and unit tests. The design separates **pure logic** from **I/O**, which makes the code easy to test and extend.

## Files
| File | Purpose |
|---|---|
| `todo.py` | the whole tool: model, storage, logic, CLI |
| `test_todo.py` | 14 unit tests (logic, storage and CLI end-to-end) |

## Run
```bash
cd mini-project
python3 todo.py add "Write report" --priority high --due 2030-01-31 --tag work
python3 todo.py add "Buy milk" -t home
python3 todo.py list
python3 todo.py list --pending --tag work
python3 todo.py done 2
python3 todo.py edit 1 --title "Write final report" --due none
python3 todo.py stats
python3 todo.py export tasks.csv
python3 todo.py rm 2
export TODO_FILE=/tmp/mytodo.json     # choose a different data file (or use --file)
python3 -m unittest -v                # run tests
```
Exit codes: `0` success, `1` user-facing error (message on stderr), `2` bad command-line usage (argparse).

## How it works

```mermaid
flowchart LR
    ARGV[command line] --> P[argparse parser<br/>build_parser]
    P --> M[main: parse, catch TodoError]
    M --> R[run: dispatch on args.cmd]
    R --> L[(Store.load<br/>JSON -> Task objects)]
    R --> F[pure functions<br/>add_task, filter_tasks, sort_tasks, stats]
    F --> S[(Store.save<br/>atomic write)]
    R --> O[print to stdout]
    M -->|TodoError| E[stderr + exit 1]
```

### Layers (and why)
| Layer | Code | Lesson |
|---|---|---|
| Model | `@dataclass Task` | data + small behaviour (`is_overdue`); defaults via `field(default_factory=...)` |
| Storage | `Store.load/save` | JSON file; `save` writes a temp file then `os.replace`: **atomic**, so a crash never leaves a half-written file |
| Logic | `add_task`, `set_done`, `filter_tasks`, `sort_tasks`, `stats` | pure functions on lists of tasks: no printing, no files, trivial to unit test |
| CLI | `build_parser`, `run`, `main` | `argparse` sub-commands; translating exceptions to exit codes |

### Details worth studying
- **Validation at the boundary**: `add_task` checks title/priority; `parse_due` converts any date to `YYYY-MM-DD` using `date.fromisoformat`.
- **Custom exception** `TodoError` = "user mistake"; `main` catches only that and prints `error: ...` to **stderr** with exit code 1. Programming bugs still raise tracebacks (not hidden).
- **IDs**: `max(ids, default=0) + 1`, so the id of a deleted *last* task is not reused in the same session because the max is recomputed from remaining tasks. (Is that what you want? See extension 3.)
- **Normalised tags**: lower-cased, stripped, de-duplicated with a set, then sorted: deterministic output.
- **Sorting key**: tuple `(done, priority rank, due date, id)`: Python compares tuples element by element, so one `sorted` call expresses a multi-level sort. Missing dates use `"9999-12-31"` to sort last.
- **Overdue flag** is computed (not stored): derived data should not be persisted.
- **Testing the CLI** without a subprocess: `main(argv)` accepts a list and returns an exit code; tests capture output using `contextlib.redirect_stdout/stderr`. Each test uses a fresh `TemporaryDirectory`.
- **CSV export** uses `csv.writer` so commas and quotes are escaped correctly (see `test_export_csv`).

## Tasks
Core:
1. Read `todo.py` top to bottom and annotate unfamiliar constructs; then run each command above.
2. Add a `--due-before DATE` filter to `list` (with a test).
3. Add priority aliases `-p h|n|l` (via `choices` and a mapping) and a test.
4. Add colour output (ANSI codes) only when stdout is a TTY (`sys.stdout.isatty()`).

Extensions (pick 2):
1. **Undo history**: keep the previous version of the file as `todo.json.bak` on each save.
2. **Recurring tasks**: `--repeat weekly` re-creates the task with a new due date when completed.
3. **Stable IDs**: store a `next_id` counter in the JSON (top-level object `{"next_id": 7, "tasks": [...]}`) with a migration from the old format.
4. **Subtasks** or dependencies between tasks.
5. **SQLite backend**: implement `SqliteStore` with the same `load/save` interface and switch with `--backend sqlite`.
6. **Package it**: `pyproject.toml` with a `[project.scripts] todo = "todo:main"` entry point; install with `pip install -e .`.
7. **Type checking**: run `mypy --strict todo.py` and fix findings.
8. **Interactive mode** using `cmd.Cmd` or a simple REPL loop.
9. **Sync**: export/import JSON to a GitHub gist via API (use a token from an env variable).

## Acceptance checklist
- [ ] All tests pass; you added tests for every new feature
- [ ] You can explain why logic is separated from I/O
- [ ] You can explain why saving uses temp file + `os.replace`
- [ ] Errors go to stderr with non-zero exit codes
- [ ] The code is formatted/linted (`ruff check . && ruff format .`)

## Troubleshooting
| Problem | Fix |
|---|---|
| `ModuleNotFoundError: todo` when running tests | run from the `mini-project` directory |
| `corrupt` error | the JSON file was edited by hand; fix or delete it |
| Dates rejected | use ISO format `YYYY-MM-DD` |
| Different data file than expected | check `--file` and `$TODO_FILE` |
