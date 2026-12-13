"""Rigorous upper certificates for binary alternation. All assertions on bounds use integers.

No external optimiser. Floating point is used to find a good witness only. The
off-diagonal residual of ANY proposed Gram factor can be paid row-by-row.
"""
from __future__ import annotations

from collections import Counter
from itertools import pairwise, product
import random
import numpy as np

SCALE = 1000000


def graph(rows):
    labels = sorted({x for row in rows for x in row})
    order = {k: i for i, k in enumerate(labels)}
    edge = Counter(tuple(sorted((order[a], order[b]))) for row in rows for a, b in pairwise(row))
    loops = sum(n for (a, b), n in edge.items() if a == b)
    adj = np.zeros((len(labels), len(labels)), dtype=np.int64)
    for (a, b), weight in edge.items():
        if a != b:
            adj[b, a] = adj[a, b] = weight
    assert int(adj.sum()) == 2 * (edge.total()-loops)
    return labels, adj, loops


def cut_count(seq, black):
    return sum((a in black) != (b in black) for row in seq for a, b in pairwise(row))


def exhaustive(rows):
    labels, _, _ = graph(rows)
    if len(labels) > 18:
        raise ValueError("Control graph too large")
    return max(cut_count(rows, {k for k, b in zip(labels, bits) if b})
               for bits in product((0, 1), repeat=len(labels)))


def separation(adj):
    """Feasible primal then dual for maxcut. The dual is only a hint."""
    n = len(adj)
    if n == 0 or not np.any(adj):
        return np.ones((n, 1)), np.zeros(n)
    a = adj.astype(float)
    rng = np.random.default_rng(718523)
    rank = min(n, 2 + int(np.ceil(np.sqrt(2*n))))
    r = rng.normal(size=(n, rank))
    r /= np.linalg.norm(r, axis=1)[:, None]
    active = np.flatnonzero(a.sum(1))
    # Reuse the fast BLAS product for sign-normalized coordinate descent.
    # Recompute neighbor sums each sweep, then use the newest rows in order.
    for it in range(550):
        last = r.copy()
        for j in rng.permutation(active):
            row = a[j] @ r
            norm = float(np.sqrt(row @ row))
            if norm > 1e-14:
                r[j] = -row/norm
        if it % 8 == 7:
            d = -np.einsum("ij,ij->i", a @ r, r)
            mineig = np.linalg.eigvalsh(a+np.diag(d))[0]
            if mineig*n > -1e-4 or np.max(np.abs(last-r)) < 1e-10:
                break
    d = -np.einsum("ij,ij->i", a @ r, r)
    return r, d


def round_cut(a, r):
    n = len(a)
    if not n:
        return 0, []
    rng = np.random.default_rng(718524)
    signed = np.where((r @ rng.normal(size=(r.shape[1], 96))) > 0, 1, -1).astype(np.int64)
    gain = a @ signed
    candidates = []
    for j in range(signed.shape[1]):
        s, g = signed[:, j].copy(), gain[:, j].copy()
        while True:
            flip = s*g
            i = int(flip.argmax())
            if flip[i] <= 0:
                break
            g -= 2*s[i]*a[:, i]
            s[i] *= -1
        if s[0] == -1:
            s *= -1
        candidates.append((int((a.sum()-s@g)//4), tuple(np.flatnonzero(s < 0).tolist())))
    value, which = max(candidates)
    return value, list(which)


def gram_bound(adj, hint):
    """Turn a possibly inaccurate diagonal dual into an exact certificate."""
    n = len(adj)
    if n == 0:
        return 0, [], []
    a = adj.astype(float) + np.diag(hint)
    eig = float(np.linalg.eigvalsh(a)[0])
    shift = max(0., -eig) + 1e-7
    f = np.linalg.cholesky(a+np.eye(n)*shift)
    b = np.rint(f*SCALE).astype(np.int64)
    # Cauchy-Schwarz bounds every absolute dot product by the larger squared norm.
    # Sum Python integers for norms, then certify that no int64 product can wrap.
    factor = [row[:i+1].tolist() for i, row in enumerate(b)]
    norms = [sum(x*x for x in row) for row in factor]
    s2 = SCALE*SCALE
    assert max(norms) + int(adj.max())*s2 < 2**62
    residual = b@b.T - adj*s2
    diagonal = [sum(abs(int(x)) for x in row) for row in residual]
    assert [int(v) for v in residual.diagonal()] == norms
    upper = (int(adj.sum())*s2 + sum(diagonal))//(4*s2)
    return upper, factor, diagonal


def certificate(rows):
    labels, a, loops = graph(rows)
    off = int(a.sum()//2)
    r, hint = separation(a)
    score, chosen = round_cut(a, r)
    upper, b, diag = gram_bound(a, hint)
    assert cut_count(rows, {labels[i] for i in chosen}) == score
    assert score <= min(upper, off)
    return dict(vertices=labels, changes=score, black=chosen, loops=loops,
                edges=off+loops, upper=min(off, upper), gram=b,
                scale=SCALE, diagonal=diag)


def toy_checks():
    rng = random.Random(98453)
    cases = [[], ["z"], ["aaaa"], ["abaa"], ["abca"], ["abcdefgh"], ["ab", "bc", "ca"]]
    sizes = Counter()
    for n in range(1, 11):
        for _ in range(6):
            cases.append([[rng.randrange(n) for _ in range(rng.randrange(1, 25))]
                          for _ in range(rng.randrange(1, 8))])
    for example in cases:
        c = certificate(example)
        optimum = exhaustive(example)
        assert c["changes"] <= optimum <= c["upper"]
        sizes[c["upper"]-optimum] += 1
    assert certificate(["abca"])["upper"] == 2  # 3-cycle
    assert certificate(["aaaa"])["upper"] == 0
    assert certificate(["ab", "ba"])["upper"] == 2
    return dict(n=len(cases), excess=dict(sizes))
