"""Word-internal permutations, with injective or many-to-one keys."""
from hebrew118 import *
DST=OUT/'02-colonnes'


def signatures(ws):
    groups=defaultdict(list)
    for c in sorted(set(''.join(ws))):
        groups[tuple(w.count(c) for w in ws)].append(c)
    return dict(groups)


def classes(cipher,plain):
    left=signatures(cipher)
    right=signatures(plain)
    if {sig:len(g) for sig,g in left.items()}!={sig:len(g) for sig,g in right.items()}:
        return ()
    assert cipher and all(cipher)
    return tuple((tuple(chars),tuple(right[sig])) for sig,chars in left.items())


def keys(pairs):
    if not pairs:
        return
    orders=[itertools.permutations(target) for _,target in pairs]
    for order in itertools.product(*orders):
        yield {x:y for (src,_),ys in zip(pairs,order) for x,y in zip(src,ys)}


def predicted(classes,w):
    """Bag agreed by all keys iff occurrence counts tie within every class."""
    cnt=Counter(w)
    letters=[]
    for xs,ys in classes:
        n=cnt[xs[0]]
        if any(cnt[x]!=n for x in xs):
            return None
        letters.extend(n*''.join(ys))
    if len(letters)!=len(w):
        return None
    return bag(letters)


def exact_fit(key,cipher,plain):
    return all(bag(''.join(key[s] for s in w))==bag(z) for w,z in zip(cipher,plain,strict=True))


def as_tuple(k):
    return tuple(sorted(k.items()))


def backtrack(cipher,plain,injective):
    """Independent CSP. Guess the image of the glyph with least room."""
    if list(map(len,cipher))!=list(map(len,plain)):
        return
    left=sorted(set(''.join(cipher)))
    right=sorted(set(''.join(plain)))
    if len(left)<len(right) or (injective and len(left)!=len(right)):
        return
    slots=[Counter(s) for s in plain]
    needed={x:[(i,w.count(x)) for i,w in enumerate(cipher) if x in w] for x in left}
    made={}
    def allowed(x):
        return [y for y in right if not (injective and y in made.values()) and
                all(slots[j][y]>=n for j,n in needed[x])]
    def go():
        if len(made)==len(left):
            assert exact_fit(made,cipher,plain)
            yield made.copy()
            return
        _,x,ys=min((len(opts),x,opts) for x in left if x not in made for opts in [allowed(x)])
        for y in ys:
            made[x]=y
            for j,n in needed[x]:
                slots[j][y]-=n
            yield from go()
            for j,n in needed[x]:
                slots[j][y]+=n
            del made[x]
    yield from go()


def tests():
    words=['a','b','aa','ab','ba','bb','aaa','aab','aba','baa','abb','bab','bba','bbb']
    n=sides=0
    for cipher in itertools.product(words,repeat=2):
        allow=[[w for w in words if len(w)==len(c)] for c in cipher]
        letters=sorted(set(''.join(cipher)))
        for plain in itertools.product(*allow):
            n+=1
            for strict in (True,False):
                oracle={as_tuple(k) for vals in itertools.product('ab',repeat=len(letters))
                        for k in [dict(zip(letters,vals))]
                        if (not strict or len(set(vals))==len(vals)) and exact_fit(k,cipher,plain)}
                assert oracle==set(map(as_tuple,backtrack(cipher,plain,strict)))
                if strict:
                    g=classes(cipher,plain)
                    assert oracle==set(map(as_tuple,keys(g)))
                    for w in words+['c']:
                        options={bag(''.join(dict(k)[x] for x in w)) for k in oracle if set(w)<=set(letters)}
                        assert predicted(g,w)==(next(iter(options)) if len(options)==1 else None)
                        sides+=1
    rng=random.Random(SEED)
    cases=0
    for size in [22,27]:
        for nkeys in [9,12,14]:
            alphabet=ALPHA+(FINAL if size==27 else '')
            for _ in range(80):
                src=rng.sample(alphabet,nkeys)
                decoder=dict(zip('ABCDEFGHIJKLMNOP'[:nkeys],src))
                cipher=[''.join(rng.choices(list(decoder),k=rng.randint(2,7))) for _ in range(10)]
                plain=[''.join(decoder[x] for x in rng.sample(w,len(w))) for w in cipher]
                tab=classes(cipher,plain)
                assert tab and all({decoder[x] for x in a}==set(b) for a,b in tab)
                assert set(map(as_tuple,backtrack(cipher,plain,True)))==set(map(as_tuple,keys(tab)))
                # Deliberately use two different glyphs for one source letter.
                expanded=cipher+['A','!']
                target=plain+[decoder['A']]*2
                assert not classes(expanded,target)
                assert next(backtrack(expanded,target,False),None)
                cases+=1
    rpt=dict(paired_examples=n,prediction_checks=sides,hidden_keys=cases,homophones=cases,gate=True)
    dump(DST/'checks.json',rpt)
    print(rpt)


if __name__=='__main__':
    tests()
