"""Pure Python certificate checker. Doesn't use NumPy, a floating-point tolerance or a solver."""
from __future__ import annotations

from collections import Counter
from itertools import combinations
from pathlib import Path
import json


def verify(seq, cert):
    labels = sorted({c for row in seq for c in row})
    lookup = {c: i for i, c in enumerate(labels)}
    n = len(labels)
    assert labels == cert["vertices"]
    adj = Counter()
    for row in seq:
        for j in range(1, len(row)):
            i, k = lookup[row[j-1]], lookup[row[j]]
            adj[min(i, k), max(i, k)] += 1
    loops = sum(adj[i, i] for i in range(n))
    assert loops == cert["loops"]
    total = sum(adj.values())
    assert total == cert["edges"]
    black = set(cert["black"])
    assert black <= set(range(n))
    cut = sum(v for (i, k), v in adj.items() if (i in black) ^ (k in black))
    assert cut == cert["changes"]
    f = cert["gram"]
    s = cert["scale"]
    assert isinstance(s, int) and s > 0 and len(f) == len(cert["diagonal"]) == n
    assert all(len(row) == i+1 and all(isinstance(y, int) for y in row)
               for i, row in enumerate(f))
    # The off-diagonal target equals s² times the count on each undirected edge.
    # Pay both endpoints of each absolute residual. This makes the remainder
    # symmetric diagonally dominant with nonnegative diagonal, hence PSD.
    d = [sum(x*x for x in row) for row in f]
    for i, k in combinations(range(n), 2):
        cost = abs(s*s*adj[i, k] - sum(x*y for x, y in zip(f[i], f[k])))
        d[i] += cost
        d[k] += cost
    assert d == cert["diagonal"]
    cap = min(total-loops, (2*(total-loops)*s*s+sum(d))//(4*s*s))
    assert cut <= cap == cert["upper"]
    return cap


def check_bundle(folder):
    count = 0
    for f in sorted(Path(folder).glob("*.json")):
        data = json.loads(f.read_text(encoding="utf8"))
        if not isinstance(data, dict) or "certificate" not in data:
            continue
        verify(data["sequences"], data["certificate"])
        count += 1
    if not count:
        raise ValueError("No certificates")
    return count


if __name__ == "__main__":
    import sys
    if not __debug__:
        raise ValueError("Assertions are required")
    print("Verified", check_bundle(sys.argv[1]), "integer certificates")
