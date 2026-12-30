.PHONY: setup test check progress

PYTHON := $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)

setup:
	python3 -m venv .venv
	.venv/bin/pip install --upgrade pip
	.venv/bin/pip install -r requirements/core.txt

test:
	$(PYTHON) tools/run_tests.py

check:
	$(PYTHON) tools/check_catalog.py

progress:
	$(PYTHON) tools/progress.py
