"""Unsupervised order task on PEN Latin. Record decisions before aligning targets."""
from collections import Counter
from difflib import SequenceMatcher
from io import BytesIO
from pathlib import Path
import json
import re
import sys

import polars as pl
from data89 import create, table, digest, dump, read
from contexts import resource
from develop import types

PROBES=(("&","et"),("ꝰ","us"),("ꝓ","pro"),("ꝯ","con"))


def data(answers):
    fields=["source","lang","manuscript"]+(["target"]if answers else [])
    rows=pl.read_parquet(BytesIO(resource("pen-test.parquet")),columns=fields)
    assert rows.height==1879
    records=rows.filter(pl.col("lang")=="Latin").to_dicts()
    assert len(records)==1379
    return records


def group(a):
    if a.startswith("paramhtrs"):
        return a.split("/abbr/")[0]
    if a.startswith("alto"):
        return "alto"
    return re.sub("-[0-9a-f]{8}$","",a)


def split(record):
    g=group(record["manuscript"])
    return int(digest(("89:"+g).encode())[:8],16)%2


def words(x):
    return re.findall(r"[^\s,.;:!?(){}<>]+",x.lower().replace("v","u").replace("j","i"))


def eligible(w,t):
    if len(w)<=len(t) or w.count(t)!=1:
        return False
    return bool(re.fullmatch("[a-z]+","".join(w.split(t))))


def probes(records):
    pools=[[],[]]
    lines=[set(),set()]
    groups=[set(),set()]
    for i,r in enumerate(records):
        h=split(r)
        groups[h].add(group(r["manuscript"]))
        lines[h].add(" ".join(r["source"].lower().split()))
        pools[h].extend((i,j,w)for j,w in enumerate(words(r["source"])))
    assert not lines[0]&lines[1] and not groups[0]&groups[1]
    return pools,dict(groups=[len(g)for g in groups],excerpts=[len(g)for g in lines],
                      tokens=[len(g)for g in pools])


def masked(records):
    (ref,hidden),meta=probes(records)
    rows=[]
    for mark,a in PROBES:
        b=a[::-1]
        query=[tuple(w.split(mark))for i,j,w in hidden if eligible(w,mark)]
        x=[tuple(w.split(a))for i,j,w in ref if eligible(w,a) and b not in w]
        y=[tuple(w.split(b))for i,j,w in ref if eligible(w,b) and a not in w]
        # Randomize order independently of frequencies. check swap in assay.
        swap=int(digest(("pen89 "+mark).encode())[:8],16)%2
        first,second,r,s=(b,a,y,x)if swap else (a,b,x,y)
        record=types(query,r,s,"PEN "+mark)
        guess=["?",first,second][record["choice"]]
        rows.append(dict(mark=mark,left=first,right=second,decision=guess,**record))
    return rows,meta


def align(x,y):
    out={}
    for tag,i,j,k,l in SequenceMatcher(a=x,b=y,autojunk=False).get_opcodes():
        if tag not in ("equal","replace") or j-i!=l-k:
            continue
        if tag=="replace":
            if j-i>3:
                continue
            left=(not i and not k) or (i and k and x[i-1]==y[k-1])
            right=(j==len(x) and l==len(y)) or (j<len(x) and l<len(y) and x[j]==y[l])
            if not left or not right:
                continue
        for u in range(i,j):
            out[u]=(k+u-i,tag)
    return out


def grade(predictions,out):
    f=Path(predictions)/"decisions.csv"
    r=read(f)
    records=data(True)
    evidence=[]
    for i,record in enumerate(records):
        if split(record)!=1:
            continue
        source,target=map(words,(record["source"],record["target"]))
        matching=align(source,target)
        for j,w in enumerate(source):
            for mark,a in PROBES:
                if not eligible(w,mark):
                    continue
                k,method=matching.get(j,(None,"unaligned"))
                gold=target[k]if k is not None else None
                status=("unaligned" if not gold else "unchanged" if w==gold else
                        "direct" if w.replace(mark,a)==gold else "reverse"
                        if w.replace(mark,a[::-1])==gold else "other")
                evidence.append(dict(mark=mark,latin_index=i,source_offset=j,
                                    target_offset=k,alignment=method,status=status))
    scores=[]
    for mark,a in PROBES:
        c=Counter(e["status"]for e in evidence if e["mark"]==mark)
        row=next(e for e in r if e["mark"]==mark)
        assert sum(c.values())==int(row["tokens_query"])
        n=sum(c.values())-c["unaligned"]
        ref=a if 4*c["direct"]>=3*n else a[::-1] if 4*c["reverse"]>=3*n else "?"
        sufficient=n>=12 and 2*n>=sum(c.values()) and ref!="?"
        scores.append(dict(mark=mark,n=sum(c.values()),scored=n,unaligned=c["unaligned"],
                       direct=c["direct"],reverse=c["reverse"],unchanged=c["unchanged"],other=c["other"],
                       reading=ref if sufficient else "?",proposal=row["decision"],
                       success=int(sufficient and ref==row["decision"])))
    ok=sum(s["success"]for s in scores)
    dump(out/"decision.json",dict(successes=ok,requires_ampersand=True,
          decision_file_sha256=digest(f.read_bytes()),pass_history=bool(ok>=3 and scores[0]["success"])))
    table(out/"alignment.csv",evidence)
    table(out/"scores.csv",scores)


if __name__=="__main__":
    folder=create(sys.argv[2])
    if sys.argv[1]=="mask":
        predictions,meta=masked(data(False))
        table(folder/"decisions.csv",predictions)
        dump(folder/"split.json",meta)
    elif sys.argv[1]=="verify":
        assert align(["a","ꝯdo","b"],["a","condo","b"])[1]==(1,"replace")
        assert 1 not in align(["a","a&b","c"],["a","a","et","b","c"])
        grade(sys.argv[3],folder)
    else:
        raise ValueError(sys.argv[1])
