"""Write move tables and distance tables of Prism_3 for ida.c."""

import sys
from pathlib import Path

import numpy as np

from bfs import distances
from coords import tables


def export(metric, out):
    out.mkdir(exist_ok=True)
    for kind in "ce":
        names, pt, ot = tables(3, kind, metric)
        _, dist = distances(pt, ot)
        pt.astype(np.int32).tofile(out / f"{kind}p_{metric}.bin")
        ot.astype(np.int32).tofile(out / f"{kind}o_{metric}.bin")
        dist.tofile(out / f"{kind}d_{metric}.bin")
    (out / f"moves_{metric}.txt").write_text(" ".join(names) + "\n")


if __name__ == "__main__":
    for metric in sys.argv[1:] or "hq":
        export(metric, Path("tables"))
