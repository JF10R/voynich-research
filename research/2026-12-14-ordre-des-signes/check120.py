"""Exhaustive small-case controls against independent definitions."""
from itertools import product,combinations,permutations
from collections import Counter
from fractions import Fraction
from pathlib import Path
import random,json
import constraints120 as test

HOME=Path(__file__).resolve().parent
OUT=HOME/'resultats'/'01-controles'
SEED=1201412


def exact(w,mode):
    if mode=='L':
        return list(w)==sorted(w)
    sides=(w,) if mode=='C' else (w,w[::-1])
    return any(sum(a>b for a,b in zip(z,z[1:]+z[:1]))<=1 for z in sides)


def min_degree(words,signs,mode,ks,bs):
    """Search all partial functions to an ordered alphabet of equal size.
    Zero is the silent value. All assignments to repeated ranks allowed.
    """
    minima={(k,b):Fraction(2) for k in ks for b in bs}
    maxima={k:0 for k in ks}
    counts=Counter(''.join(words))
    for t in product(range(len(signs)+1),repeat=len(signs)):
        levels=set(t)-{0}
        if not levels or levels!=set(range(1,1+len(levels))):
            continue
        label=dict(zip(signs,t))
        silent=sum(counts[x] for x in signs if not label[x])
        dec=[tuple(label[x] for x in w if label[x]) for w in words]
        wrong={j for j,w in enumerate(dec) if not exact(w,mode)}
        if len(wrong)>max(ks):
            continue
        extra=[i for i in range(len(words)) if i not in wrong]
        for d in range(max(ks)-len(wrong)+1):
            for also in combinations(extra,d):
                gone=wrong.union(also)
                mass=Counter(x for j,w in enumerate(dec) if j not in gone for x in w)
                if not mass:
                    continue
                share=Fraction(max(mass.values()),sum(mass.values()))
                for k in ks:
                    if k<len(gone):
                        continue
                    maxima[k]=max(maxima[k],len(mass))
                    for b in bs:
                        if b>=silent:
                            minima[k,b]=min(minima[k,b],share)
    return maxima,minima


def check():
    checks={}
    tiny=0
    alphabet='abcd'
    for n in range(1,7):
        for t in product(alphabet,repeat=n):
            w=''.join(t)
            for mode in test.MODES:
                assert test.valid(w,alphabet,mode)==exact(w,mode)
                tiny+=1
    checks['ordered_words_checked']=tiny
    cases={
    'L': [(['ab','ba'],False),(['abb','bbcd'],True),(['aba'],False)],
    'C': [(['ab','ba'],True),(['abac'],False),(['aba'],True),
          (['cab','abc'],True),(['cab','acb'],False),(['abab'],False)],
    'D': [(['abac'],False),(['aba'],True),(['abc','acb'],True),
          (['abcd','adcb'],True),(['abcd','abdc'],False),(['abab'],False)]}
    for mode,trials in cases.items():
        for words,answer in trials:
            table=test.Table(words)
            assert (not table.obstruction(mode,0))==answer
            assert any(all(exact(tuple(p.index(x) for x in w),mode) for w in words)
                       for p in permutations(table.chars))==answer
    checks['named_examples']=sum(map(len,cases.values()))
    rng=random.Random(SEED)
    counts=Counter()
    for j in range(90):
        abc=alphabet[:3+j%2]
        words=[''.join(rng.choices(abc,k=rng.randint(2,7))) for _ in range(4+j%4)]
        words+=list(abc)
        table=test.Table(words)
        bs=sorted({0,table.total//5,table.total//3})
        ks=(0,1,2)
        for mode in test.MODES:
            mx,mn=min_degree(words,abc,mode,ks,bs)
            for k in ks:
                bound=table.bound(mode,k)
                edges=table.obstruction(mode,k)
                assert all(table.mask(bound)&e!=e for e in edges)
                brute=max(i.bit_count() for i in range(1<<len(abc)) if not any(i&e==e for e in edges))
                assert brute==len(bound)>=mx[k]
                counts[mode+'_rank_checks']+=1
                counts[mode+'_rank_tight']+=int(len(bound)==mx[k])
                clumps=table.clumps(mode,k,bs)
                restricted=table.clumps(mode,k,bs,2)
                for b in bs:
                    assert restricted[b][0]<=clumps[b][0]
                    share=max(clumps[b][0],table.star(mode,k,b)[0])
                    assert share<=mn[k,b],(mode,words,k,b,share,mn[k,b])
                    counts[mode+'_share_checks']+=1
                    counts[mode+'_share_tight']+=int(share==mn[k,b])
    checks.update(counts)
    checks['passed']=True
    print(checks)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'small.json').write_text(json.dumps(checks,sort_keys=True,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    assert __debug__
    check()
