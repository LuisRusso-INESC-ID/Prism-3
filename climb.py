"""Hill climbing for deep positions of Prism_3.

Starting from the deepest positions found so far, solve all their
neighbours optimally with ida.c and keep those that are deeper.
Usage: climb.py METRIC START_FILE OUT_FILE HOURS
"""

import subprocess
import sys
import time
from pathlib import Path

import numpy as np

CO, EO = 243, 256


def load(metric):
    names = Path(f"tables/moves_{metric}.txt").read_text().split()
    k = len(names)

    def table(name, rows):
        a = np.fromfile(f"tables/{name}_{metric}.bin", dtype=np.int32)
        return a.reshape(rows, k)

    return (
        k,
        table("cp", 720),
        table("co", CO),
        table("ep", 362880),
        table("eo", EO),
    )


def neighbours(state, tabs):
    k, cp, co, ep, eo = tabs
    a, b, x, y = state
    return {
        (cp[a, m], co[b, m], ep[x, m], eo[y, m]) for m in range(k)
    }


def solve(metric, states, workers=6):
    chunks = [states[i::workers] for i in range(workers)]
    procs = []
    for ch in chunks:
        text = "".join(" ".join(map(str, s)) + "\n" for s in ch)
        p = subprocess.Popen(
            ["./ida", metric],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
        )
        procs.append((p, ch, text))
    out = {}
    for p, ch, text in procs:
        res, _ = p.communicate(text)
        for s, line in zip(ch, res.splitlines()):
            out[s] = int(line.split()[0])
    return out


def main():
    metric, start, outname, hours = sys.argv[1:5]
    tabs = load(metric)
    deadline = time.time() + float(hours) * 3600
    best = [
        tuple(map(int, line.split()[:4]))
        for line in Path(start).read_text().splitlines()
        if line.strip()
    ]
    depth = int(sys.argv[5])
    seen = set(best)
    with open(outname, "a") as log:
        climb(metric, tabs, best, depth, seen, log, deadline)


def climb(metric, tabs, best, depth, seen, log, deadline):
    while best and time.time() < deadline:
        cand = set()
        for s in best[:20]:
            cand |= neighbours(s, tabs)
        cand = [c for c in cand if c not in seen]
        seen.update(cand)
        if not cand:
            break
        res = solve(metric, cand)
        deeper = [s for s, d in res.items() if d > depth]
        same = [s for s, d in res.items() if d == depth]
        if deeper:
            depth = max(res[s] for s in deeper)
            best = [s for s in deeper if res[s] == depth]
        else:
            best = same + best[20:]
        for s in best[:5]:
            print(depth, *s, file=log, flush=True)
        print(depth, len(best), len(seen), flush=True)


if __name__ == "__main__":
    main()
