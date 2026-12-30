# 06 - Python Basics: Cheatsheet

## Types and conversions
```python
int("5") float("2.5") str(3) bool("") list("ab") tuple([1]) set([1,1]) dict(a=1)
type(x)  isinstance(x, (int, float))  id(x)  x is None
```
Falsy: `False None 0 0.0 "" [] {} set() ()`

## Strings
```python
s[0] s[-1] s[1:4] s[::-1] len(s)
s.strip() .lower() .upper() .title() .split(",") ",".join(xs) .replace(a,b)
.startswith() .endswith() .find() .count() .isdigit() .zfill(5)
f"{x:>8} {x:<8} {x:^8} {x:08.3f} {x:,} {x:.1%} {x!r} {x=}"
```

## Collections
```python
# list
a.append(x) a.extend(xs) a.insert(i,x) a.pop() a.pop(i) a.remove(x) a.sort(key=f, reverse=True) sorted(a)
a[i:j:k] a.copy() len(a) sum(a) min(a) max(a) a.index(x) a.count(x) x in a
# dict
d[k] d.get(k, default) d.setdefault(k, []) d.pop(k, None) d.update(o) d | o
d.keys() d.values() d.items() for k, v in d.items()
# set
s.add(x) s.discard(x) s | t  s & t  s - t  s ^ t  x in s
# tuple / unpack
a, b = b, a ; first, *rest = xs ; (x, y) = pt
```
| Need | Use |
|---|---|
| ordered, changeable | list |
| fixed record | tuple / dataclass |
| key to value | dict |
| unique / membership | set |
| counting | `collections.Counter` |
| default values | `collections.defaultdict` |
| queue (fast both ends) | `collections.deque` |

## Control flow
```python
if a: ... elif b: ... else: ...
x = a if cond else b
for i, v in enumerate(xs, 1): ...    for a, b in zip(xs, ys): ...
for k, v in d.items(): ...           while cond: ... break/continue
[f(x) for x in xs if c]   {k: v for k, v in pairs}   {x for x in xs}   (x for x in xs)
any(...) all(...) sum(...) min(xs, key=f)
```

## Functions
```python
def f(a, b=1, /, c=2, *args, d=3, **kwargs) -> int: """doc"""; return a
f(*args, **kwargs)     lambda x: x * 2     sorted(xs, key=lambda p: p.age)
def g(items=None): items = [] if items is None else items      # avoid mutable defaults
```

## Files and data
```python
from pathlib import Path; p = Path("a") / "b.txt"
p.read_text(encoding="utf-8"); p.write_text(s, encoding="utf-8"); p.exists(); p.mkdir(parents=True, exist_ok=True)
for q in Path(".").glob("**/*.py"): ...
with open(p, encoding="utf-8") as f: for line in f: ...
json.load(f) json.dump(obj, f, indent=2) json.loads(s) json.dumps(obj)
csv.DictReader(f) csv.DictWriter(f, fieldnames=[...])
os.environ.get("X", "d")  sys.argv  sys.exit(2)
```

## Errors
```python
try: ... 
except (ValueError, KeyError) as e: ...
except Exception: log.exception("boom"); raise
else: ...
finally: ...
raise ValueError("msg")   raise X from e   assert cond, "msg"
```
Traceback: read last line first (type: message), then upwards to your file.

## Classes
```python
@dataclass
class P:  x: int; y: int = 0; tags: list[str] = field(default_factory=list)
class A(B):
    def __init__(self, v): super().__init__(); self.v = v
    @property
    def val(self): return self.v
    @classmethod
    def make(cls): return cls(1)
    def __repr__(self): return f"A({self.v!r})"
```

## Time, random, regex
```python
from datetime import datetime, timedelta, timezone, date
datetime.now(timezone.utc).isoformat()  date.fromisoformat("2025-01-31")  d + timedelta(days=7)
dt.strftime("%Y-%m-%d %H:%M")  datetime.strptime(s, "%Y-%m-%d")
random.seed(1); random.choice(xs); random.sample(xs, 3); random.shuffle(xs); random.random()
re.search(r"(\d+)-(\d+)", s).groups()  re.findall(r"\w+", s)  re.sub(r"\s+", " ", s)
```

## HTTP
```python
r = httpx.get(url, params={"q": 1}, timeout=10); r.raise_for_status(); r.json()
httpx.post(url, json=payload, headers={"Authorization": f"Bearer {tok}"})
```

## Logging
```python
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger(__name__); log.info("x=%s", x); log.exception("failed")
```

## Debug and tools
`print(repr(x))` `breakpoint()` (pdb: n s c p l q) `python -m pdb x.py` `python -X dev x.py` `python -m timeit "..."` `python -m cProfile -s cumtime x.py`
`ruff check . && ruff format .` `mypy .` `pytest -q`

## venv and packages
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt   pip freeze > requirements.txt   pip list   python -m pip install -U pip
uv venv && uv pip install httpx    uv run script.py
```

## Pitfalls
1. Mutable default arguments. 2. `is` instead of `==`. 3. `input()` returns str. 4. Modifying a list while iterating.
5. `[[0]*3]*3` shares rows. 6. File name shadows a library. 7. Forgetting `return` -> `None`. 8. Float equality.
9. `except:` hiding bugs. 10. Not activating the venv. 11. Missing `encoding="utf-8"`. 12. `+=` string in big loops.

## PEP 8 mini
`snake_case` functions/vars, `PascalCase` classes, `UPPER_CASE` constants, `_private`, 4 spaces, imports at top (stdlib, third-party, local), two blank lines between top-level defs, docstrings for public functions.
