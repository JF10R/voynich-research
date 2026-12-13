"""Fresh synthetic data and positive and negative structural controls before transcription tests."""
from __future__ import annotations

from collections import Counter
from itertools import product,chain,permutations
from random import Random
from tempfile import TemporaryDirectory
from pathlib import Path
import argparse
import json

from common import AREA, STUDY, geometry, mark, read_csv, rows, results, save
from arithmetic import solve, counts, normalize, certify
from check import verify_minors, verify_graph
from fold import fold, independent, follow, complete
from channels import control_texts, reference_texts, LETTRES, AUTHORS, take
from reader import trial, compare, matrix, prepare
from notices import trim
from hidden import ref_index,find_ref

ALPH="ABCDEFGHIJKLMNOPQRSTUV"
MODES=("check","stop")
PRIMES=(2,3,5)
SEED=9013489


def mechanical():
    """Direct finite enumeration on small graphs including noncommutative cases."""
    rng=Random(SEED)
    tested=decisions=poss=closed=0
    toy=[["a","ab","b"],["ab","ba","aa","bb"],["aaaa","aa"],["abc","cab","ba"]]
    for i in range(88):
        k=2+i%2
        toy.append(["".join(rng.choices("abc"[:k],k=rng.randint(1,6)))
                    for _ in range(rng.randint(3,10))])
    for words in toy:
        x=fold(words)
        y=independent(words)
        assert all(y[k]==x[k] for k in ("end","states","edges"))
        verify_graph(words,x)
        classes=sorted(set("".join(words)))
        names=list(range(len(words)))
        proof=certify(names,counts(words,classes),classes)
        verify_minors(proof,classes,dict(zip(names,words)))
        if x["states"]==1:
            assert proof["status"]!="movement"
            closed+=1
        for degree in (2,3):
            ok=False
            for z in product(list(permutations(range(degree))),repeat=len(classes)):
                t=dict(zip(classes,z))
                final,used=follow(words,t)
                decisions+=1
                if len(set(final))==1 and len(used)>1:
                    ok=True
                    poss+=1
            if x["states"]==1:
                assert not ok
            if 1<x["states"]<=degree:
                assert ok
        for m in range(2,9):
            count=0
            for values in product(range(m),repeat=len(classes)):
                w=dict(zip(classes,values))
                if len({sum(w[z] for z in row)%m for row in words})==1:
                    count+=1
            if proof["status"]=="stationary":
                assert count==1
            if m in PRIMES:
                assert count==m**len(solve(words,classes,(m,))[0][m])
            tested+=1
    # Two noncommuting permutations of three states, deterministic emission pre-transition.
    T={"a":[1,0,2],"b":[0,2,1]}
    A={"a":"x","b":"y"}
    assert T["a"][T["b"][0]]!=T["b"][T["a"][0]]
    # a a, b, a b b a, a b a b a b have only a parity freedom. Use three letters
    # to obtain a noncommutative example with no additive movement at all.
    for c in permutations(range(3)):
        S={**T,"c":list(c)}
        lang=["".join(w) for size in range(1,6) for w in product("abc",repeat=size)
              if follow([w],S)[0]==[0]]
        name=list(range(len(lang)))
        alpha="abc"
        cert=certify(name,counts(lang,alpha),alpha)
        if cert["status"]=="stationary":
            break
    assert cert["status"]=="stationary"
    verify_minors(cert,alpha,dict(zip(name,lang)))
    g=fold(lang)
    assert verify_graph(lang,g)==3
    assert all(independent(lang)[k]==g[k] for k in ("end","states","edges"))
    return dict(small=len(toy),modular= tested,permutation_trials=decisions,
                active_trials=poss,collapsed=closed,
                nonabelian=dict(permutations=S,words=lang,graph=g,proof=cert))


def passages(refs):
    previous=read_csv(STUDY/"etalonnage/materials.csv")
    corpus=control_texts()
    all_refs=[v[0] for a in refs.values() for v in a.values()]
    previous_text=[corpus[r["book"]][int(r["at"]):int(r["at"])+int(r["length"])] for r in previous]
    refs2=all_refs+previous_text
    idx=ref_index(refs2)
    earlier=set()
    for lang,names in AUTHORS.items():
        for name in names:
            at=58000
            t=corpus[name]
            while True:
                first=t[at:at+11000]
                second=t[at+11500:at+15500]
                if len(second)<4000:
                    raise ValueError("No disjoint pair for "+name)
                if find_ref(idx,refs2,first) is None and find_ref(idx,refs2,second) is None:
                    aa={first[i:i+80] for i in range(len(first)-79)}
                    bb={second[i:i+80] for i in range(len(second)-79)}
                    if not (aa&bb or earlier&(aa|bb)):
                        break
                at+=500
            earlier.update(aa|bb)
            yield lang,name,at,(first,second)


def construct(seed,prime):
    rng=Random(seed)
    book=[dict(zip(LETTRES,rng.sample(ALPH,len(ALPH)))) for _ in range(prime)]
    move=dict(zip(ALPH,rng.sample([i%prime for i in range(len(ALPH))],len(ALPH))))
    return book,move


def boundaries(seq,mode):
    """State tags are calculated before movement, without any knowledge of plaintext."""
    return [q[:-1] if mode=="check" else q for q in seq]


def tagged(words,key,mode):
    p,m,end=key
    flags=[]
    rows=[]
    for row in words:
        cur=0
        z=[]
        for x in row:
            z.append(str(cur)+"-"+x)
            cur=(cur+m[x])%p
        flags.append(int(cur==end))
        rows.append(z)
    return boundaries(rows,mode),sum(flags)


def encode(text,layout,book,m,end,mode,rng):
    p=len(book)
    pos=0
    lines=[]
    truth=[]
    while pos<len(text):
        state=0
        coded=[]
        start=pos
        if mode=="check":
            n=layout[len(lines)%len(layout)]-1
            if len(text)-pos-n<6:
                n=len(text)-pos
        while pos<len(text):
            c=book[state][text[pos]]
            state=(state+m[c])%p
            pos+=1
            coded.append(c)
            if mode=="check" and len(coded)==n:
                coded.append(rng.choice([x for x in ALPH if (state+m[x])%p==end]))
                break
            if mode=="stop" and len(coded)>=24 and state==end:
                break
        if mode=="stop" and (len(coded)<24 or state!=end):
            pos=start
            break
        assert sum(m[x] for x in coded)%p==end
        lines.append("".join(coded))
        truth.append(text[start:pos])
    assert "".join(truth)==text[:pos]
    oracle={str(i)+"-"+code:c for i,b in enumerate(book) for c,code in b.items()}
    seq,hits=tagged(lines,(p,m,end),mode)
    assert hits==len(lines) and ["".join(oracle[c] for c in s) for s in seq]==truth
    return lines,truth,len(text)-pos


def convert(words,mode,model,truth=None):
    alphabet=sorted(set("".join(words[0])))
    ranks,rule=solve(words[0],alphabet)
    log=dict(dim=" ".join(f"{k}:{len(v)}" for k,v in ranks.items()),identified=int(rule is not None),
             p="",step="",end="",fails="",unknown="",bits="",gain="",calls=0,
             correct="",total="",whole="",accuracy="",train=mark(words[0]),test=mark(words[1]))
    if not rule:
        return log,{}
    p,m,end=rule
    log.update(p=p,step="".join(str(m[x]) for x in alphabet),end=end)
    unknown=set("".join(words[1]))-set(m)
    if unknown:
        log["unknown"]="".join(sorted(unknown))
        return log,{}
    tr,valid=tagged(words[0],rule,mode)
    assert valid==len(words[0])
    test,hits=tagged(words[1],rule,mode)
    log["fails"]=len(words[1])-hits
    if log["fails"]:
        return log,{}
    s,meta,key=trial((tr,test),model)
    log.update(bits=s["bits"],gain=s["gain"],calls=s["calls"])
    if truth is not None:
        v=compare(test,key,truth)
        log.update(accuracy=v["accuracy"],correct=v["correct"],whole=v["whole"],total=v["at_risk"])
    return log,dict(**meta,stats=s,assignments=key)


def break_one(whole,m,rng):
    first=list(whole)
    i=rng.randrange(len(first))
    j=rng.randrange(len(first[i]))
    c=first[i][j]
    replacement=rng.choice([a for a in m if m[a]!=m[c]])
    first[i]=first[i][:j]+replacement+first[i][j+1:]
    return first


def payload(stream,seed,mode,p,end,model):
    layouts=geometry()
    book,m=construct(seed,p)
    rng=Random(seed+1)
    positive=[encode(s,l,book,m,end,mode,rng) for s,l in zip(stream,layouts,strict=True)]
    clear=[y for x,y,z in positive]
    words=[x for x,y,z in positive]
    normal=normalize([m[x] for x in ALPH],p)
    inverse=pow(next(m[x] for x in ALPH if m[x]),-1,p)
    expected="".join(map(str,normal))
    series={"positive":words}
    series["shuffled"]=[["".join(rng.sample(w[:-1],len(w)-1))+w[-1] if mode=="check"
                            else "".join(rng.sample(w,len(w))) for w in run] for run in words]
    book2,m2=construct(seed+101,p)
    series["scrambled"]=[encode("".join(rng.sample(s,len(s))),l,book2,m2,end,mode,rng)[0]
                         for s,l in zip(stream,layouts,strict=True)]
    series["one-fit"]=[break_one(words[0],m,rng),words[1]]
    series["one-test"]=[words[0],break_one(words[1],m,rng)]
    # No prescribed stop. Use the same clear starts and the same packet sizes as the real message.
    loose=[]
    for part,qs in zip(clear,words,strict=True):
        current=[]
        for s,q in zip(part,qs,strict=True):
            state=0
            # fixed prefix length for the no-stop control, fresh material across repeated boundaries
            text=s
            if mode=="check":
                text+=rng.choice(LETTRES)
            seq=[]
            for v in text:
                val=book2[state][v]
                seq.append(val)
                state=(state+m2[val])%p
            assert len(seq)==len(q)
            current.append("".join(seq))
        loose.append(current)
    series["unconstrained"]=loose
    for label,stream in series.items():
        res,details=convert(stream,mode,model,clear[1] if label=="positive" else None)
        true_step=(res["p"]==p and res["step"]==expected and res["end"]==end*inverse%p)
        if label=="positive":
            details.update(book=mark(book),moves=mark(m),truth=mark(clear),unused=[z for x,y,z in positive])
        if label=="shuffled":
            assert all(Counter(x)==Counter(y) for tx,ty in zip(words,stream) for x,y in zip(tx,ty))
        graph=fold(stream[0])
        verify_graph(stream[0],graph)
        if label=="positive":
            assert graph["states"]>=p
        yield dict(case=label,lines=len(stream[0]),reserved=len(stream[1]),
                   recovered=int(true_step) if label not in ("scrambled","unconstrained") else "",
                   states=graph["states"],unused_fit=positive[0][2] if label=="positive" else "",
                   unused_test=positive[1][2] if label=="positive" else "",**res),details


def run(out):
    if not __debug__:
        raise RuntimeError("Assertions required")
    results(out)
    tests=mechanical()
    save(out/"mechanical.json",tests)
    print("Verification on",tests["small"],"small graphs",flush=True)
    source,stats=trim(reference_texts())
    assert [s["sha256"] for s in stats]==[s["sha256"] for s in read_csv(STUDY/"notices/prefixes.csv")]
    refs=matrix(source)
    with TemporaryDirectory() as tmp:
        model=prepare(tmp,refs)
        record=[]
        details={}
        sources=[]
        i=0
        for lang,book,idx,texts in passages(refs):
            sources.append(dict(lang=lang,book=book,fit=idx,test=idx+11500,digest=mark(texts)))
            for mode,p in product(MODES,PRIMES):
                seed=SEED+200*i
                end=(i//6+i%3)%p
                i+=1
                for item,log in payload(texts,seed,mode,p,end,model[lang]):
                    label=f"{book}-{mode}-{p}-{item['case']}"
                    record.append(dict(id=label,lang=lang,source=book,mode=mode,prime=p,
                                       intended_end=end,seed=seed,**item))
                    details[label]=log
                    print(label,item["recovered"],item["accuracy"],item["calls"],flush=True)
    rows(out/"texts.csv",sources)
    rows(out/"calibration.csv",record)
    save(out/"readout.json",details)
    gates=[]
    for m,p in product(MODES,PRIMES):
        data=[r for r in record if (r["mode"],r["prime"])==(m,p)]
        pos=[r for r in data if r["case"]=="positive"]
        decoys=[r for r in data if r["case"] in ("shuffled","scrambled","unconstrained")]
        assert len(pos)==4 and len(decoys)==12
        hits=sum(r["recovered"]==1 and r["fails"]==0 and r["calls"]==1
                 and r["accuracy"]!="" and r["accuracy"]>=.95 for r in pos)
        alarms=sum(r["calls"] for r in decoys)
        gates.append(dict(mode=m,prime=p,passed=hits,decoys=alarms,accepted=int(hits==4 and not alarms)))
    rows(out/"decisions.csv",gates)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    run(**vars(p.parse_args()))
