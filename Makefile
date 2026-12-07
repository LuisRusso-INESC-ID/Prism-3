PY = .venv/bin/python

.PHONY: test lint

test:
	$(PY) -m unittest discover -s tests -t .

lint:
	.venv/bin/ruff check .
	.venv/bin/ruff format --check .
