PY = .venv/bin/python

.PHONY: test lint paper tables web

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

coset: coset.c
	gcc -O3 -march=native -o coset coset.c
	gcc -O3 -march=native -DQTM -o coset_q coset.c

tables:
	$(PY) export.py h q
	$(PY) export_coset.py
	$(PY) symmetry.py 4
	$(PY) symmetry.py 0

web:
	$(PY) web.py
