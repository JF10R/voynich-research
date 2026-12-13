"""Test actual retrieval of held locations and the effect of multiple possible readings."""
from __future__ import annotations

import argparse
import random
from collections import Counter
from itertools import chain
from pathlib import Path
from tempfile import TemporaryDirectory

from channels import (BASE, PLANS, lengths, mark, reference_texts, results, rule_id, rows, save,
                      symbols, take)
from fixtures import codebook, carry_bits, carry_joint, masks
from locate import binary, crossing, high, possible, scan, summary, witness
from segments import segments

STYLES=("forward","reverse","free")


def brute(tmp,exe):
    rng=random.Random(1345121)
    samples={"triple": [(1,1,1,2)], "nested":[(8,9,7),(3,9,7)],
             "none":[(),(5,),(4,)],"single":[(3,)],"double":[(0,0,1),(2,1,1)]}
    for n in range(65):
        active=rng.randint(1,10)
        seq=[tuple(rng.choices(range(active),k=rng.randint(0,7))) for _ in range(rng.randint(1,5))]
        if not any(seq):
            seq=[(1,1)]
        samples[str(n)]=seq
    documents={("test",str(k)):s for k,s in enumerate(["a","a"*8,"bbabbaabb","abc"*20,
                "ab"*15,"bbbaababbabc"]+["".join(rng.choices("abcd",k=rng.randint(9,51))) for _ in range(9)])}
    calls={(key,mode):(s,mode) for key,s in samples.items() for mode in STYLES}
    scores=scan(tmp,exe,calls,documents)
    starts=queries=reps=0
    for name,(seq,mode) in calls.items():
        width=sum(map(len,seq))
        for book,text in documents.items():
            if width>len(text):
                assert book not in scores[name]
                continue
            n=len(text)-width+1
            hit=[i for i in range(n) if possible(seq,text[i:i+width],mode)]
            expected=(n,len(hit),hit[0] if hit else -1,hit[-1] if hit else -1)
            assert expected==scores[name][book]
            starts+=n
            queries+=1
    for text in documents.values():
        for k in (2,3,4):
            prefix=crossing(text,k)
            for n in range(1,len(text)+1):
                counts=[witness([text[i:i+n]],k) for i in range(len(text)-n+1)]
                assert high(prefix,k,n)==(max(counts),counts.index(max(counts)))
                reps+=len(counts)
    return dict(equality_cases=queries,equality_starts=starts,repeat_starts=reps)


def make(data,rule,text,style,rng):
    # A separate physical packet for each sample (empty bit packets are allowed).
    pool=([a+"|"+b for a in "ylnrmosdka" for b in "oqdktapsyl"]
          if rule is None else list(range(32)))
    book,key=codebook(pool,48 if rule is None else 32,text,rng)
    built=[]
    recovered=[]
    for i,((loc,hand,words),plain) in enumerate(zip(data,take(text,lengths(data,rule)),strict=True)):
        ordered=plain[::-1] if style=="reverse" or (style=="free" and i%2==0) else plain
        codes=[rng.choice(book[c]) for c in ordered]
        w,_=carry_joint(words,codes) if rule is None else carry_bits(words,codes,rule)
        built.append((loc,hand,w))
        recovered.append(ordered)
    seq=symbols(built,rule)
    assert ["".join(key[x] for x in q) for q in seq]==recovered
    return seq,mark(key),mark(built)


def plants(tmp,exe,docs):
    rng=random.Random(13122671)
    long,_=segments()
    samples=[("J",name,None,s) for name,s in long.items()]
    src=masks()
    for mode in ("V","R"):
        for i,p in enumerate(PLANS):
            rule=(i,"LR"[i%2],(2*i+int(mode=="V"))%5)
            data=list(chain.from_iterable(src[mode,p]))
            samples.append((mode,p,rule,data))
    query,truth,meta={},{},{}
    for book in sorted(docs):
        at=4139
        text=docs[book]
        for mode,plan,rule,source in samples:
            n=sum(lengths(source,rule))
            for style in STYLES:
                target=text[at:at+n]
                assert len(target)==n
                seq,h,b=make(source,rule,target,style,rng)
                assert possible(seq,target,style)
                ident=(mode,plan,book[1],style)
                mixed=list(chain.from_iterable(seq))
                rng.shuffle(mixed)
                negative=take(mixed,list(map(len,seq)))
                assert Counter(mixed)==Counter(chain.from_iterable(seq))
                query[ident]=(seq,style)
                query[ident+("shuffle",)]=(negative,style)
                truth[ident]=book,at
                meta[ident]=dict(mode=mode,plan=plan,rule=rule_id(rule) if rule else "J",
                                 source=book[1],style=style,index=at,n=n,
                                 key_hash=h,carrier_hash=b,plaintext=mark(target))
                at+=n+101
    # Searching the planted documents themselves without giving the scanner their locations.
    # The auxiliary single-window checks cannot participate in the totals.
    hits=scan(tmp,exe,query,docs,truth)
    for ident,(book,at) in truth.items():
        assert hits[ident][book][1]>0
        assert hits[ident][book][2]<=at<=hits[ident][book][3]
        pos=summary(hits[ident])
        neg=summary(hits[ident+("shuffle",)])
        assert pos["survive"]>=1
        yield dict(**meta[ident],**pos,included=1,
                   shuffled=neg["survive"],shuffled_same=int(possible(query[ident+("shuffle",)][0],
                   docs[book][at:at+meta[ident]["n"]],ident[-1])))


def run(out):
    if not __debug__:
        raise RuntimeError("Assertions required")
    results(out)
    with TemporaryDirectory() as folder:
        tmp=Path(folder)
        exe=binary(tmp)
        test=brute(tmp,exe)
        print(test,flush=True)
        save(out/"toy.json",test)
        library=reference_texts()
        controls={("original",k):library["original",k] for k in ("latin:celsus","italien:59047")}
        data=list(plants(tmp,exe,controls))
        assert len(data)==84
        rows(out/"plants.csv",data)
        print(len(data),"planted",sum(r["survive"]==1 for r in data),"unique",flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    run(**vars(p.parse_args()))
