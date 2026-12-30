# Python Dojo (7-Belt Warm-Ups)

Daily 10–20 minute Python warm-up katas with an AI/ML flavour, progressing from White Belt to Black Belt.
Maps directly to [`../notes.md`](../notes.md) and covers core Python idioms from variables to dataclasses and mutability traps.

## The 7 Belts

| Belt | Topics | AI-Flavoured Kata |
|---|---|---|
| **White** | Variables, f-strings, formatting | `format_metrics_report` — format a training epoch report |
| **Yellow** | Lists, sets, dicts, loops, comprehensions | `bag_of_words` & `top_k_tokens` — word-frequency counter |
| **Orange** | Functions, defaults, `*args` / `**kwargs` | `train(model_name, **hparams)` — flexible hyperparameter config |
| **Green** | OOP, dunder methods (`__len__`, `__getitem__`, `__repr__`) | `Dataset` — PyTorch-style indexable & sliceable dataset |
| **Blue** | Custom exceptions, defensive validation | `ShapeMismatchError` & `dot_product` |
| **Brown** | First-class functions, decorators, decorator factories | `@timeit` & `@retry(n=3)` around simulated model/LLM calls |
| **Black** | `@dataclass`, `field(default_factory=...)`, mutable defaults | `TrainConfig` & `append_metric` (mutable-default bug fix) |

## Running the Grading Tests

```bash
python3 -m unittest discover -s 01-foundations/04-python-programming/dojo -v
```

Or from inside this directory:

```bash
python3 -m unittest test_dojo.py -v
```
