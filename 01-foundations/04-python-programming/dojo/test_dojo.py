"""Grading tests for all 7 belts of the Python Dojo."""

import sys
import unittest
from pathlib import Path

DOJO_DIR = Path(__file__).resolve().parent
if str(DOJO_DIR) not in sys.path:
    sys.path.insert(0, str(DOJO_DIR))

from katas import (  # noqa: E402
    Dataset,
    ShapeMismatchError,
    TrainConfig,
    append_metric,
    bag_of_words,
    dot_product,
    format_metrics_report,
    retry,
    timeit,
    top_k_tokens,
    train,
)


class TestWhiteBelt(unittest.TestCase):
    def test_format_metrics_report(self) -> None:
        report = format_metrics_report("TinyMLP", accuracy=0.93456, loss=0.12345, epoch=7)
        self.assertEqual(report, "[TinyMLP] Epoch 007 | loss=0.1235 | accuracy=93.46%")


class TestYellowBelt(unittest.TestCase):
    def test_bag_of_words_and_top_k(self) -> None:
        bow = bag_of_words("AI builds AI, and models learn from data! Data, data.")
        self.assertEqual(bow["ai"], 2)
        self.assertEqual(bow["data"], 3)
        self.assertEqual(top_k_tokens(bow, 2), [("data", 3), ("ai", 2)])
        self.assertEqual(top_k_tokens(bow, 0), [])


class TestOrangeBelt(unittest.TestCase):
    def test_train_defaults_and_kwargs(self) -> None:
        cfg = train("ResNet18", epochs=25, batch_size=64, optimizer="adamw")
        self.assertEqual(cfg["model_name"], "ResNet18")
        self.assertEqual(cfg["epochs"], 25)
        self.assertEqual(cfg["lr"], 0.01)
        self.assertEqual(cfg["hparams"], {"batch_size": 64, "optimizer": "adamw"})


class TestGreenBelt(unittest.TestCase):
    def test_dataset_len_getitem_and_slice(self) -> None:
        ds = Dataset([[1, 2], [3, 4], [5, 6]], [0, 1, 0])
        self.assertEqual(len(ds), 3)
        self.assertEqual(ds[1], ([3, 4], 1))
        sub = ds[:2]
        self.assertIsInstance(sub, Dataset)
        self.assertEqual(len(sub), 2)
        self.assertIn("Dataset(n=3)", repr(ds))

    def test_dataset_length_mismatch_raises(self) -> None:
        with self.assertRaises(ValueError):
            Dataset([1, 2], [0])


class TestBlueBelt(unittest.TestCase):
    def test_dot_product_and_shape_mismatch(self) -> None:
        self.assertAlmostEqual(dot_product([1.0, 2.0, 3.0], [4.0, 5.0, 6.0]), 32.0)
        with self.assertRaises(ShapeMismatchError) as ctx:
            dot_product([1.0, 2.0], [1.0])
        self.assertEqual(ctx.exception.expected, (2,))
        self.assertEqual(ctx.exception.actual, (1,))


class TestBrownBelt(unittest.TestCase):
    def test_timeit_records_elapsed_and_preserves_name(self) -> None:
        @timeit
        def add(x: int, y: int) -> int:
            return x + y

        self.assertEqual(add.__name__, "add")
        self.assertEqual(add(2, 3), 5)
        self.assertGreaterEqual(add.last_elapsed_s, 0.0)

    def test_retry_succeeds_after_transient_failures(self) -> None:
        attempts = {"count": 0}

        @retry(n=3, exceptions=(RuntimeError,))
        def flaky_llm_call() -> str:
            attempts["count"] += 1
            if attempts["count"] < 3:
                raise RuntimeError("rate limit")
            return "ok"

        self.assertEqual(flaky_llm_call(), "ok")
        self.assertEqual(attempts["count"], 3)

    def test_retry_exhausted_raises(self) -> None:
        @retry(n=2, exceptions=(ValueError,))
        def always_fails() -> None:
            raise ValueError("bad input")

        with self.assertRaises(ValueError):
            always_fails()


class TestBlackBelt(unittest.TestCase):
    def test_train_config_no_shared_mutable_defaults(self) -> None:
        c1 = TrainConfig("gpt-mini")
        c2 = TrainConfig("vit-tiny")
        c1.add_tag("baseline")
        self.assertEqual(c1.tags, ["baseline"])
        self.assertEqual(c2.tags, [])

    def test_append_metric_no_mutable_default_trap(self) -> None:
        h1 = append_metric(0.5)
        h2 = append_metric(0.9)
        self.assertEqual(h1, [0.5])
        self.assertEqual(h2, [0.9])


if __name__ == "__main__":
    unittest.main()
