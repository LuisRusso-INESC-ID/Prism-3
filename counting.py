"""Counting lower bounds: canonical move sequences of each length.

Consecutive turns of one face merge, and T and B commute, so a
canonical sequence never repeats a face and never has B before T
directly.  If fewer canonical sequences of length at most d exist
than positions, some position needs more than d moves.
"""

import sys

from prism import bound


def counting(n, metric):
    faces = ["T", "B"] + [f"S{i}" for i in range(n)]

    def cost_counts(f):
        p = n if f in "TB" else 4
        if metric == "h":
            return {1: p - 1}
        out = {}
        for k in range(1, p):
            c = min(k, p - k)
            out[c] = out.get(c, 0) + 1
        return out

    commute = {("B", "T")}
    if n >= 4:
        for i in range(n):
            for j in range(n):
                if (j - i) % n not in (0, 1, n - 1) and i > j:
                    commute.add((f"S{i}", f"S{j}"))
    total = [1]
    count = {}
    d = 0
    size = bound(n)
    while sum(total) < size:
        d += 1
        level = 0
        for f in faces:
            c = 0
            for cost, mult in cost_counts(f).items():
                if cost > d:
                    continue
                if cost == d:
                    c += mult
                for g in faces:
                    if g == f or (g, f) in commute:
                        continue
                    c += mult * count.get((g, d - cost), 0)
            count[(f, d)] = c
            level += c
        total.append(level)
    return d, total


if __name__ == "__main__":
    for n in range(
        3, int(sys.argv[1]) + 1 if len(sys.argv) > 1 else 6
    ):
        for metric in "hq":
            d, _ = counting(n, metric)
            print(n, metric, d)
