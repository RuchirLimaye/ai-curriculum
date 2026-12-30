.PHONY: help install test lint type check run clean

help:  ## list targets
	@grep -E '^[a-z]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-8s %s\n", $$1, $$2}'

install:  ## create venv and install in editable mode with dev tools
	python3 -m venv .venv && .venv/bin/pip install -U pip && .venv/bin/pip install -e ".[dev]"

test:  ## run tests
	.venv/bin/pytest

lint:  ## ruff lint + format check
	.venv/bin/ruff check . && .venv/bin/ruff format --check .

type:  ## strict type check
	.venv/bin/mypy

check: lint type test  ## everything CI runs

run:  ## try the example config (needs internet)
	.venv/bin/healthwatch targets.example.toml

clean:  ## remove caches and build artefacts
	rm -rf .venv .pytest_cache .mypy_cache .ruff_cache build dist src/*.egg-info
