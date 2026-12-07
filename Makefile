PY = .venv/bin/python

.PHONY: test lint paper

test:
	$(PY) -m unittest discover -s tests -t .

lint:
	.venv/bin/ruff check .
	.venv/bin/ruff format --check .

PAPER ?= ../overleaf

paper:
	$(PY) flat.py $(PAPER)/gen

ida: ida.c
	gcc -O3 -march=native -o ida ida.c
