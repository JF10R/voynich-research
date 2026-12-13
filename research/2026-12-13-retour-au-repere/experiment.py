"""Exact necessary conditions on manuscript lines and words. Do not infer lexical values here."""
from __future__ import annotations

from collections import Counter,defaultdict
from itertools import product
from pathlib import Path
from random import Random
import argparse
import json
import tempfile

from common import AREA,STUDY,generate,filtered,mark,results,rows,save,read_csv
from arithmetic import counts,certify,solve
from check import verify_minors,verify_graph
from fold import fold, independent
from control import convert,PRIMES


def inspect(group,part,key,special=False):
    alphabet="".join(sorted({a for q in part for a in q.code}))
    ids=[v.id for v in part]
    words=[v.code for v in part]
    fre=Counter(c for w in words for c in set(w))
    num=min(fre.values())
    a=counts(words,alphabet)
    proof=certify(ids,a,alphabet)
    code={v.id:v.code for v in part}
    h=verify_minors(proof,alphabet,code)
    cols=Counter(ch for row in words for ch in row)
    effect=""
    if proof["status"]=="movement":
        effect=sum(cols[ch] for ch,step in zip(alphabet,proof["step"]) if step)
    elif proof["status"]=="stationary":
        effect=0
    major=dict(plan=key,kind=group,units=alphabet,letters=len(alphabet),paths=len(ids),n=sum(map(len,words)),
               sheets=len({v.sheet for v in part}),smallest=num,status=proof["status"],
               gcd=h,example_steps=effect,hash=mark(list(zip(ids,words))))
    if special:
        return major,proof
    g=fold(words)
    verify_graph(words,g)
    second=independent(words)
    assert all(second[k]==g[k] for k in ("end","states","edges"))
    assert g["states"]!=1 or proof["status"]!="movement"
    assert len(ids)==len(set(ids))
    major.update(vertices=g["states"],start=g["start"],end=g["end"],arcs=len(g["edges"]),
                 before=g["initial_vertices"],rounds=second["rounds"],graph_hash=mark(g))
    return major,proof


def disjoint(part,alphabet,key,folder):
    ids=[v.id for v in part]
    # Fixed order first. Subsequent proofs do not share any source row with earlier proofs.
    data={v.id:v.code for v in part}
    used=set()
    proofs=[]
    while ids and set("".join(data[k] for k in ids))==set(alphabet):
        if proofs:
            Random(7700+len(proofs)).shuffle(ids)
        a=counts([data[k] for k in ids],alphabet)
        proof=certify(ids,a,alphabet)
        if proof["status"]!="stationary":
            break
        chosen=set(i for m in proof["minors"] for i in m["ids"])
        assert chosen and not chosen&used
        subset={k:data[k] for k in sorted(chosen)}
        verify_minors(proof,alphabet,subset)
        used.update(chosen)
        proofs.append(dict(selected=subset,proof=proof))
        ids=[i for i in ids if i not in used]
    save(folder/(key+".json"),dict(alphabet=alphabet,cover=proofs,used=len(used)))
    return len(proofs),len(used)


def inventory(out):
    index=[]
    master=[]
    deletes=[]
    archive={}
    witnesses=results(out/"proofs")
    for tr,g in product(("ZL","IT","both"),"AB"):
        stem=tr+"-"+g
        for kind in ("line","spaces","literal","word"):
            original=generate(tr,g,kind)
            for phase in ("fit","test","all"):
                v=[q for q in original if phase in ("all",q.phase)]
                if not v:
                    raise ValueError("Empty path set")
                key="-".join([stem,kind,phase])
                info,proof=inspect(kind,v,key)
                index.append(info)
                archive[key]=proof
                print(key,info["paths"],info["status"],info["vertices"],flush=True)
            if kind!="line":
                continue
            for level in ("full","three"):
                a=original if level=="full" else filtered(original)
                code=stem+"-"+level
                entry,proof=inspect("line",a,code)
                d,n=disjoint(a,entry["units"],code,witnesses)
                if level=="three":
                    index.append(entry)
                    archive[code]=proof
                else:
                    assert archive[stem+"-line-all"]==proof
                meta=dict(**entry,excluded=len(original)-len(a),disjoint=d,used=n)
                master.append(meta)
                for sheet in sorted({r.sheet for r in a}):
                    x=[q for q in a if q.sheet!=sheet]
                    k=code+"-without-"+sheet
                    info,pr=inspect("line",x,k,special=True)
                    deletes.append(dict(preset=code,removed=sheet,
                                         lost="".join(sorted(set(entry["units"])-set(info["units"]))),**info))
                    archive[k]=pr
    rows(out/"systems.csv",index)
    rows(out/"main.csv",master)
    rows(out/"leave_one_out.csv",deletes)
    save(out/"minors.json",archive)


def probe(out,accepted):
    log=[]
    transfer={}
    for tr,g in product(("ZL","IT","both"),"AB"):
        whole=generate(tr,g,"line")
        data=[[q.code for q in whole if q.phase==phase] for phase in ("fit","test")]
        glyphs=sorted(set("".join(data[0])))
        kernels,k=solve(data[0],glyphs)
        options=[r["mode"] for r in accepted if k and int(r["prime"])==k[0]]
        unseen="".join(sorted(set("".join(data[1]))-set(glyphs)))
        decision=dict(plan=tr+"-"+g,training=len(data[0]),test=len(data[1]),units="".join(glyphs),
                      absent=unseen,dimensions=" ".join(f"{p}:{len(kernel)}" for p,kernel in kernels.items()),
                      p=k[0] if k else "",compatible=" ".join(options),read_attempted=0)
        if options and not unseen:
            from notices import trim
            from channels import reference_texts
            from reader import prepare,matrix
            with tempfile.TemporaryDirectory() as wd:
                models=prepare(wd,matrix(trim(reference_texts())[0]))
                for m,l in product(options,models):
                    r,extra=convert(data,m,models[l])
                    transfer[(tr+"-"+g+"-"+m+"-"+l)]=dict(stats=r,extra=extra)
                    decision["read_attempted"]+=int(r["fails"]==0)
        log.append(decision)
    rows(out/"reader.csv",log)
    save(out/"attempts.json",transfer)


def run(out,baseline,fixtures):
    if not __debug__:
        raise RuntimeError("Assertions required")
    assert len(read_csv(baseline/"calibration.csv"))==144
    assert len(json.loads((fixtures/"composite.json").read_text()))==6
    assert len(json.loads((fixtures/"noncommuting.json").read_text())["cases"])==4
    decisions=read_csv(baseline/"decisions.csv")
    assert len(decisions)==6
    results(out)
    probe(out,[r for r in decisions if r["accepted"]=="1"])
    inventory(out)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    p.add_argument("--baseline",type=Path,default=AREA/"controles")
    p.add_argument("--fixtures",type=Path,default=AREA/"mecanismes")
    run(**vars(p.parse_args()))
