.PHONY: setup test check progress web serve-web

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

web:
	$(PYTHON) web/build_data.py

serve-web: web
	$(PYTHON) -m http.server 8080 --directory web/dist
