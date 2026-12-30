# Dependency Groups

Separated so core standard-library exercises never require GPU or heavy framework installs:
- `core-stdlib.txt` — Python 3.12+ standard library only (runs all 68 core suites).
- `scientific.txt` — NumPy, pandas, Matplotlib.
- `ml-dl.txt` — scikit-learn, PyTorch.
- `vision.txt` — OpenCV, Pillow, ONNX Runtime.
- `backend.txt` — FastAPI, Pydantic, Uvicorn, HTTPX, SQLAlchemy, Alembic, Fakeredis, Pytest.
- `data-distributed.txt` — DuckDB, PyArrow, PyPDF, BeautifulSoup4.
- `gpu-edge.txt` — Hardware-gated NVIDIA CUDA / TensorRT / vLLM / DeepStream notes.
