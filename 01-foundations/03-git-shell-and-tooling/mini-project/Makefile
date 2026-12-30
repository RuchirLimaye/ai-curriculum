.DEFAULT_GOAL := help
LINES ?= 20000
SEED  ?= 42
TOP   ?= 5

.PHONY: help log report test lint clean

help: ## show targets
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-8s %s\n", $$1, $$2}'

access.log: gen_log.sh
	bash gen_log.sh $(LINES) $(SEED) > $@

log: access.log ## generate a synthetic log (LINES=, SEED=)

report: access.log ## print the analysis report (TOP=)
	bash analyse.sh -n $(TOP) access.log

test: ## run fixture-based tests
	bash tests/tests.sh

lint: ## run shellcheck
	shellcheck gen_log.sh analyse.sh tests/tests.sh

clean: ## remove generated files
	rm -f access.log
