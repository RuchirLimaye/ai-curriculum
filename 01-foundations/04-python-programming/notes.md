# 06 - Python Basics: Notes

Goal: from "never programmed" to writing clean, working Python programs: data types, control flow, functions, files, errors, classes, and the standard library. Module 08 continues with professional practices.

## Contents
1. Setup, running code, the REPL
2. Basics: values, variables, types, operators
3. Strings
4. Control flow
5. Data structures: list, tuple, dict, set
6. Functions
7. Modules, packages, imports
8. Files, paths, JSON, CSV, environment
9. Errors and debugging
10. Object-oriented programming
11. Pythonic tools: comprehensions, generators, decorators, context managers
12. Standard library tour
13. Working with APIs and the web
14. Complexity and performance basics
15. Style and common pitfalls
16. Learning path and practice

---

## 1. Setup, running code, the REPL

```bash
python3 --version
python3                      # REPL: >>> prompt, exit() or Ctrl+D
python3 script.py            # run a file
python3 -m venv .venv        # create virtual environment
source .venv/bin/activate    # (Windows: .venv\Scripts\activate)
pip install requests         # install into the venv
pip freeze > requirements.txt
deactivate
```
- A **virtual environment** isolates a project's packages. Always use one. `which python` should point into `.venv`.
- Faster modern tool: `uv` (`uv venv`, `uv pip install`, `uv run script.py`).
- Editors: VS Code with the Python extension; pick the interpreter (`Ctrl+Shift+P` > "Python: Select Interpreter"); use the debugger (breakpoints, step, inspect variables).
- Jupyter for exploration (module 07).
- Python is **indentation-sensitive** (4 spaces); a file is executed top to bottom; `#` comments; `"""docstrings"""` document functions.

## 2. Basics: values, variables, types, operators

```python
x = 42              # int
pi = 3.14159        # float
name = "Ada"        # str
ok = True           # bool
nothing = None      # NoneType
z = 3 + 4j          # complex (rare)

type(x); isinstance(x, int)
int("5"); float("3.2"); str(10); bool(0); list("abc")
```
Variables are **names bound to objects** (not boxes). `a = b` makes both names refer to the same object: matters for mutable objects.

| Operator | Meaning | Example |
|---|---|---|
| `+ - * /` | arithmetic (`/` always float) | `7 / 2 = 3.5` |
| `//` `%` | floor division, remainder | `7 // 2 = 3`, `7 % 2 = 1` |
| `**` | power | `2 ** 10 = 1024` |
| `== != < <= > >=` | comparison (chainable `1 < x < 5`) | |
| `and or not` | boolean logic (short-circuit) | |
| `in`, `not in` | membership | `"a" in "cat"` |
| `is`, `is not` | identity (same object) | `x is None` |
| `+= -= *=` | augmented assignment | |

**Truthiness**: falsy values are `False, None, 0, 0.0, "", [], {}, set(), ()`; everything else is truthy (`if items:`).
**Floats** are binary approximations: use `math.isclose(a, b)`, `decimal.Decimal` for money.
**Integers** have unlimited size. **Division by zero** raises `ZeroDivisionError`.
`print(x, y, sep=", ", end="")`, `input("prompt")` (always returns `str`), `f"{name} is {age:>3d} years, {ratio:.2%}"`.

## 3. Strings

Immutable sequences of Unicode characters.
```python
s = "Hello, World"
len(s); s[0]; s[-1]; s[0:5]; s[::2]; s[::-1]       # indexing & slicing [start:stop:step]
s.lower(); s.upper(); s.title(); s.strip(); s.lstrip(); s.rstrip()
s.split(", "); " ".join(["a", "b"]); s.replace("World", "Python")
s.startswith("He"); s.endswith("d"); s.find("o"); s.count("l")
s.isdigit(); s.isalpha(); s.isspace()
f"{x:05d} {y:.3f} {name!r} {x=}"                   # f-string formats, repr, debug
"line1\nline2"; r"raw\nstring"; """multi
line"""
```
- Concatenate many pieces with `"".join(...)` not `+=` in loops.
- Encoding: `"é".encode("utf-8")` -> bytes; `b"...".decode("utf-8")`. Always specify `encoding="utf-8"` when opening text files.
- Regular expressions: `import re; re.findall(r"\d+", text)`, `re.sub`, `re.compile`.

## 4. Control flow

```python
if score >= 90:
    grade = "A"
elif score >= 80:
    grade = "B"
else:
    grade = "C"
label = "pass" if score >= 50 else "fail"        # conditional expression

for i in range(5): ...                  # 0..4 ; range(2, 10, 3)
for idx, item in enumerate(items, start=1): ...
for a, b in zip(list1, list2): ...
for key, value in mapping.items(): ...
while condition:
    ...
    if bad: break
    if skip: continue
else:                                   # runs if loop wasn't broken (rare)
    ...

match command.split():                  # structural pattern matching (3.10+)
    case ["go", direction]: ...
    case ["quit"]: ...
    case _: ...
```
`pass` is a no-op placeholder. Avoid infinite loops: make sure the condition changes.

## 5. Data structures

| Type | Syntax | Ordered | Mutable | Duplicates | Use |
|---|---|---|---|---|---|
| `list` | `[1, 2, 3]` | yes | yes | yes | sequences, stacks |
| `tuple` | `(1, 2)` | yes | no | yes | fixed records, dict keys, multiple returns |
| `dict` | `{"a": 1}` | insertion order | yes | unique keys | lookup tables, records, JSON |
| `set` | `{1, 2}` | no | yes | no | membership, dedup, set algebra |
| `str` | `"abc"` | yes | no | yes | text |

```python
# list
a = [3, 1, 2]
a.append(4); a.extend([5, 6]); a.insert(0, 9); a.pop(); a.pop(0); a.remove(3)
a.sort(); a.sort(key=len, reverse=True); sorted(a); a.reverse()
a[1:3]; a[-1]; a.index(2); a.count(1); len(a); sum(a); min(a); max(a)

# dict
d = {"name": "Ada", "age": 36}
d["name"]; d.get("x", "default"); d["email"] = "a@b.c"; del d["age"]
d.keys(); d.values(); d.items(); "name" in d
d.setdefault("tags", []).append("x")
d | {"z": 1}; d.update(other); d.pop("name", None)
from collections import defaultdict, Counter, deque
counts = Counter("mississippi"); counts.most_common(2)
groups = defaultdict(list); groups["a"].append(1)

# set
s = {1, 2, 3}; s.add(4); s & t; s | t; s - t; s ^ t; s <= t
```
- **Mutability & aliasing**: `b = a` shares the list; copy with `a.copy()`, `a[:]`, `list(a)` (shallow) or `copy.deepcopy(a)` (nested).
- **Unpacking**: `x, y = (1, 2)`; `first, *rest = items`; `a, b = b, a`.
- **Nested structures**: list of dicts = JSON-like records.
- **Sorting**: `sorted(people, key=lambda p: (p["age"], p["name"]))`.
- Hashable (immutable) objects can be dict keys / set members.
- Lookups: `x in list` is O(n); `x in set`/`dict` is O(1) on average.

## 6. Functions

```python
def greet(name: str, greeting: str = "Hello", *args, sep: str = " ", **kwargs) -> str:
    """Return a greeting (docstring: what it does)."""
    return f"{greeting}{sep}{name}"

greet("Ada"); greet("Ada", greeting="Hi"); greet(*["Ada"], **{"greeting": "Yo"})
```
- **Parameters**: positional, keyword, defaults, `*args` (tuple of extras), `**kwargs` (dict of extras), keyword-only after `*`, positional-only before `/`.
- **Return**: no `return` means `None`; return multiple values as a tuple.
- **Scope (LEGB)**: Local, Enclosing, Global, Built-in. Use `global`/`nonlocal` sparingly.
- **Mutable default argument trap**:
  ```python
  def bad(x, bucket=[]):      # same list reused across calls!
      bucket.append(x); return bucket
  def good(x, bucket=None):
      bucket = [] if bucket is None else bucket
      bucket.append(x); return bucket
  ```
- **First-class functions**: pass functions as arguments (`map`, `filter`, `sorted(key=...)`), `lambda x: x * 2`, closures, `functools.partial`.
- **Recursion** has a depth limit (~1000); prefer loops or `functools.lru_cache` for memoisation.
- **Pure functions** (no side effects) are easier to test. Keep functions small, single-purpose, named with verbs.
- **Type hints** (`def f(x: int) -> str`) document intent; checked by mypy/pyright (module 08).

## 7. Modules, packages, imports

```python
import math
from pathlib import Path
import numpy as np                # alias
from collections import Counter

if __name__ == "__main__":        # run only when executed directly, not on import
    main()
```
- A **module** is a `.py` file; a **package** is a directory with `__init__.py` (namespace packages optional).
- Search order: current script directory, `PYTHONPATH`, installed packages (`site-packages`). Do not name your file like a library (`random.py`, `requests.py`) - it shadows it.
- Relative imports inside packages: `from .utils import helper`.
- Avoid circular imports by restructuring or importing inside functions.
- `pip` installs third-party packages from PyPI; pin versions (`requests==2.32.3`) for reproducibility.

## 8. Files, paths, JSON, CSV, environment

```python
from pathlib import Path
p = Path("data") / "notes.txt"
p.parent.mkdir(parents=True, exist_ok=True)
p.write_text("hello\n", encoding="utf-8"); p.read_text(encoding="utf-8")
p.exists(); p.is_file(); p.suffix; p.stem; p.name; Path.home(); list(Path(".").glob("**/*.py"))

with open(p, "r", encoding="utf-8") as f:       # always use "with": closes the file
    for line in f:                              # iterate lazily line by line
        print(line.rstrip("\n"))
with open("out.txt", "a", encoding="utf-8") as f:
    f.write("more\n")                           # modes: r, w (truncate!), a, x, b

import json
data = json.loads('{"a": 1}'); text = json.dumps(data, indent=2, ensure_ascii=False)
with open("d.json") as f: obj = json.load(f)
with open("d.json", "w") as f: json.dump(obj, f, indent=2)

import csv
with open("t.csv", newline="") as f:
    for row in csv.DictReader(f): print(row["name"])
with open("o.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["a", "b"]); w.writeheader(); w.writerow({"a": 1, "b": 2})

import os
os.environ.get("API_KEY"); os.getenv("HOME", "default")
import sys; sys.argv; sys.exit(1); sys.stdin; sys.stderr
import argparse   # command-line interfaces
```
- Use `pathlib` rather than string paths; `shutil` for copy/move/rmtree; `tempfile` for temp files.
- Atomic writes: write to a temp file in the same directory then `os.replace()`.
- Other formats: YAML (`pyyaml`), TOML (`tomllib` read-only in 3.11+), pickle (**never unpickle untrusted data**), Parquet (module 07).

## 9. Errors and debugging

```python
try:
    value = int(text)
    result = 10 / value
except ValueError as e:
    print(f"not a number: {e}")
except ZeroDivisionError:
    print("cannot divide by zero")
except (KeyError, IndexError):
    ...
else:
    print("no error")            # runs only if no exception
finally:
    cleanup()                    # always runs

raise ValueError("bad input")
raise RuntimeError("failed") from original_exc      # exception chaining

class ConfigError(Exception):
    """Raised when configuration is invalid."""
```
- Exception hierarchy: `BaseException` > `Exception` > `ValueError`, `TypeError`, `KeyError`, `IndexError`, `FileNotFoundError` (an `OSError`), `ZeroDivisionError`, `AttributeError`, `ImportError`, `RuntimeError`, `StopIteration`...
- **Catch specific exceptions**; avoid bare `except:`; do not silently swallow errors; let unexpected errors surface.
- EAFP ("easier to ask forgiveness than permission") is idiomatic: try then handle, rather than many pre-checks.
- **Reading a traceback**: read from the bottom (exception type and message), then upward to find your code's line.
- **Debugging tools**: `print`/`logging`; `breakpoint()` (pdb: `n`, `s`, `c`, `p var`, `l`, `q`); VS Code debugger; `python -X dev`; `assert cond, "message"` for invariants (not for input validation).
- **Logging** (preferred over print for programs):
  ```python
  import logging
  logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
  log = logging.getLogger(__name__); log.info("started"); log.exception("failed")  # includes traceback
  ```
- Common errors: `NameError` (typo/undefined), `TypeError` (wrong type, e.g. `"a" + 1`), `IndexError`, `KeyError`, `AttributeError` (`NoneType has no attribute` = a function returned None), `IndentationError`, `ModuleNotFoundError` (wrong venv/not installed), `UnicodeDecodeError` (wrong encoding), `RecursionError`.

## 10. Object-oriented programming

```python
from dataclasses import dataclass, field

class Account:
    interest = 0.02                          # class attribute (shared)

    def __init__(self, owner: str, balance: float = 0.0) -> None:
        self.owner = owner                   # instance attributes
        self._balance = balance              # leading _ = "internal" by convention

    @property
    def balance(self) -> float:              # read-only attribute
        return self._balance

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("amount must be positive")
        self._balance += amount

    def __repr__(self) -> str:               # developer-friendly string
        return f"Account({self.owner!r}, {self._balance})"

    def __eq__(self, other): return isinstance(other, Account) and self.owner == other.owner
    def __lt__(self, other): return self._balance < other._balance

    @classmethod
    def from_dict(cls, d): return cls(d["owner"], d["balance"])
    @staticmethod
    def is_valid_owner(name): return bool(name.strip())

class Savings(Account):                      # inheritance
    def __init__(self, owner, balance=0.0, rate=0.03):
        super().__init__(owner, balance)
        self.rate = rate

@dataclass
class Point:                                  # auto __init__, __repr__, __eq__
    x: float
    y: float = 0.0
    tags: list[str] = field(default_factory=list)   # never use a mutable default directly

@dataclass(frozen=True, order=True)           # immutable + comparable
class Version: major: int; minor: int
```
Concepts: **encapsulation** (hide internals behind methods), **inheritance** ("is-a"), **composition** ("has-a", often better), **polymorphism** (same interface, different behaviour; duck typing: "if it quacks"), **abstract base classes** (`abc.ABC`), **protocols** (module 08). Dunder methods: `__init__`, `__repr__`, `__str__`, `__len__`, `__iter__`, `__getitem__`, `__contains__`, `__call__`, `__enter__/__exit__`, `__eq__`, `__hash__`, comparison methods, `__add__`.
Prefer **composition over inheritance**, small classes, and plain functions/dataclasses when no behaviour is needed. `enum.Enum` for fixed choices.

## 11. Pythonic tools

```python
squares = [x * x for x in range(10) if x % 2 == 0]       # list comprehension
lookup = {w: len(w) for w in words}                      # dict comprehension
unique = {x.lower() for x in items}                      # set comprehension
total = sum(x * x for x in range(10))                    # generator expression (lazy)

def read_chunks(path, size=1024):                        # generator: yields lazily
    with open(path, "rb") as f:
        while chunk := f.read(size):                     # walrus operator
            yield chunk

import itertools, functools, collections
itertools.chain, itertools.islice, itertools.groupby, itertools.product, itertools.batched (3.12)
functools.lru_cache(maxsize=None)

def timed(fn):                                           # decorator
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        import time; t = time.perf_counter()
        try: return fn(*args, **kwargs)
        finally: print(f"{fn.__name__} took {time.perf_counter() - t:.3f}s")
    return wrapper

from contextlib import contextmanager
@contextmanager
def cd(path):                                            # context manager
    import os; old = os.getcwd(); os.chdir(path)
    try: yield
    finally: os.chdir(old)
```
- **Iterables vs iterators**: an iterable has `__iter__`; an iterator has `__next__` and is consumed once.
- Generators keep memory flat for large data (streaming file lines, API pages, batches).
- Built-ins to know: `len, sum, min, max, sorted, reversed, enumerate, zip, map, filter, any, all, abs, round, divmod, isinstance, getattr, hasattr, vars, dir, help, id, type, repr, range, iter, next`.
- Readability beats cleverness: if a comprehension needs more than one condition and a nested loop, use a loop.

## 12. Standard library tour

| Need | Module |
|---|---|
| dates/times | `datetime` (`datetime.now(timezone.utc)`, `timedelta`, `strftime`/`isoformat`), `zoneinfo`, `time` |
| math/stats | `math`, `statistics`, `random` (seed with `random.seed(1)`), `secrets` (security-grade randomness), `decimal`, `fractions` |
| text/regex | `re`, `string`, `textwrap`, `difflib`, `unicodedata` |
| files/OS | `pathlib`, `os`, `shutil`, `glob`, `tempfile`, `zipfile`, `tarfile`, `gzip` |
| data formats | `json`, `csv`, `sqlite3`, `pickle`, `tomllib`, `configparser` |
| CLI | `argparse`, `sys`, `getpass` |
| processes | `subprocess.run([...], check=True, capture_output=True, text=True)` (never `shell=True` with user input) |
| concurrency | `threading`, `multiprocessing`, `concurrent.futures`, `asyncio` (module 08) |
| networking | `socket`, `urllib.request`, `http.server`, `ssl` |
| utilities | `collections`, `itertools`, `functools`, `dataclasses`, `enum`, `typing`, `logging`, `copy`, `hashlib`, `uuid`, `base64`, `time`, `timeit`, `cProfile`, `unittest`, `doctest` |

## 13. Working with APIs and the web

```python
import httpx            # or requests
r = httpx.get("https://api.github.com/repos/python/cpython", timeout=10)
r.raise_for_status()    # raises on 4xx/5xx
data = r.json()
print(data["stargazers_count"])

r = httpx.post(url, json={"q": "hi"}, headers={"Authorization": f"Bearer {token}"}, timeout=10)
```
- Always set a **timeout**; check status; handle `httpx.HTTPError`; respect rate limits (429, `Retry-After`).
- Keep secrets in env variables (`os.environ["API_KEY"]`), not in code.
- Pagination: loop with a `while`/generator until no `next` page.
- Scraping: respect `robots.txt` and terms; prefer official APIs; `beautifulsoup4` + `lxml` for parsing HTML.
- Don't `eval`/`exec` data from the web.

## 14. Complexity and performance basics

| Operation | list | dict/set |
|---|---|---|
| index / lookup | O(1) / O(n) for `in` | O(1) average |
| append | O(1) amortised | O(1) |
| insert/remove at front | O(n) | - |
| sort | O(n log n) | - |
- **Big-O** describes growth: O(1) < O(log n) < O(n) < O(n log n) < O(n^2).
- Nested loops over large lists are the usual culprit; use dicts/sets to index data.
- Measure before optimising: `time.perf_counter()`, `timeit`, `cProfile`, `py-spy`.
- For numeric work use NumPy/pandas vectorisation (module 07), not Python loops.
- Memory: generators and iterators; `sys.getsizeof` (shallow); avoid loading all data when streaming works.

## 15. Style and common pitfalls

- **PEP 8**: `snake_case` for functions/variables, `PascalCase` for classes, `UPPER_CASE` constants, 4-space indent, line length ~88-100. Use **ruff** (lint + format) or black.
- **Zen of Python** (`import this`): explicit is better than implicit; simple is better than complex; readability counts.
- Pitfalls: mutable default args; modifying a list while iterating; `is` vs `==` (use `is` only for `None`/singletons); late-binding closures in loops; shadowing built-ins (`list`, `id`, `sum`); integer vs float division; shared references in `[[0]*3]*3` (use `[[0]*3 for _ in range(3)]`); forgetting `return`; comparing floats with `==`; opening files without `with`; catching `Exception` too broadly; mixing tabs and spaces; relying on dict ordering of old Pythons (< 3.7).

## 16. Learning path and practice

```mermaid
flowchart LR
    A[Syntax, types, I/O] --> B[Control flow]
    B --> C[Lists, dicts, sets]
    C --> D[Functions]
    D --> E[Files, JSON, CSV]
    E --> F[Errors, debugging]
    F --> G[OOP, dataclasses]
    G --> H[Comprehensions, generators, decorators]
    H --> I[Stdlib and APIs]
    I --> J[Module 07, 08]
```
Practice ladder: 30-40 small problems (Exercism, Advent of Code, LeetCode easy); then the worksheet; then MP6; then rebuild MP3's analyser in Python.
