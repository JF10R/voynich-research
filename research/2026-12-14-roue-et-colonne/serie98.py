"""Exhaustive integer test. Fixed value for a shape, different shapes may share a digit."""
from anneau98 import book, column, write, table, layout, HERE
from itertools import combinations,product
from pathlib import Path
from math import gcd,lcm
from hashlib import sha256
import random
import sys
import os
import re
import csv

DIGESTS={"GC":"b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f",
         "FG":"a1460a05ff610a406e62b4095a8f8e88c04653c1ef4aa5ad6428ddb1ac01fe06"}

def extra(ed):
    p=Path(os.environ["PLACE_91"])/(ed+"2a-n.txt")
    assert sha256(p.read_bytes()).hexdigest()==DIGESTS[ed]
    return {int(i):v for i,v in re.findall(r"^<f66r\.(\d+),\S+>\s+(\S+)",p.read_text(),flags=re.M)}

def cases():
    for ed in ("ZL","IT"):
        d=book(ed)
        words=[d["f66r."+str(i)] for i in range(1,16)]
        if ed=="IT":
            yield ed,words
        else:
            for a,b in product("rs","rn"):
                z=words[:]
                z[1]=z[1].replace("[r:s]",a)
                z[2]=z[2].replace("[r:n]",b)
                assert not any("[" in x for x in z)
                yield ed+"_"+a+b,z
    for ed in DIGESTS:
        d=extra(ed)
        yield ed,[d[i] for i in range(1,16)]

def bounds(forms,pos):
    # Normalize to the first observed position. No assumption on missing endpoints.
    assert len(forms)==len(pos)>=2 and all(pos[i]<pos[i+1] for i in range(len(pos)-1))
    x=[i-pos[0] for i in pos]
    cap=[10**len(s)-1 for s in forms]
    # Both slopes, from the two extreme observed positions.
    lo=-min(m//(x[-1]-i) for i,m in zip(x,cap) if i<x[-1])
    hi=min(m//i for i,m in zip(x,cap) if i)
    by=1
    for i,j in combinations(range(len(forms)),2):
        n=1
        for a,b in zip(forms[i][::-1],forms[j][::-1]):
            if a!=b:
                break
            n*=10
        by=lcm(by,n//gcd(n,x[j]-x[i]))
    return x,cap,lo,hi,by

def decode(forms,pos):
    x,cap,lo,hi,by=bounds(forms,pos)
    order=sorted(range(len(x)),key=lambda i:cap[i])
    for d in range((lo//by)*by,hi+1,by):
        if d==0 or d<lo:
            continue
        start_low=max(0,-x[-1]*d)
        start_hi=min(m-i*d for i,m in zip(x,cap))
        # Propagate base-ten residues of the first value. At each level all
        # observed digits so far must agree with a single substitution.
        residues=[(0,{})]
        mod=1
        for level in range(1,max(map(len,forms))+1):
            nxt=[]
            for prev,key in residues:
                for r in range(prev,min(prev+mod*10,start_hi+1),mod):
                    if start_low+(r-start_low)%(10*mod)>start_hi:
                        continue
                    k=key.copy()
                    for i in order:
                        if len(forms[i])<level:
                            continue
                        v=((r+d*x[i])//mod)%10
                        if k.setdefault(forms[i][-level],v)!=v:
                            break
                    else:
                        nxt.append((r,k))
            residues=nxt
            if not residues:
                break
            mod*=10
        for start,key in residues:
            assert all(int("".join(str(key[t]) for t in u))==start+d*i for u,i in zip(forms,x))
            yield start,d

def brute(a,pos):
    x=[i-pos[0] for i in pos]
    seen=set()
    for start in range(10**len(a[0])):
        for end in range(10**len(a[-1])):
            if end==start or (end-start)%x[-1]:
                continue
            d=(end-start)//x[-1]
            k={}
            for w,i in zip(a,x):
                z=str(start+d*i).zfill(len(w))
                if len(z)!=len(w) or not all(k.setdefault(t,v)==v for t,v in zip(w,z)):
                    break
            else:
                seen.add((start,d))
    return seen

def known():
    rng=random.Random(984536)
    checks={}
    red={"Plimpton_254_f2r":"19 18 17 16 15 14 13 12 11 10 9 8 7 6 5 4 3 2",
         "Plimpton_254_f2v":"16 15 14 13 12 11 10 9 8 7 6 5 4 3 2"}
    prev=HERE.parent/"2026-11-18-nombres-et-reperes"/"marge"/"positions-f49v.tsv"
    c=[r["chiffre_arabe_visible"] for r in csv.DictReader(prev.read_text().splitlines(),delimiter="\t")]
    red["f49v_marginal_digits"]=" ".join(filter(bool,c))
    for name,nums in red.items():
        vals=list(map(int,nums.split()))
        code=rng.sample(list("abcdefghij"),10)
        forms=["".join(code[int(z)] for z in str(v)) for v in vals]
        observed=list(decode(forms,range(len(vals))))
        assert (vals[0],vals[1]-vals[0]) in observed
        check=dict(labels=forms,actual=vals,solutions=observed)
        if len(vals)>6:
            n=len(vals)-3
            pre=list(decode(forms[:n],range(n)))
            check["n_prefix"]=len(pre)
            check["next_three"]=[[a+b*i for i in range(n,n+3)] for a,b in pre]
            pred=check["next_three"]
            assert vals[-3:] in pred
            # Negative with a local transcription change and known impossibility.
            wrong=forms.copy()
            wrong[-1]=wrong[-2]
            assert not list(decode(wrong,range(len(wrong))))
            check["duplicate_last_two_rejected"]=True
            assert set(observed)==brute(forms,range(len(vals)))
        checks[name]=check
    # Synthetic independent of actual column, including gaps, leading zeroes,
    # nonunit steps and multiple possible shapes per digit.
    unique=0
    for n in range(200):
        start=rng.randint(0,730)
        step=rng.choice([1,2,3,4,5,7,9,11,13,15])
        pos=sorted(rng.sample(range(17),15))
        k=rng.sample(list("abcdefghijklmnopqrst"),20)
        vals=[start+i*step for i in pos]
        a=["".join(k[int(z)+(10*rng.randrange(2) if n%3==0 else 0)]
                   for z in str(v).zfill(3 if n%2==0 else 1)) for v in vals]
        if n%4<2:
            pos=[16-j for j in pos[::-1]]
            a=a[::-1]
            vals=vals[::-1]
            step=-step
        got=list(decode(a,pos))
        assert (vals[0],step) in got
        unique+=len(got)==1
    for n in range(80):
        a=["".join(rng.choices("abcdef",k=rng.randint(1,2))) for i in range(rng.randint(3,11))]
        pos=sorted(rng.sample(range(17),len(a)))
        assert set(decode(a,pos))==brute(a,pos)
    checks["synthetic"]=dict(containing_truth=200,unique=unique,brute_comparisons=80)
    return checks

def summary(name,words,expand):
    for turned in (0,1):
        a=[u[::-1] if turned else u for u in words]
        n=len(a)
        pos=list(range(n))
        x,cap,lo,hi,by=bounds(a,pos)
        results=list(decode(a,pos))
        assert sorted(results)==sorted((b+(n-1)*d,-d) for b,d in decode(a[::-1],pos))
        row=dict(input=name,reversed_digits=turned,entries=n,min_step=lo,max_step=hi,
                 necessary_multiple=by,n_solutions=len(results),first_solutions=str(results[:3]))
        if expand:
            successes=[]
            nontrivial=0
            for omit in combinations(range(n+2),2):
                q=[j for j in range(n+2) if j not in omit]
                x,cap,lo,hi,by=bounds(a,q)
                nontrivial+=max(-lo,hi)>=by
                matches=list(decode(a,q))
                if matches:
                    successes.append(([j+1 for j in omit],len(matches)))
            drop=[]
            for i in pos:
                b=a[:i]+a[i+1:]
                q=pos[:i]+pos[i+1:]
                matches=list(decode(b,q))
                if matches:
                    drop.append((i+1,len(matches)))
            row.update(plans=136,pass_bounds=nontrivial,gaps_yielding_solutions=str(successes),drop_yielding_solutions=str(drop))
        yield row

def run(dest):
    dest.mkdir()
    ctrl=known()
    write(dest/"controls.json",ctrl)
    print({k:(len(c.get("solutions",[])),c.get("n_prefix",0)) for k,c in ctrl.items()},ctrl["synthetic"])
    rows=[]
    for name,words in cases():
        rows.extend(summary(name,words,True))
    table(dest/"words.csv",rows)
    pairs=[]
    for ed in ["ZL","IT","GC"]:
        if ed=="GC":
            data=extra(ed)
            col=[data[i] for i in range(16,50)]
        else:
            col=column(ed)
        col=[f"unknown_{i}" if t=="?" else t for i,t in enumerate(col)]
        for k in range(3):
            pairs.extend(summary(f"{ed}_{k}",[(col[i],col[j]) for i,j in layout(col,k)],False))
    table(dest/"pairs.csv",pairs)
    print("words, pairs",sum(r["n_solutions"] for r in rows),sum(r["n_solutions"] for r in pairs))

if __name__=="__main__":
    run(Path(sys.argv[1]))
