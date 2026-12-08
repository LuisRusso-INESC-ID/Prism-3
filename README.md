# Prism-3

Code for the paper on the groups of the n-gonal prism puzzles
Rubik(Prism_n): the n side faces are squares that turn by quarter
turns, and the top and bottom n-gons turn by 1/n of a turn.

* `prism.py`, `pieces.py`: the sticker model and its pieces.
* `order.py`: group orders with Schreier-Sims (sympy).
* `blocks.py`: the elements used in the proofs.
* `subgroups.py`: orders of the belt and two-face subgroups.
* `bfs.py`, `coords.py`: exact distances for corners or edges.
* `twophase.py`, `counting.py`: bounds for the whole puzzle.
* `export.py`, `ida.c`: optimal solver for the triangular prism.
* `export_coset.py`, `symmetry.py`, `coset.c`: coset search that
  bounds every position of the triangular prism by 16 moves.
* `cylinder.py`: exact distances of the 2-gonal prism, the
  impossible cylinder.

Run `python3 -m venv .venv && .venv/bin/pip install sympy numpy
ruff`, then `make test` and `make lint`.
