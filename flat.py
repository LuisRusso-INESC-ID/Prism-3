"""TikZ flat diagrams of Prism_n, drawn as in the cubedraw package:
every piece is drawn whole, with one outline around its stickers.

The n side faces form a row that wraps around: the last column of
S_{n-1} is drawn at the left.  The top and bottom n-gons become
strips.  A corner is a square: two unit stickers on the side faces
and a 2x1 sticker on the strip.  An edge is a superellipse cut in
two halves.  The centres are squircles, those of T and B
stretched along the strips.
"""

import itertools
import sys
from pathlib import Path

from blocks import BLOCKS
from pieces import Pieces, inverse, word
from prism import Prism

RADIUS = 0.4
CIRCLE = 0.44
ELLIPSE = 0.94
POWER = 3
K = (8 * 2 ** (-1 / POWER) - 4) / 3

RGB = {
    "white": (255, 255, 255),
    "yellow": (255, 213, 0),
    "green": (0, 155, 72),
    "red": (185, 0, 0),
    "blue": (0, 69, 173),
    "orange": (255, 89, 0),
    "violet": (120, 40, 160),
    "cyan": (0, 170, 200),
    "brown": (120, 70, 20),
    "black": (40, 40, 40),
    "o0": (255, 255, 255),
    "o1": (185, 185, 185),
    "o2": (100, 100, 100),
    "blank": (43, 43, 43),
}
SIDE = [
    "green",
    "red",
    "blue",
    "orange",
    "violet",
    "cyan",
    "brown",
    "black",
]
DARK = {"green", "red", "blue", "violet", "brown", "black", "o2"}


def colour(f):
    if f == "T":
        return "white"
    if f == "B":
        return "yellow"
    return SIDE[int(f[1:]) % len(SIDE)]


def tikz_colour(name):
    r, g, b = RGB[name]
    return f"{{rgb,255:red,{r};green,{g};blue,{b}}}"


def rect(x0, y0, x1, y1, r=0):
    return [(x0, y0, r), (x1, y0, r), (x1, y1, r), (x0, y1, r)]


def at(m, p, k=0, q=(0, 0)):
    return (m[0] + p[0] + k * q[0], m[1] + p[1] + k * q[1])


def quarters(m, dirs):
    return [
        ("C", at(m, p, K, q), at(m, q, K, p), at(m, q))
        for p, q in itertools.pairwise(dirs)
    ]


def oval(a, b, apex, full=True):
    """Superellipse with axis ends a, b and apex; if not full,
    only the half on the side of apex."""
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    u = (ELLIPSE * (a[0] - m[0]), ELLIPSE * (a[1] - m[1]))
    v = (ELLIPSE * (apex[0] - m[0]), ELLIPSE * (apex[1] - m[1]))
    nu, nv = (-u[0], -u[1]), (-v[0], -v[1])
    dirs = [u, v, nu, nv, u] if full else [u, v, nu]
    return {"s": at(m, u), "g": quarters(m, dirs)}


def squircle(x0, x1, y):
    r = CIRCLE
    right = quarters((x1, y), [(0, -r), (r, 0), (0, r)])
    left = quarters((x0, y), [(0, r), (-r, 0), (0, -r)])
    return {
        "s": (x1, y - r),
        "g": right + [("L", (x0, y + r))] + left,
    }


def wrap(x, n):
    return x - 3 * n if x >= 3 * n else x


def face_x(j):
    return 3 * j + 1


def strip_y(layer):
    """Side of the strip next to the faces, and its outer side."""
    return (0, 1) if layer == "t" else (-3, -4)


def corner_shape(f, v, n):
    layer, i = v
    if f in ("T", "B"):
        y0, y1 = strip_y(layer)
        return rect(3 * i, min(y0, y1), 3 * i + 2, max(y0, y1))
    j = int(f[1:])
    x = wrap(face_x(j) + (0 if i == j else 2), n)
    y = -1 if layer == "t" else -3
    return rect(x, y, x + 1, y + 1)


def edge_shape(f, e, n):
    kind, i = e
    if f in ("T", "B"):
        y0, y1 = strip_y("t" if f == "T" else "b")
        x = face_x(i) + 1
        return oval((x, y0), (x + 1, y0), (x + 0.5, y1), False)
    j = int(f[1:])
    x0 = face_x(j)
    if kind in ("u", "d"):
        y0, y1 = (0, -1) if kind == "u" else (-3, -2)
        return oval((x0 + 1, y0), (x0 + 2, y0), (x0 + 1.5, y1), False)
    if i == j:
        return oval((x0, -1), (x0, -2), (x0 + 1, -1.5), False)
    x = x0 + 3 if x0 + 3 <= 3 * n else x0 + 3 - 3 * n
    return oval((x, -1), (x, -2), (x - 1, -1.5), False)


def centre_shape(f, n):
    if f == "T":
        return squircle(0.5, 3 * n - 0.5, 1.5)
    if f == "B":
        return squircle(0.5, 3 * n - 0.5, -4.5)
    x = face_x(int(f[1:])) + 1.5
    return squircle(x, x, -1.5)


def sticker_shape(s, n):
    if s[0] == "c":
        return corner_shape(s[1], s[2], n)
    return edge_shape(s[1], s[2], n)


def outlines(n):
    out = []
    for j in range(n):
        x0 = face_x(j)
        out.append(oval((x0 + 1, 0), (x0 + 2, 0), (x0 + 1.5, -1)))
        out.append(oval((x0 + 1, -3), (x0 + 2, -3), (x0 + 1.5, -2)))
        out.append(oval((x0, -1), (x0, -2), (x0 + 1, -1.5)))
        out.append(rect(x0 - 1, -1, x0 + 1, 1))
        out.append(rect(x0 - 1, -4, x0 + 1, -2))
    return out


def xy(p):
    return f"({p[0]:.3f},{p[1]:.3f})"


def curve(shape):
    out = xy(shape["s"])
    for seg in shape["g"]:
        if seg[0] == "L":
            out += " -- " + xy(seg[1])
        else:
            out += " .. controls {} and {} .. {}".format(
                *(xy(p) for p in seg[1:])
            )
    return out + " -- cycle"


def path(shape):
    if isinstance(shape, dict):
        return curve(shape)
    return " -- ".join(xy(v[:2]) for v in shape) + " -- cycle"


def points(shape):
    if isinstance(shape, dict):
        return [shape["s"]] + [g[-1] for g in shape["g"]]
    return [v[:2] for v in shape]


def mid(shape):
    pts = points(shape)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2


def fill(shape, c, line="draw={c},line width=.2pt"):
    style = line.format(c=c)
    return f"\\filldraw[fill={c},{style}] {path(shape)};"


def node(shape, text, back):
    x, y = mid(shape)
    ink = "white" if back in DARK else "black"
    return (
        f"\\node[font=\\tiny,text={ink}] at ({x:.2f},{y:.2f}) "
        f"{{${text}$}};"
    )


def face_name(f):
    return f if f in ("T", "B") else f"S_{f[1:]}"


def frame(n):
    x1, y0, y1 = 3 * n, -5, 2
    r = RADIUS
    return (
        f"\\fill[black,rounded corners={r}cm] (0,{y0}) rectangle "
        f"({x1},{y1});"
    )


def name_of(s):
    """Name of the piece whose reference sticker is s, if any."""
    kind, f, key = s
    if kind == "c":
        if f in ("T", "B"):
            return f"{key[0]}_{{{key[1]}}}"
        return None
    side = {"u": "T", "d": "B"}.get(key[0])
    if side == f or (key[0] == "v" and f == f"S{key[1]}"):
        return f"{key[0]}_{{{key[1]}}}"
    return None


def numbers(n):
    """The number of each sticker within its piece."""
    q = Pieces(n)
    return {s: o for s, (_, _, o) in q.where.items()}


def references(n):
    q = Pieces(n)
    return {sts[0] for sts in q.corners + q.edges}


LEMMA = "S4 S1' T B' S4' S0 S1 S3' S2 B' S3 S4'"


def tikz(n, m=None, scale=0.3, labels=False, names=False, **kw):
    """The diagram of the position reached by the permutation m.
    With orient, the stickers show their numbers instead; with
    twists, only the reference stickers keep their colours, over
    the numbers of their places, which are the twists and flips."""
    orient, twists = kw.get("orient"), kw.get("twists")
    p = Prism(n)
    m = m or list(range(len(p.stickers)))
    src = inverse(m)
    num = numbers(n) if orient or twists else {}
    refs = references(n) if twists else set()
    lines = [f"\\begin{{tikzpicture}}[scale={scale}]", frame(n)]
    later = []
    for t, s in enumerate(p.stickers):
        c = colour(p.stickers[src[t]][1])
        if orient:
            c = f"o{num[t]}"
        if twists and src[t] not in refs:
            c = "blank"
        shape = sticker_shape(s, n)
        lines.append(fill(shape, tikz_colour(c)))
        text = name_of(s) if names else None
        if orient or twists:
            text = str(num[t])
        if text:
            later.append(node(shape, text, "white" if twists else c))
    for f in p.faces:
        c = "blank" if twists else colour(f)
        shape = centre_shape(f, n)
        style = "draw=black,line width=.3pt"
        lines.append(fill(shape, tikz_colour(c), style))
        if labels and not twists:
            later.append(node(shape, face_name(f), c))
    lines += [
        f"\\draw[line width=.3pt] {path(o)};" for o in outlines(n)
    ]
    lines += later
    lines.append("\\end{tikzpicture}")
    return "\n".join(lines) + "\n"


def main(out):
    out.mkdir(exist_ok=True)
    for n in (3, 4, 5):
        (out / f"flat{n}.tex").write_text(tikz(n, labels=True))
    (out / "names5.tex").write_text(tikz(5, scale=0.4, names=True))
    orient = tikz(5, scale=0.4, orient=True)
    (out / "orient5.tex").write_text(orient)
    m = word(Prism(5), LEMMA)
    (out / "lemma5.tex").write_text(tikz(5, m, scale=0.4))
    board = tikz(5, m, scale=0.4, twists=True)
    (out / "lemma5-twists.tex").write_text(board)
    p = Prism(5)
    for name in ("flip", "corner3", "edge3", "twist"):
        m = word(p, BLOCKS[name])
        (out / f"block-{name}.tex").write_text(tikz(5, m))


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("gen"))
