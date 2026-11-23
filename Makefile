PYTHON ?= python
IN ?= examples/web_server.conf
OUT ?= out/result.xml

.PHONY: run test

run:
	@mkdir -p $(dir $(OUT))
	$(PYTHON) src -i $(IN) -o $(OUT)

test:
	PYTHONPATH=src $(PYTHON) -m unittest discover -s tests -v
