"""Tests for tiny_tensor.c via ctypes (skips gracefully if gcc is unavailable)."""

import ctypes
import math
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

C_SRC = Path(__file__).resolve().parent.parent / "src" / "tiny_tensor.c"


class TinyTensorStruct(ctypes.Structure):
    _fields_ = [
        ("data", ctypes.POINTER(ctypes.c_float)),
        ("shape", ctypes.c_int * 4),
        ("strides", ctypes.c_int * 4),
        ("ndim", ctypes.c_int),
    ]


class TestTinyTensorC(unittest.TestCase):
    lib: ctypes.CDLL
    tmpdir: tempfile.TemporaryDirectory[str]

    @classmethod
    def setUpClass(cls) -> None:
        gcc = shutil.which("gcc")
        if gcc is None:
            raise unittest.SkipTest("gcc not found on PATH; skipping C compilation tests")

        cls.tmpdir = tempfile.TemporaryDirectory()
        so_path = Path(cls.tmpdir.name) / "libtiny_tensor.so"
        subprocess.run(
            [gcc, "-O2", "-Wall", "-Wextra", "-fPIC", "-shared", str(C_SRC), "-lm", "-o", str(so_path)],
            check=True,
        )
        lib = ctypes.CDLL(str(so_path))

        lib.tiny_tensor_create.argtypes = [ctypes.POINTER(ctypes.c_int), ctypes.c_int]
        lib.tiny_tensor_create.restype = ctypes.POINTER(TinyTensorStruct)
        lib.tiny_tensor_free.argtypes = [ctypes.POINTER(TinyTensorStruct)]
        lib.tiny_tensor_free.restype = None

        lib.tiny_dot.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_int,
        ]
        lib.tiny_dot.restype = ctypes.c_float

        lib.tiny_matmul.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_int,
        ]
        lib.tiny_matmul.restype = None

        lib.tiny_relu.argtypes = [ctypes.POINTER(ctypes.c_float), ctypes.c_int]
        lib.tiny_relu.restype = None

        lib.tiny_softmax.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_int,
        ]
        lib.tiny_softmax.restype = None

        cls.lib = lib

    @classmethod
    def tearDownClass(cls) -> None:
        if hasattr(cls, "tmpdir"):
            cls.tmpdir.cleanup()

    def test_tensor_create_strides_and_free(self) -> None:
        shape = (ctypes.c_int * 2)(2, 3)
        t_ptr = self.lib.tiny_tensor_create(shape, 2)
        self.assertTrue(bool(t_ptr))
        try:
            self.assertEqual(t_ptr.contents.ndim, 2)
            self.assertEqual(list(t_ptr.contents.shape[:2]), [2, 3])
            self.assertEqual(list(t_ptr.contents.strides[:2]), [3, 1])
        finally:
            self.lib.tiny_tensor_free(t_ptr)

    def test_dot_product(self) -> None:
        a = (ctypes.c_float * 3)(1.0, 2.0, 3.0)
        b = (ctypes.c_float * 3)(4.0, 5.0, 6.0)
        self.assertAlmostEqual(self.lib.tiny_dot(a, b, 3), 32.0, places=5)

    def test_matmul(self) -> None:
        a = (ctypes.c_float * 6)(1.0, 2.0, 3.0, 4.0, 5.0, 6.0)  # 2x3
        b = (ctypes.c_float * 6)(7.0, 8.0, 9.0, 10.0, 11.0, 12.0)  # 3x2
        out = (ctypes.c_float * 4)()
        self.lib.tiny_matmul(a, b, out, 2, 3, 2)
        self.assertEqual(list(out), [58.0, 64.0, 139.0, 154.0])

    def test_relu(self) -> None:
        x = (ctypes.c_float * 4)(-2.5, 0.0, 1.5, -0.1)
        self.lib.tiny_relu(x, 4)
        self.assertAlmostEqual(x[0], 0.0, places=5)
        self.assertAlmostEqual(x[1], 0.0, places=5)
        self.assertAlmostEqual(x[2], 1.5, places=5)
        self.assertAlmostEqual(x[3], 0.0, places=5)

    def test_softmax(self) -> None:
        x = (ctypes.c_float * 3)(1.0, 2.0, 3.0)
        out = (ctypes.c_float * 3)()
        self.lib.tiny_softmax(x, out, 3)
        exps = [math.exp(v - 3.0) for v in (1.0, 2.0, 3.0)]
        denom = sum(exps)
        for i, e in enumerate(exps):
            self.assertAlmostEqual(out[i], e / denom, places=5)


if __name__ == "__main__":
    unittest.main()
