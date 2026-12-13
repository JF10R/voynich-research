"""Test rotations and reflections on a dial. No plaintext model."""
from __future__ import annotations

from collections import Counter
from itertools import permutations,product
from math import gcd
from pathlib import Path
import argparse
import csv

from common import AREA, generate,mark,read_csv,results,rows,save
from arithmetic import basis,certify,differences

CORES={"A":"oCyaldkrneIt","B":"oydaeklCqntErSI"}


def weights(words,letters,mask):
    order={x:j for j,x in enumerate(letters)}
    signs=[-1 if mask>>i & 1 else 1 for i in range(len(letters))]
    table=[]
    for w in words:
        row=[0]*len(letters)
        parity=1
        for x in reversed(w):
            i=order[x]
            row[i]+=parity
            parity*=signs[i]
        table.append(row)
    return table


def direct(word,letters,mask,step,mod):
    state=0
    for x in word:
        i=letters.index(x)
        if (mask>>i)&1:
            state=-state
        state=(state+step[i])%mod
    return state


def brute(letters,words):
    a=tuple(permutations(range(3)))
    rank_counter=Counter()
    for mapping in product(a,repeat=len(letters)):
        mask=sum((0 if (row[1]-row[0])%3==1 else 1)<<i for i,row in enumerate(mapping))
        values=[]
        for w in words:
            h=0
            for x in w:
                h=mapping[letters.index(x)][h]
            values.append(h)
        if len(set(values))==1:
            rank_counter[mask]+=1
    for mask in range(1<<len(letters)):
        v=weights(words,letters,mask)
        same=3**len(basis(differences(v),3,True))
        assert same==rank_counter[mask]
        p=certify(list(range(len(words))),v,letters)
        if p["status"]=="stationary":
            assert same==1
    return dict(tested=6**len(letters),nonstationary=sum(rank_counter.values())-(1<<len(letters)))


def calibrate():
    examples=[("ab",["a","ab","b"]),("abc",["aa","babc","bc","aba"]),
              ("abc",["ba","aba","aaba","bbc"]),("abc",["bca","bc","ca","aa","bbba","bcbb"]),
              ("abcd",["bad","cab","baba","cd","abbd","dc"])]
    results=[dict(letters=l,paths=s,**brute(l,s)) for l,s in examples]
    exhibits=[]
    alphabet="abc"
    paths=["".join(p) for j in range(1,7) for p in product(alphabet,repeat=j)]
    for m in (3,4,5,6,12,25):
        step=[1,2,0]
        mask=6
        assert direct("ab",alphabet,mask,step,m)!=direct("ba",alphabet,mask,step,m)
        words=[w for w in paths if direct(w,alphabet,mask,step,m)==0]
        candidates={}
        for i in range(8):
            v=weights(words,alphabet,i)
            res=certify(list(range(len(v))),v,alphabet)
            if i==mask:
                assert all(sum(x*y for x,y in zip(row,step))%m==0 for row in v)
                assert res["status"]=="movement"
            candidates[i]=res["status"]
        exhibits.append(dict(modulus=m,mask=mask,steps=step,count=len(words),digest=mark(words),
                             candidates=candidates,three=brute(alphabet,words)))
    assert any(e["candidates"][0]=="stationary" for e in exhibits)
    return dict(direct=results,rotations=exhibits)


def core(group):
    entries=generate("both",group,"line")
    letters=CORES[group]
    select=[u for u in entries if set(u.code)<=set(letters)]
    assert len(select)==(31 if group=="A" else 97)
    known=set(letters)
    conclusion=[]
    while True:
        grew=False
        for line in entries:
            extra=[x for x in line.code if x not in known]
            if len(extra)==1:
                known.add(extra[0])
                conclusion.append(dict(id=line.id,word=line.code,add=extra[0]))
                grew=True
        if not grew:
            break
    return dict(group=group,core=letters,paths={q.id:q.code for q in select},
                order=[q.id for q in select],
                extend=conclusion,unresolved="".join(sorted(set("".join(q.code for q in entries))-known)))


def record(meta,rev,dst):
    letters=meta["core"]
    words=[meta["paths"][loc][::-1 if rev else 1] for loc in meta["order"]]
    n=len(letters)
    k=list(range(len(words)))
    hist=Counter()
    outcomes=Counter()
    extras=[]
    lookup=0
    with dst.open("x",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["mask","proof","status","three_states"])
        for mask in range(1<<n):
            a=weights(words,letters,mask)
            proof=certify(k,a,letters)
            status=proof["status"]
            outcomes[status]+=1
            hist[len(proof["minors"])]+=1
            kernel=[]
            if status!="stationary":
                kernel=basis(differences(a),3,True)
                lookup+=len(kernel)>0
                extras.append(dict(mask=mask,proof=proof,three=kernel))
            # Each pair of hex digits is a zero-based row ID within the core, in file order.
            cert=" ".join(str(t["det"])+":"+bytes(t["ids"]).hex() for t in proof["minors"])
            w.writerow([mask,cert,status,len(kernel)])
    return dict(group=meta["group"],reverse=int(rev),lines=len(words),types=n,
                tested=1<<n,stationary=outcomes["stationary"],other=len(extras),three=lookup,
                minors=sum(k*v for k,v in hist.items()),most=max(hist)),extras


def run(out,toy,checks_dir):
    if not __debug__:
        raise RuntimeError("Assertions required")
    results(out)
    if toy:
        save(out/"calibration.json",calibrate())
        return
    import json
    checks=calibrate()
    assert json.loads((checks_dir/"calibration.json").read_text())==json.loads(json.dumps(checks))
    stats=[]
    more={}
    for group in "AB":
        data=core(group)
        save(out/(group+".json"),data)
        for rev in (False,True):
            key=group+("-reversed" if rev else "-forward")
            report,extra=record(data,rev,out/(key+".csv"))
            stats.append(report)
            more[key]=extra
            print(report,flush=True)
    save(out/"extras.json",more)
    rows(out/"summary.csv",stats)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    p.add_argument("--toy",action="store_true")
    p.add_argument("--checks-dir",type=Path,default=AREA/"temoins-sens")
    run(**vars(p.parse_args()))
