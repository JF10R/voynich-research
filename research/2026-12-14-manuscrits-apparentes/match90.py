"""Search without ever consulting the hidden image of a query during retrieval."""
from dataclasses import dataclass
from pathlib import Path
from itertools import groupby
from collections import defaultdict
import numpy as np
from acquire90 import sources

SCANS = ("ox", "bl", "vat", "apul", "basel")
PLANTS = ("jac", "m652", "nap") + SCANS


def read(book, cache, include=None):
    pool = sources("yale.csv") if book == "yale" else sources()
    chosen = [r for r in pool if r["book"] == book and
              (r["status"] == "available" if include is None else r["status"] in include)]
    kept, desc = [], []
    for row in chosen:
        path = cache / (row["item"] + ".npy")
        if path.exists():
            kept.append(row)
            desc.append(np.load(path, allow_pickle=False))
    return kept, np.array(desc, dtype=np.float64)


def series(rows):
    """Positions starting four consecutive available items. Gaps cannot close up."""
    starts = []
    for i in range(len(rows) - 3):
        run = rows[i:i+4]
        if int(run[-1]["order"]) - int(run[0]["order"]) != 3:
            continue
        if run[0]["book"] == "ox" and int(run[-1]["order"]) > 163:
            continue   # after 081r the digitized succession skips 081v
        if run[0]["book"] == "m652":
            fol = [int(r["label"].rstrip("rv")) for r in run]
            if any(b - a > 1 for a, b in zip(fol, fol[1:])):
                continue
        starts.append(i)
    return np.array(starts, dtype=int)


def unit(a):
    return a / np.maximum(1.e-14, np.linalg.norm(a, axis=-1, keepdims=True))


def rep(a, method):
    """Rows are independent of hidden query pages. Recenter within visible query or gallery."""
    z = a - a.mean(axis=0, keepdims=True)
    cls = unit(z[:, 0])
    pooled = unit(z[:, 1])
    grid = unit(z[:, 2:]).reshape(len(a), -1) / 4.
    if method == "cls":
        return cls
    if method == "patch":
        return pooled
    if method == "grid":
        return grid
    if method == "mix":
        return np.column_stack([cls, pooled, grid]) / np.sqrt(3.)
    if method == "object":
        return np.column_stack([cls, pooled]) / np.sqrt(2.)
    raise ValueError(method)


def ranks(query, gallery, method):
    scores = np.round(rep(query, method) @ rep(gallery, method).T, 7)
    # Stable tie break for deterministic choice. All counts below use integer ranks.
    return np.argsort(np.argsort(-scores, axis=1, kind="stable"), axis=1, kind="stable") + 1


@dataclass
class Gallery:
    rows: list
    starts: np.ndarray
    ranks: np.ndarray

    def keys(self, start):
        return tuple(r["match"] for r in self.rows[start:start+4])


def galleries(query, books, cache, method):
    out = {}
    for b in books:
        r, d = read(b, cache)
        s = series(r)
        if not len(s):
            raise ValueError(b)
        out[b] = Gallery(r, s, ranks(query, d, method))
    return out


def predict(galleries, x, y):
    options = []
    for b, g in galleries.items():
        a = g.starts
        product = g.ranks[x, a] * g.ranks[y, a + 2]
        j = product.argmin()
        start = int(a[j])
        options.append((int(product[j]) / len(g.rows)**2, b, start))
    _, b, i = min(options)
    return b, i


def keys(qrows, i):
    return tuple(a["match"] for a in qrows[i:i+4])


def documented(qrows, gs):
    """Build non-overlapping positive series, before looking at ranks."""
    present = defaultdict(list)
    for b, g in gs.items():
        for i in g.starts:
            if all(g.keys(i)):
                present[g.keys(i)].append((b, int(i)))
    cases = []
    for i in series(qrows):
        target = present.get(keys(qrows, i))
        if target and (not cases or i >= cases[-1][0] + 4):
            cases.append((int(i), target))
    return cases
