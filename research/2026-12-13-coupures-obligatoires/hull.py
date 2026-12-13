"""Least free and right/left unitary closures of finite samples. No language or formatting model."""
from __future__ import annotations

from collections import defaultdict, deque
from itertools import accumulate


def ordered(words):
    return sorted(set(words), key=lambda w:(len(w),w))


def prefixes(code):
    """Index proper prefixes, retaining every possible right remainder."""
    split=defaultdict(list)
    for w in ordered(code):
        for j in range(1,len(w)):
            split[w[:j]].append(w[j:])
    return split


def discharge(code, split):
    """For each suffix s admitting s X = Y, supply X and Y factored over code.

    Work backwards in the graph of unmatched suffixes. Here s and t are
    residuals, c is a code. If t X = Y and s = c t, then s X = c Y.
    If c = s t, then s Y = c X. A residual equal to one code is terminal.
    """
    nodes={w[i:] for w in code for i in range(len(w))}
    back=defaultdict(list)
    for s in ordered(nodes):
        for j in range(1,len(s)):
            if s[:j] in code:
                back[s[j:]].append((s,s[:j],False))
        for t in split.get(s,()):
            back[t].append((s,s+t,True))
    result={w:((),(w,)) for w in ordered(code)}
    todo=deque(result)
    while todo:
        t=todo.popleft()
        x,y=result[t]
        for s,c,flip in back[t]:
            if s in result:
                continue
            result[s]=(y,(c,)+x) if flip else (x,(c,)+y)
            todo.append(s)
    return result


def hull(words, mode="free"):
    """Return a code and an acyclic proof for each derived member."""
    if mode not in ("free","prefix","suffix"):
        raise ValueError(mode)
    reverse=mode=="suffix"
    def orient(w):
        return w[::-1] if reverse else w
    source={orient(w) for w in words}
    if not source or "" in source:
        raise ValueError("A nonempty sample of nonempty strings is required.")
    code=set(source)
    known=set(source)
    steps=[]
    rounds=0
    while True:
        choices=prefixes(code)
        ok=discharge(code,choices) if mode=="free" else None
        replace={}
        for p in ordered(code):
            for s in choices.get(p,()):
                if ok is not None and s not in ok:
                    continue
                # Smallest p is deterministic. No ranking of language is involved.
                w=p+s
                if w in replace:
                    continue
                replace[w]=s
                if s not in known:
                    x,y=ok[s] if ok is not None else ((),())
                    assert ok is None or s+"".join(x)=="".join(y)
                    steps.append(dict(short=orient(p),long=orient(w),add=orient(s),x=list(x),y=list(y)))
                    known.add(s)
        if not replace:
            break
        updated=(code-set(replace))|set(replace.values())
        assert sum(map(len,updated))<sum(map(len,code))
        code=updated
        rounds+=1
    # Prune unused derivations. Input completeness is verified by segmentation.
    needed=set(code)
    kept=[]
    for d in reversed(steps):
        if orient(d["add"]) in needed:
            kept.append(d)
            needed.update(map(orient,[d["short"],d["long"],*d["x"],*d["y"]]))
    return dict(mode=mode,base=ordered(map(orient,code)),steps=kept[::-1],rounds=rounds)


def parse(word, code, longest=None):
    """Return the unique factorization, or None outside the submonoid."""
    n=len(word)
    maxlen=max(map(len,code),default=0) if longest is None else longest
    previous={0:None}
    for i in range(n):
        if i not in previous:
            continue
        for j in range(i+1,min(n,i+maxlen)+1):
            if word[i:j] in code:
                if j in previous:
                    raise ValueError("Ambiguous code")
                previous[j]=i
    if n not in previous:
        return None
    seq=[]
    while n:
        i=previous[n]
        seq.append(word[i:n])
        n=i
    return tuple(reversed(seq))


def cutset(parts):
    return set(accumulate(map(len,parts[:-1])))


def solution(code, words):
    code=set(code)
    longest=max(map(len,code))
    return {w:parse(w,code,longest) for w in ordered(words)}


def candidate_unit(base, w, mode):
    """If w itself is a code it must be in the enlarged hull as an atom."""
    proof=hull([*base,w],mode)
    pieces=parse(w,set(proof["base"]))
    assert pieces
    return pieces,proof


def at_offset(base, carrier, w, i, mode):
    """Exact compatibility of w with this position inside a single forced piece."""
    assert carrier in base and carrier.startswith(w,i)
    if len(carrier)==len(w):
        return True
    left,right=carrier[:i],carrier[i+len(w):]
    proof=hull([*base,w,*filter(None,(left,right))],mode)
    return parse(w,set(proof["base"]))==(w,)
