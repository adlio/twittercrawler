VENV=.venv
PYTHON=$(VENV)/bin/python
PIP=$(VENV)/bin/pip

.PHONY: setup test

setup:
	python3 -m venv $(VENV)
	$(PIP) install -U pip
	$(PIP) install -e .[dev]

test:
	$(PYTHON) -m pytest
