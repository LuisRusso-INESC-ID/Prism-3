"""TikZ flat diagrams of Prism_n, in the layout of cubedraw.

The n side faces form a row that wraps around: the last column of
S_{n-1} is drawn at the left.  The top and bottom n-gons become
strips: a corner sticker straddles two side faces and an edge
sticker sits over the middle column of its face.
"""

import sys
from pathlib import Path

from blocks import BLOCKS
from pieces import inverse, word
from prism import Prism

SIDE = ["green", "red", "blue", "orange", "violet", "cyan", "brown"]
INSET = 0.06


def colour(f, n):
    if f == "T":
        return "white"
    if f == "B":
        return "yellow"
    return SIDE[int(f[1:]) % len(SIDE)]


def wrap(x, n):
    return x - 3 * n if x >= 3 * n else x


def side_cell(j, col, row, n):
    x = wrap(3 * j + 1 + col, n)
    return (x, -row - 1, x + 1, -row)


def strip(i, kind, layer, n):
    """Corner (kind "c") or edge ("e") sticker of the top (layer
    "t") or bottom strip at index i."""
    y0, y1 = (0, 1) if layer == "t" else (-4, -3)
    if kind == "c":
        return (3 * i, y0, 3 * i + 2, y1)
    x = 3 * i + 2
    return (x, y0, x + 1, y1)


def corner_box(f, v, n):
    layer, i = v
    if f in ("T", "B"):
        return [strip(i, "c", layer, n)]
    j = int(f[1:])
    col = 0 if i == j else 2
    row = 0 if layer == "t" else 2
    return [side_cell(j, col, row, n)]


def edge_box(f, e, n):
    (la, ia), (lb, ib) = sorted(e)
    if f in ("T", "B"):
        i = ia if (ia + 1) % n == ib else ib
        return [strip(i, "e", la, n)]
    j = int(f[1:])
    if la == lb:
        return [side_cell(j, 1, 0 if la == "t" else 2, n)]
    return [side_cell(j, 0 if ia == j else 2, 1, n)]


def centre_box(f, n):
    if f == "T":
        return (0.5, 1.06, 3 * n - 0.5, 1.94)
    if f == "B":
        return (0.5, -4.94, 3 * n - 0.5, -4.06)
    return side_cell(int(f[1:]), 1, 1, n)


def boxes(p):
    out = []
    for s in p.stickers:
        if s[0] == "c":
            out.append(corner_box(s[1], s[2], p.n))
        else:
            out.append(edge_box(s[1], s[2], p.n))
    return out


def rect(b, fill):
    x0, y0, x1, y1 = b
    return (
        f"\\filldraw[fill={fill},rounded corners=1pt] "
        f"({x0 + INSET:.2f},{y0 + INSET:.2f}) rectangle "
        f"({x1 - INSET:.2f},{y1 - INSET:.2f});"
    )


def mid(b):
    return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)


def node(b, text):
    x, y = mid(b)
    return f"\\node[font=\\tiny] at ({x:.2f},{y:.2f}) {{${text}$}};"


def face_name(f):
    return f if f in ("T", "B") else f"S_{f[1:]}"


def position_names(p):
    """Names of the pieces on their reference stickers."""
    n = p.n
    out = []
    for i in range(n):
        out.append(node(strip(i, "c", "t", n), f"t_{i}"))
        out.append(node(strip(i, "c", "b", n), f"b_{i}"))
        out.append(node(strip(i, "e", "t", n), f"u_{i}"))
        out.append(node(strip(i, "e", "b", n), f"d_{i}"))
        out.append(node(side_cell(i, 0, 1, n), f"v_{i}"))
    return out


def tikz(n, m=None, scale=0.32, labels=False, names=False):
    """The diagram of the position reached by the permutation m."""
    p = Prism(n)
    m = m or list(range(len(p.stickers)))
    src = inverse(m)
    lines = [f"\\begin{{tikzpicture}}[scale={scale},line width=.4pt]"]
    for t, bs in enumerate(boxes(p)):
        fill = colour(p.stickers[src[t]][1], n)
        lines += [rect(b, fill) for b in bs]
    for f in p.faces:
        lines.append(rect(centre_box(f, n), colour(f, n)))
        if labels:
            lines.append(node(centre_box(f, n), face_name(f)))
    if names:
        lines += position_names(p)
    lines.append("\\end{tikzpicture}")
    return "\n".join(lines) + "\n"


def main(out):
    out.mkdir(exist_ok=True)
    for n in (3, 4, 5):
        (out / f"flat{n}.tex").write_text(tikz(n, labels=True))
    (out / "names5.tex").write_text(tikz(5, scale=0.5, names=True))
    p = Prism(5)
    for name in ("flip", "corner3", "edge3", "twist"):
        m = word(p, BLOCKS[name])
        (out / f"block-{name}.tex").write_text(tikz(5, m))


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("gen"))
