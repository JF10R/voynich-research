"""Bounded prefix extension under obligatory code words. A node ceiling is never a rejection."""
from functools import lru_cache


def steps(sequences, fixed, required=(), forbid=(), capacity=26, width=3, budget=100000):
    code=tuple(sorted(set(fixed)|set(required)))
    banned=frozenset(forbid)
    data=tuple(sorted(set(sequences),key=lambda x:(len(x),x)))
    calls=0
    def compatible(x,book):
        return x not in banned and not any(x.startswith(a) or a.startswith(x) for a in book)

    @lru_cache(None)
    def search(book):
        nonlocal calls
        if calls>=budget:
            raise TimeoutError
        calls+=1
        if len(book)>capacity:
            return None
        lex=set(book)
        waiting=set()
        forbids={a[:i] for a in lex for i in range(1,len(a))}
        for word in data:
            i=0
            while i<len(word):
                for n in range(1,min(width,len(word)-i)+1):
                    if word[i:i+n] in lex:
                        i+=n
                        break
                else:
                    if word[i:] in forbids:
                        return None
                    waiting.add(word[i:i+width])
                    break
        if not waiting:
            return book
        if len(book)+len({x[0] for x in waiting})>capacity:
            return None
        def choices(x):
            return tuple(x[:n] for n in range(1,len(x)+1)
                         if x[:n] not in banned and x[:n] not in forbids)
        domain=min((choices(x) for x in waiting),key=lambda v:(len(v),v))
        for step in domain:
            assert compatible(step,book)
            ans=search(tuple(sorted((*book,step))))
            if ans is not None:
                return ans
        return None

    if not all(0<len(x)<=width and compatible(x,code[:i]) for i,x in enumerate(code)):
        return dict(status="no",nodes=0,codes=[])
    try:
        found=search(code)
    except TimeoutError:
        return dict(status="unresolved",nodes=calls,codes=[])
    return dict(status="yes" if found is not None else "no",nodes=calls,codes=list(found or ()))
