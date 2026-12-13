"""Apply certified upper bounds to fixed and sliding reference blocks with identical line lengths."""
from __future__ import annotations

import argparse
from collections import defaultdict, Counter
from itertools import pairwise
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile

from channels import (
    BASE, MANIFEST, VOWELS, check_pin, mark, read_csv, reference_texts, results, rows, save, take
)
from cuts import cut_count


def groups(target):
    layouts = json.loads((target/"layouts.json").read_text())
    graph = read_csv(target/"graphs.csv")
    masks = defaultdict(set)
    for record in graph:
        masks[record["mask"]].add(int(record["upper"]))
    # Extra bound when the table is free to change with the scribe.
    by_plan = defaultdict(list)
    for row in graph:
        if row["mode"]=="J":
            by_plan[row["plan"]].append(row)
    expanded = []
    for plan, part in by_plan.items():
        x = next(r for r in part if r["phase"]=="all")
        separate = [r for r in part if r["phase"].startswith("hand")]
        for key in ("n","transitions","packets"):
            assert sum(int(z[key]) for z in separate)==int(x[key])
        u = sum(int(z["upper"]) for z in separate)
        v = sum(int(z["lower"]) for z in separate)
        masks[x["mask"]].add(u)
        expanded.append(dict(x, phase="separate", upper=u, lower=v, gap=u-v,
                             upper_rate=u/int(x["transitions"]), proof=""))
    assert set(layouts)==set(masks)
    return [(k, layouts[k], sorted(masks[k])) for k in sorted(layouts)], graph + expanded


def binary(tmp):
    exe = tmp/"placements"
    subprocess.run([os.environ.get("CXX","c++"),"-std=c++17","-O3","-Wall","-Wextra",
                    "-Wpedantic",str(BASE/"compare.cpp"),"-o",str(exe)],check=True)
    return exe


def direct(text, width, pattern, at):
    piece = text[at:at+width]
    assert len(piece)==width
    return cut_count(take(piece,pattern),VOWELS)


def scan(tmp, exe, forms, library, label):
    src = tmp/(label+".in")
    log = tmp/(label+".txt")
    with src.open("x") as f:
        print(len(forms),file=f)
        for idx, (key, pattern, bounds) in enumerate(forms):
            assert mark(pattern)==key
            print(idx,len(pattern),len(bounds),*pattern,*bounds,file=f)
        for j,text in enumerate(library):
            print(j,text,file=f)
    with src.open() as f, log.open("x") as dest:
        subprocess.run([str(exe)],stdin=f,stdout=dest,check=True)
    items = {}
    with log.open() as stream:
        for line in stream:
            i,j,n,a,b,c,d,e,f,cont,*rest = map(int,line.split())
            _, pattern, bounds = forms[i]
            width=sum(pattern)
            assert (i,j) not in items
            assert (n,d)==(len(library[j])-width+1,len(library[j])//width)
            assert len(rest)==2*len(bounds) and b<n and f<n and f%width==0
            assert 0<=a<=e<=c<=width-len(pattern)
            assert a<=cont<=a+len(pattern)-1
            split = dict(zip(bounds,zip(rest[::2],rest[1::2]),strict=True))
            for u,(ns,ds) in split.items():
                assert 0<=ds<=ns<=n and ds<=d and ns-ds<=n-d
                assert (ns==0)==(a>u) and (ds==0)==(e>u) and (ns==n)==(c<=u)
            items[i,j] = (n,a,b,c,d,e,f,cont,split)
    expected = {(i,j) for i,(_,lens,_) in enumerate(forms) for j,t in enumerate(library) if len(t)>=sum(lens)}
    assert expected==set(items)
    return items


def test(tmp, exe):
    rng = random.Random(44131)
    small = [[1], [1,1,1], [4], [1,2,2,5], [5,6,1], [1,1,19,2]]
    for _ in range(20):
        small.append([rng.randrange(1,9) for _ in range(rng.randrange(1,8))])
    forms = [(mark(a),a,list(range(sum(a)-len(a)+1))) for a in small]
    docs = ["a","ba","x"*50,"ab"*51,"bacd"*13]
    docs += ["".join(rng.choices("aetbn",k=60)) for i in range(6)]
    items = scan(tmp,exe,forms,docs,"small")
    for (i,j),q in items.items():
        a=small[i]
        n=sum(a)
        positions=[direct(docs[j],n,a,p) for p in range(len(docs[j])-n+1)]
        bare=[direct(docs[j],n,[n],p) for p in range(len(positions))]
        fixed=positions[::n]
        assert q[:8]==(len(positions),min(positions),positions.index(min(positions)),max(positions),
                       len(fixed),min(fixed),n*fixed.index(min(fixed)),min(bare))
        for u,(x,y) in q[8].items():
            assert x==sum(v<=u for v in positions)
            assert y==sum(v<=u for v in fixed)
    return dict(cases=len(items),starts=sum(q[0] for q in items.values()))


def run(out, target, source=reference_texts):
    if not __debug__:
        raise RuntimeError("Assertions required")
    results(out)
    check_pin(MANIFEST)
    forms, graph = groups(target)
    with tempfile.TemporaryDirectory() as work:
        tmp=Path(work)
        exe=binary(tmp)
        save(out/"self_test.json",test(tmp,exe))
        library=source()
        ids=sorted(library)
        docs=[library[i] for i in ids]
        print("Scanning",len(forms),"layouts and",len(ids),"documents",flush=True)
        all_data=scan(tmp,exe,forms,docs,"panel")
    print("Checking witnesses",len(all_data),flush=True)
    by_mask={k:i for i,(k,_,_) in enumerate(forms)}
    buckets={i: [j for j in range(len(ids)) if (i,j) in all_data] for i in range(len(forms))}
    raw=[]
    for (i,j), (a,b,c,d,e,f,g,h,split) in sorted(all_data.items()):
        k, pattern, gates = forms[i]
        # Every minimizer is independently counted in Python for both samplings.
        assert direct(docs[j],sum(pattern),pattern,c)==b
        assert direct(docs[j],sum(pattern),pattern,g)==f
        raw.append(dict(mask=k,src=ids[j][0],book=ids[j][1],windows=a,
                        min_changes=b,at=c,max_changes=d,blocks=e,min_fixed=f,at_fixed=g,
                        min_unbroken=h,
                        survivors=" ".join(f"{u}:{s}:{t}" for u,(s,t) in split.items())))
    rows(out/"minima.csv",raw)
    records=[]
    for r in graph:
        i=by_mask[r["mask"]]
        limit=int(r["upper"])
        for domain in ("all","panel","scripture","latin","italien"):
            def include(x):
                tag,book=ids[x]
                if domain=="all": return True
                if domain=="panel":return tag=="original"
                if domain=="scripture":return tag!="original"
                return (tag=="original" and book.startswith(domain+":")) or tag==(
                    "latVUC" if domain=="latin" else "ita1885")
            chosen=[j for j in buckets[i] if include(j)]
            a=[all_data[i,j] for j in chosen]
            min_i=min(chosen,key=lambda v:all_data[i,v][1])
            min_j=min(chosen,key=lambda v:all_data[i,v][5])
            wbest=all_data[i,min_i]; bb=all_data[i,min_j]
            wn=sum(x[0] for x in a); bn=sum(x[4] for x in a)
            ws=sum(x[8][limit][0] for x in a); bs=sum(x[8][limit][1] for x in a)
            records.append(dict(mode=r["mode"], plan=r["plan"], phase=r["phase"],
                                rule=r["rule"], scope=domain, n=r["n"], steps=r["transitions"],
                                lower=r["lower"], upper=limit, books=len(chosen),
                                too_short=sum(include(j) for j in range(len(ids)))-len(chosen),
                                fixed=bn, fixed_pass=bs, min_fixed=bb[5], fixed_book="/".join(ids[min_j]),
                                fixed_at=bb[6],windows=wn, window_pass=ws,
                                min_window=wbest[1], window_book="/".join(ids[min_i]),
                                window_at=wbest[2], min_unbroken=min(x[7] for x in a),
                                edits_window=max(0,(wbest[1]-limit+1)//2),
                                edits_fixed=max(0,(bb[5]-limit+1)//2)))
    rows(out/"bounds.csv",records)
    print("Finished",len(records),flush=True)


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    p.add_argument("--target",type=Path,default=BASE/"manuscrit")
    run(**vars(p.parse_args()))
