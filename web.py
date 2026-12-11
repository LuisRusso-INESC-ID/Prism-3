"""Write web/index.html: the flat diagram of the prism puzzles,
playable for 2 <= n <= 8, and the same page for the Android app.
Below the picture, the numbers of the stickers show the twists and
flips of the pieces.

The page draws the shapes of flat.py and turns faces with the
sticker permutations of prism.py.  Each face has two arrows; the
sticker where an arrow starts is a button.  On a square the left
column moves down under S_i and the right column under S_i'; T
moves its strip to the right and B to the left.
"""

import json
from pathlib import Path

import flat
from pieces import Pieces
from prism import Prism

HERE = Path(__file__).resolve().parent
SIZES = range(2, 9)


def num(x):
    return round(x, 3)


def shape(s):
    if isinstance(s, dict):
        segs = [[num(v) for q in g[1:] for v in q] for g in s["g"]]
        return {"s": [num(v) for v in s["s"]], "g": segs}
    return [[num(x), num(y)] for x, y, _ in s]


def centre(s):
    return [num(v) for v in flat.mid(s)]


def arrows(p):
    """(face, prime, start sticker, end point) of every arrow.  On
    the cylinder T and B are half turns, with one arrow each."""
    n, index = p.n, p.index
    out = []
    for j in range(n):
        f = f"S{j}"
        for i, prime in ((j, False), ((j + 1) % n, True)):
            top = index[("c", f, ("t", i))]
            bottom = flat.corner_shape(f, ("b", i), n)
            out.append([f, prime, top, centre(bottom)])
    t1 = centre(flat.corner_shape("T", ("t", 1), n))
    b1 = centre(flat.corner_shape("B", ("b", 1), n))
    out.append(["T", False, index[("c", "T", ("t", 0))], t1])
    if n == 2:
        out.append(["B", False, index[("c", "B", ("b", 0))], b1])
        return out
    out.append(["T", True, index[("c", "T", ("t", 2))], t1])
    out.append(["B", False, index[("c", "B", ("b", 2))], b1])
    out.append(["B", True, index[("c", "B", ("b", 0))], b1])
    return out


def refs(n):
    """(name, reference sticker, modulus) of every piece."""
    q = Pieces(n)
    cs = [
        [q.corner_name(k), sts[0], 3]
        for k, sts in enumerate(q.corners)
    ]
    es = [
        [q.edge_name(k), sts[0], 2] for k, sts in enumerate(q.edges)
    ]
    return cs + es


def puzzle(n):
    p = Prism(n)
    faces = list(p.faces)
    num = flat.numbers(n)
    return {
        "n": n,
        "faces": faces,
        "home": [faces.index(s[1]) for s in p.stickers],
        "stickers": [
            shape(flat.sticker_shape(s, n)) for s in p.stickers
        ],
        "centres": [shape(flat.centre_shape(f, n)) for f in faces],
        "outlines": [shape(o) for o in flat.outlines(n)],
        "width": 3 * n,
        "moves": {f: p.moves[f] for f in faces},
        "arrows": arrows(p),
        "num": [num[t] for t in range(len(p.stickers))],
        "refs": refs(n),
    }


def data():
    names = {"T": "white", "B": "yellow"}
    names |= {f"S{i}": c for i, c in enumerate(flat.SIDE)}
    return {
        "colours": {
            f: "rgb({},{},{})".format(*flat.RGB[c])
            for f, c in names.items()
        },
        "dark": sorted(flat.DARK),
        "names": names,
        "puzzles": {n: puzzle(n) for n in SIZES},
    }


def wrap_json(text, width):
    """Break JSON into lines at commas outside strings."""
    lines, start, last, quoted = [], 0, None, False
    for i, ch in enumerate(text):
        if ch == '"' and text[i - 1] != "\\":
            quoted = not quoted
        elif ch == "," and not quoted:
            last = i + 1
        if i - start >= width and last and last > start:
            lines.append(text[start:last].strip())
            start = last
    lines.append(text[start:].strip())
    return lines


def page():
    text = json.dumps(data(), separators=(",", ":"))
    body = "\n".join(wrap_json(text, 68))
    template = (HERE / "web_template.html").read_text()
    return template.replace("__DATA__", body)


def main():
    text = page()
    out = HERE / "web"
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(text)
    app = HERE / "android" / "app" / "src" / "main" / "assets"
    app.mkdir(parents=True, exist_ok=True)
    (app / "index.html").write_text(
        text.replace("<body>", '<body class="app">')
    )


if __name__ == "__main__":
    main()
