PYTHON ?= python3
SEED ?= 314159
.PHONY: test audit check export profile replay

test:
	$(PYTHON) -m unittest discover -s tests -v

audit:
	$(PYTHON) -m bench.run all --seed $(SEED) --report out/gates.json

check: test audit

export:
	$(PYTHON) -m tools.export

profile:
	$(PYTHON) -m tools.profile --seed $(SEED)

replay: audit
	$(PYTHON) -m tools.compare reports/gates.json out/gates.json
