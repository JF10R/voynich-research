"""Archive post-hoc checks on equal code positions, contiguous rows and repeat counts."""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
from itertools import chain, groupby
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from channels import (BASE, PLANS, mark, read_csv, reference_texts, results, rows, save, symbols)
from locate import binary, maxima, scan, summary, witness
from segments import segments
from calibrate_lookup import STYLES
from test_target import proof
from verify import verify
import library


def inputs(target):
    seqs={}
    metas={}
    locs={}
    for r in read_csv(target/"graphs.csv"):
        if r["phase"]!="all" or r["plan"] not in PLANS:
            continue
        label=r["proof"]
        data=json.loads((target/"proofs"/(label+".json")).read_text())
        q=data["sequences"]
        assert mark(q)==r["stream_sha256"]
        assert data["scope"]==label and len(q)==len(data["locus"])
        seqs[label]=q
        locs[label]=data["locus"]
        metas[label]=dict(label=label,plan=r["plan"],mode=r["mode"],rule=r["rule"],scope="aggregate",
                          first="",last="")
    assert len(seqs)==324
    return seqs,metas,locs


def add_local(dst,seqs,metas,locs):
    long,stats=segments()
    rows(dst/"runs.csv",stats)
    proofs=results(dst/"proofs")
    line=[("f75r.38","2",("qokEdy","qokEdy","qokedy","qokedy","qokEdy","ldy"))]
    for n in ("IT-B","ZL-B"):
        a="J-"+n+"-all-J"
        i=locs[a].index("f75r.38")
        assert list(symbols(line)[0])==seqs[a][i]
    long["joint-B_f75r.38"]=line
    groups={}
    records=[]
    for name,src in long.items():
        plan=name.split("_")[0]
        label="J-"+name
        data=symbols(src)
        for ref in (("ZL-"+plan[-1],"IT-"+plan[-1]) if plan.startswith("joint") else [plan]):
            z="J-"+ref+"-all-J"
            for (loc,h,ws),q in zip(src,data,strict=True):
                assert tuple(seqs[z][locs[z].index(loc)])==q
        cap=proof(proofs,data,src,label)
        seqs[label]=data
        locs[label]=[x[0] for x in src]
        metas[label]=dict(label=label,plan=plan,mode="J",rule="J",
            scope="example" if len(src)==1 else "longest",first=src[0][0],last=src[-1][0])
        layout=list(map(len,data))
        groups[label]=(mark(layout),layout,[cap["upper"]])
        records.append(dict(**metas[label],n=sum(layout),lines=len(layout),transitions=cap["edges"],
                            lower=cap["changes"],upper=cap["upper"],mask=mark(layout)))
    return groups,records


def local_cuts(dst,tmp,books,groups,records):
    keys=sorted(books)
    docs=[books[k] for k in keys]
    a=library.scan(tmp,library.binary(tmp),list(groups.values()),docs,"runs")
    table=[]
    for i,r in enumerate(records):
        pattern=groups[r["label"]][1]
        limit=r["upper"]
        positions=[j for j in range(len(keys)) if (i,j) in a]
        for j in positions:
            u=a[i,j]
            assert library.direct(docs[j],r["n"],pattern,u[2])==u[1]
        best=min(positions,key=lambda j:a[i,j][1])
        table.append(dict(**r,windows=sum(a[i,j][0] for j in positions),
                          survive=sum(a[i,j][8][limit][0] for j in positions),
                          minimum=a[i,best][1],first_book="/".join(keys[best]),at=a[i,best][2]))
    rows(dst/"local_cuts.csv",table)


def exact(tmp,exe,out,seqs,metas,books):
    questions={(label,style):(data,style) for label,data in seqs.items() for style in STYLES}
    print("Reading",len(questions),"exact equality patterns",flush=True)
    hits=scan(tmp,exe,questions,books)
    summaries=[]
    details=[]
    for (label,style),match in hits.items():
        res=summary(match)
        res["first_book"]=res.pop("first")
        seq=seqs[label]
        n=sum(map(len,seq))
        assert res["windows"]==sum(max(0,len(s)-n+1) for s in books.values())
        if style!="free":
            assert all(v[1]<=hits[label,"free"][b][1] for b,v in match.items())
        constraints=(sum(len(s)-len(set(s)) for s in seq) if style=="free"
                     else n-len(set(chain.from_iterable(seq))))
        if not constraints:
            assert res["survive"]==res["windows"]
        summaries.append(dict(**metas[label],style=style,n=n,repeats=constraints,**res))
        for book,(sz,hits_,first,last) in match.items():
            if hits_:
                details.append(dict(label=label,style=style,src=book[0],book=book[1],
                                    windows=sz,survive=hits_,first=first,last=last))
    rows(out/"matches.csv",summaries)
    rows(out/"nonempty.csv",details)


def repeats(out,seqs,metas,locs,books):
    all_sizes={sum(map(len,seq)) for seq in seqs.values()}
    print("Reading repetitions",len(all_sizes),"different widths",flush=True)
    data=maxima(books,all_sizes)
    table=[]
    for label,q in seqs.items():
        n=sum(map(len,q))
        for k in (2,3,4):
            count=witness(q,k)
            v,key,i=data[n,k]
            table.append(dict(**metas[label],n=n,k=k,must=count,highest=v,source="/".join(key),
                              at=i,substitutions=max(0,(count-v+k-1)//k)))
    rows(out/"repeats.csv",table)
    examples=[]
    for label,q in seqs.items():
        if metas[label]["scope"]!="aggregate":
            continue
        for loc,s in zip(locs[label],q,strict=True):
            at=0
            for value,run in groupby(s):
                num=sum(1 for _ in run)
                if num>=3:
                    examples.append(dict(label=label,packet=loc,at=at,symbol=value,length=num))
                at+=num
            assert at==len(s)
    rows(out/"runs3.csv",examples)


def run(out,target,checks):
    if not __debug__:
        raise RuntimeError("Assertions required")
    planted=read_csv(checks/"plants.csv")
    assert len(planted)==84 and all(int(v["included"])==1 for v in planted)
    results(out)
    seqs,metas,locs=inputs(target)
    groups,records=add_local(out,seqs,metas,locs)
    books=reference_texts()
    with TemporaryDirectory() as work:
        tmp=Path(work)
        local_cuts(out,tmp,books,groups,records)
        exact(tmp,binary(tmp),out,seqs,metas,books)
    repeats(out,seqs,metas,locs,books)
    print("Finished",len(seqs),"masks",flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    p.add_argument("--target",type=Path,default=BASE/"manuscrit")
    p.add_argument("--checks",type=Path,default=BASE/"localisation")
    run(**vars(p.parse_args()))
