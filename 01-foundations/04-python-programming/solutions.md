# 06 - Python Basics: Solutions

## Part A (verified by running the code)
| # | Output | Why |
|---|---|---|
| A1 | `3 1 -4 512 3.5` | floor division rounds toward minus infinity; `**` is right-associative: `2 ** (3 ** 2)` |
| A2 | `[1, 2, 3, 4]` | `b = a` is the same list |
| A3 | `[1, 2, 3]` | slice makes a copy |
| A4 | `[1, 2] [1, 2]` | mutable default shared by both calls; both results are the same list |
| A5 | `ell olleh lo hellohello` | slicing, reverse, negative index, repeat |
| A6 | `None 0 True 1` | `.get` returns default |
| A7 | `False True False True False` | only empty containers/strings are falsy; `None == False` is `False` |
| A8 | `[1, 9, 25]` | odd numbers squared |
| A9 | `1 [2, 3]` | star unpacking gives a list |
| A10 | `False 2.67 -3 4 4` | binary float error; 2.675 is stored as 2.67499...; `int` truncates; `round` uses banker's rounding (half to even) |
| A11 | `[2, 2, 2]` | closures capture the variable `i`, not its value (use `lambda i=i: i`) |
| A12 | `2` | loop variable remains defined after the loop |
| A13 | `True True False` | lexicographic comparison; tuple never equals list |
| A14 | `['C', 'a', 'b'] ['a', 'b', 'C']` | uppercase sorts before lowercase in Unicode; `key=str.lower` ignores case |
| A15 | `[[1, 9], [2]] [[1], [2]]` | shallow copy shares inner lists; deep copy does not |

## Part B
1. List: mutable, homogeneous collections that change (todo items). Tuple: immutable, fixed-shape records (coordinates), usable as dict keys.
2. An object is hashable if its hash never changes while alive (immutable and defining `__hash__`). Lists are mutable so their hash could change and break the dict.
3. `==` compares values; `is` compares identity (same object). Use `is` for `None`.
4. It guarantees the file is closed even if an exception occurs (context manager).
5. `*args` collects extra positional arguments into a tuple; `**kwargs` collects extra keyword arguments into a dict.
6. The block runs only when the file is executed as a script, not when imported.
7. Default values are evaluated once at function definition; a mutable default is shared across calls. Use `None` and create inside.
8. A list comprehension builds the whole list in memory; a generator produces items lazily one at a time (O(1) memory, single pass).
9. A decorator is a function that takes a function and returns a wrapped function. `functools.wraps` preserves the wrapped function's name/docstring/signature.
10. Composition: `Car` has an `Engine` object. Inheritance: `Savings` is an `Account`. Prefer composition for flexibility.
11. When a class mainly stores data (records/config): you get `__init__`, `__repr__`, `__eq__`, optional ordering/immutability for free.
12. "Easier to ask forgiveness than permission": try the operation and handle exceptions rather than pre-checking everything.
13. It hides real bugs and makes failures silent and hard to diagnose; catch specific exceptions and log.
14. List membership scans elements: O(n); a set/dict uses hashing: O(1) on average.
15. An isolated Python installation with its own packages per project, preventing version conflicts and making environments reproducible.

## Part C
Reference implementations with tests are in [solutions_code.py](solutions_code.py). Run `python3 solutions_code.py`. Compare with your own and note differences in style and edge cases (empty input, negative numbers, duplicates, huge inputs).

## Part D
- **D1** `ZeroDivisionError` for an empty list. Decide behaviour: `if not nums: raise ValueError("empty")` or return `0.0`/`None`, and document it.
- **D2** Removing while iterating skips elements. Build a new list: `items = [x for x in items if x >= 0]`.
- **D3** `UnboundLocalError`: `count += 1` makes `count` local. Pass it in and return the new value, or use a class; `global` only as last resort.
- **D4** `KeyError`. Use `data.get("b")`, check `in`, or catch `KeyError` with a helpful message.
- **D5** `input()` returns `str`; convert: `int(input(...))` inside `try/except ValueError`.
- **D6** The local file shadows the standard library module. Rename it (and delete `__pycache__`).
- **D7** All rows are the same list. Use `[[0] * 3 for _ in range(3)]`.
- **D8** A bare `except: pass` hides all errors (even `KeyboardInterrupt`). Catch specific exceptions, log, and re-raise unexpected ones.

## Part E (guidance)
1. Use `random.randint`, loop with `while`, `try/except ValueError`, compare and print "higher/lower", count attempts; cap attempts.
2. Store a list of dicts in JSON; functions `load()`, `save()` (atomic), `add()`, `search()`, `delete()`; then a `Contacts` class. Add tests.
3. `Account.withdraw` raises `InsufficientFunds` (custom exception) when balance is too low; `Savings.add_interest()`; test with `unittest`.
4. Generator `lines(path)`; use `re` or `str.split`; `Counter` of status codes; no `readlines()`.
5. `httpx.get("https://geocoding-api.open-meteo.com/v1/search", params={"name": city, "count": 1})` then `https://api.open-meteo.com/v1/forecast` with `latitude`, `longitude`, `current_weather=true`. Handle empty results and network errors.

## Part F
1. `float`; `int`.
2. `for line in f:` inside `with open(...)`.
3. `xs[-1]`; `xs[:3]`.
4. `argparse` (or `sys.argv` for trivial scripts).
5. `copy.deepcopy(nested)`.
