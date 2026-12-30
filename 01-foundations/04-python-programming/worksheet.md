# 06 - Python Basics: Worksheet

Put solutions in `~/sandbox/w06/`. Check with `solutions.md` after trying.

## Part A: Predict the output (no running first)
```python
# A1
print(7 // 2, 7 % 2, -7 // 2, 2 ** 3 ** 2, 7 / 2)
# A2
a = [1, 2, 3]; b = a; b.append(4); print(a)
# A3
a = [1, 2, 3]; b = a[:]; b.append(4); print(a)
# A4
def f(x, items=[]):
    items.append(x); return items
print(f(1), f(2))
# A5
s = "hello"; print(s[1:4], s[::-1], s[-2:], s * 2)
# A6
d = {"a": 1}; print(d.get("b"), d.get("b", 0), "a" in d, len(d))
# A7
print(bool([]), bool([0]), bool(""), bool(" "), None == False)
# A8
x = [i * i for i in range(6) if i % 2]; print(x)
# A9
t = (1, 2, 3); a, *b = t; print(a, b)
# A10
print(0.1 + 0.2 == 0.3, round(2.675, 2), int(-3.9), round(3.5), round(4.5))
# A11
fs = [lambda: i for i in range(3)]; print([f() for f in fs])
# A12
for i in range(3):
    pass
print(i)
# A13
print("a" < "b", [1, 2] < [1, 3], (1, 2) == [1, 2])
# A14
print(sorted(["b", "a", "C"]), sorted(["b", "a", "C"], key=str.lower))
# A15
import copy
x = [[1], [2]]; y = x.copy(); z = copy.deepcopy(x); x[0].append(9); print(y, z)
```

## Part B: Concepts
1. Difference between list and tuple; when use each?
2. What makes an object hashable? Why can't a list be a dict key?
3. `is` vs `==`.
4. Why use `with open(...)`?
5. What are `*args` and `**kwargs`?
6. What does `if __name__ == "__main__":` do?
7. Explain the mutable default argument bug.
8. Difference between a generator and a list comprehension.
9. What is a decorator? What problem does `functools.wraps` solve?
10. Composition vs inheritance: example of each.
11. When should you use a dataclass?
12. What does EAFP mean?
13. Why is `except Exception: pass` dangerous?
14. Why is `x in some_list` slower than `x in some_set` for big collections?
15. What is a virtual environment and why use one?

## Part C: Coding exercises (write tests/prints for each)
1. `fizzbuzz(n)` returns a list for 1..n.
2. `is_palindrome(s)` ignoring case, spaces and punctuation.
3. `word_freq(text)` returns the 5 most common words (case-insensitive, strip punctuation).
4. `flatten(nested)` flattens arbitrarily nested lists.
5. `two_sum(nums, target)` returns indices of two numbers summing to target in O(n).
6. `chunk(items, size)` generator yielding lists of `size`.
7. `read_csv_sum(path, column)` sums a numeric column using the `csv` module; skip bad rows and count them.
8. `merge_dicts(a, b)` recursively merging nested dicts (b wins on conflict).
9. `Stack` class with `push`, `pop`, `peek`, `__len__`, `__bool__`, raising a custom `EmptyStackError`.
10. `@timed` decorator that logs function duration; and `@retry(times=3)` decorator for flaky functions.
11. `Temperature` dataclass (celsius) with `fahrenheit` property and ordering.
12. `parse_log_line(line)` using `re` to extract IP, timestamp, method, path, status from an access-log line (MP3 format) into a dataclass.
13. Anagram groups: `group_anagrams(words)` -> list of lists.
14. Implement `binary_search(sorted_list, target)` and show it is O(log n) by counting steps.
15. `fetch_json(url)` using `httpx`/`requests` with timeout, status check and a clear error class for failures.

## Part D: Debug these
```python
# D1
def average(nums):
    return sum(nums) / len(nums)
print(average([]))
# D2
for i in range(len(items)):
    if items[i] < 0:
        items.pop(i)          # removing during iteration
# D3
count = 0
def inc():
    count += 1
inc()
# D4
data = {"a": 1}
print(data["b"])
# D5
name = input("Age: ")
print(name + 1)
# D6
import random
print(random.randint(1, 6))   # saved as random.py in the same folder -> AttributeError
# D7
matrix = [[0] * 3] * 3
matrix[0][0] = 1
print(matrix)
# D8
try:
    risky()
except:
    pass
```
Explain each failure and fix it.

## Part E: Mini challenges
1. **Number guessing game** with hints, attempt counter, and input validation.
2. **Contacts book** stored in JSON with add/search/delete (no classes first, then refactor to a class).
3. **Bank account simulation** with `Account` and `Savings` classes and tests for overdraft errors.
4. **Log summariser**: read a large file lazily (generator) and report counts per status code.
5. **Weather CLI**: query a public API (e.g. `open-meteo.com`, no key needed) for a city's coordinates and print temperature.

## Part F: Quick quiz
1. Output of `type(3 / 2)`? `type(3 // 2)`?
2. How to read a file line by line without loading it all?
3. How to get the last element of a list? The first three?
4. Which module for command-line arguments?
5. How do you make a copy of nested lists?
