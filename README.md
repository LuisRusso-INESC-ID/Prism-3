# Prism-3

Code for the paper on the groups of the n-gonal prism puzzles
Rubik(Prism_n): the n side faces are squares that turn by quarter
turns, and the top and bottom n-gons turn by 1/n of a turn.

The flat diagram of the paper is playable on a web page, for 2 to
8 squares: <https://luisrusso-inesc-id.github.io/Prism-3/web/>.
The Android app, with the same page, is in the releases.

* `prism.py`, `pieces.py`: the sticker model and its pieces.
* `order.py`: group orders with Schreier-Sims (sympy).
* `blocks.py`: the elements used in the proofs.
* `subgroups.py`: orders of the belt and two-face subgroups.
* `bfs.py`, `coords.py`: exact distances for corners or edges.
* `twophase.py`, `counting.py`: bounds for the whole puzzle.
* `export.py`, `ida.c`: optimal solver for the triangular prism.
* `export_coset.py`, `symmetry.py`, `coset.c`: coset search that
  bounds every position of the triangular prism by 16 face turns
  and, with `ida.c` on the few leftover positions, by 18 quarter
  turns (`results/coset/finalq.txt`, `hardq.txt`).
* `cylinder.py`: exact distances of the 2-gonal prism, the
  impossible cylinder.
* `flat.py`: the flat diagrams of the paper, drawn as in the
  cubedraw package (one outline around each piece).
* `web.py`, `web_template.html`: write `web/index.html`, the
  playable page, and its copy for the app in `android/`.  The app
  is built by GitHub Actions when an `app-v*` tag is pushed.

Run `python3 -m venv .venv && .venv/bin/pip install sympy numpy
ruff`, then `make test` and `make lint`.
