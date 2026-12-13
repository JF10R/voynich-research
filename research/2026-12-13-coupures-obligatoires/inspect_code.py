"""Proof checker independent of hull.py. Its recurrence runs forward on tails."""
from collections import defaultdict


def decodable(words):
    """Reachability form of the Sardinas–Patterson criterion."""
    code=set(words)
    if not code or "" in code:
        return False
    extending=defaultdict(set)
    for word in code:
        for i in range(1,len(word)):
            extending[word[:i]].add(word[i:])
    queue=list(set().union(*(extending[c] for c in code)))
    seen=set()
    while queue:
        t=queue.pop()
        if t in seen:
            continue
        if t in code:
            return False
        seen.add(t)
        queue.extend(extending.get(t,()))
        queue.extend(t[i:] for i in range(1,len(t)) if t[:i] in code)
    return True


def instant(words, reverse=False):
    code={x[::-1] if reverse else x for x in words}
    return "" not in code and not any(w[:i] in code for w in code for i in range(1,len(w)))


def decompose(w, code, lengths):
    suffix=[None]*(len(w)+1)
    suffix[-1]=()
    for i in range(len(w)-1,-1,-1):
        for n in lengths:
            j=i+n
            if j<=len(w) and suffix[j] is not None and w[i:j] in code:
                assert suffix[i] is None
                suffix[i]=(w[i:j],)+suffix[j]
    return suffix[0]


def check(source, cert, expected=None):
    if not __debug__:
        raise ValueError("Run with assertions enabled")
    mode=cert["mode"]
    assert mode in ("free","prefix","suffix")
    known=set(source)
    assert known and "" not in known
    for row in cert["steps"]:
        a,b,c,x,y=(row[k] for k in ("short","long","add","x","y"))
        assert a in known and b in known and c and c not in known
        assert b==(c+a if mode=="suffix" else a+c)
        if mode=="free":
            assert all(w in known for w in x+y)
            # a.(Y) = (a.c).X, so c is a concatenation of whole pieces.
            assert c+"".join(x)=="".join(y)
        else:
            assert not x and not y
        known.add(c)
    base=set(cert["base"])
    assert len(base)==len(cert["base"]) and base.issubset(known)
    assert decodable(base)
    if mode!="free":
        assert instant(base,mode=="suffix")
    lengths=sorted({len(q) for q in base})
    active=set()
    for w in set(source):
        v=decompose(w,base,lengths)
        assert v and "".join(v)==w
        active.update(v)
        if expected is not None:
            assert v==tuple(expected[w])
    assert active==base
    return len(base)
