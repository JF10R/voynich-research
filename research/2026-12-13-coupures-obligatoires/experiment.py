"""Compute forced boundary certificates and test extension of the fixed phase-40 code."""
from pathlib import Path
from itertools import product
from collections import Counter
import argparse
import json
import string

from resources import HERE,MODES,ATOMS,FIXED,mark,rows,results,read_csv,save
from samples import corpora,sky,extensions
from hull import hull,solution,parse,cutset,candidate_unit,at_offset
from inspect_code import check,instant
from extension import steps
from rank import witness


def mass(items,parsing):
    return sum(len(parsing[q.code])-1 for q in items if parsing[q.code])


def structure(out):
    main=[]
    inventory=[]
    checks=[]
    transfer=[]
    folder=results(out/"proofs")
    for name,pop in corpora():
        basis={}
        flat=[q.code for q in pop["all"]]
        for phase,data in pop.items():
            key=name+"-"+phase
            if not data:
                raise ValueError(key)
            forms=Counter(q.code for q in data)
            letters=sorted(set("".join(forms)))
            count=sum(map(len,(q.code for q in data)))
            minor=witness(data)
            packet=dict(name=key,hash=mark([(q.id,q.code) for q in data]),rank=minor,proofs={})
            inventory.append(dict(plan=name,phase=phase,n=len(data),forms=len(forms),
                                  units=len(letters),alphabet="".join(letters),lower=len(minor["columns"]),
                                  letters=count,sites=count-len(data),det=minor["determinant"],source=packet["hash"]))
            for mode in MODES:
                cert=hull(forms,mode)
                base=cert["base"]
                decomposition=solution(base,forms)
                check(forms,cert,decomposition)
                packet["proofs"][mode]=cert
                if phase=="fit":
                    extension=solution(base,flat)
                    basis[mode]=extension
                    target=pop["test"]
                    cover=[q for q in target if extension[q.code]]
                    transfer.append(dict(plan=name,mode=mode,base=len(base),test=len(target),covered=len(cover),
                                         sites=sum(len(t.code)-1 for t in target),forced=mass(cover,extension)))
                if phase=="all":
                    # The closure on the whole corpus can only add cuts.
                    for w,prior in basis[mode].items():
                        if prior:
                            assert cutset(prior)<=cutset(decomposition[w])
                n=mass(data,decomposition)
                single=sum(v*sum(len(q)==1 for q in decomposition[w]) for w,v in forms.items())
                main.append(dict(plan=name,phase=phase,mode=mode,base=len(base),singleton=sum(len(w)==1 for w in base),
                                 steps=len(cert["steps"]),rounds=cert["rounds"],sites=count-len(data),forced=n,
                                 optional=count-len(data)-n,one_sign=single,
                                 split_complete=sum(v for w,v in forms.items() if len(decomposition[w])==len(w)),
                                 n=len(data),largest=max(map(len,base))))
                if not name.startswith("literal-"):
                    continue
                for atom in ATOMS:
                    positions_here=[]
                    segments=Counter()
                    cuts=0
                    examples=["",""]
                    for t in data:
                        if atom not in t.code:
                            continue
                        seams=cutset(decomposition[t.code])
                        for j in range(len(t.code)-len(atom)+1):
                            if not t.code.startswith(atom,j):
                                continue
                            cut=int(any(k in seams for k in range(j+1,j+len(atom))))
                            loc=t.id+"@"+str(j+1)
                            positions_here.append(loc)
                            if not examples[cut]:
                                examples[cut]=loc
                            cuts+=cut
                            if not cut:
                                start=max([0]+[v for v in seams if v<=j])
                                stop=min([len(t.code)]+[v for v in seams if v>j])
                                segments[t.code[start:stop],j-start]+=1
                    partition,more=candidate_unit(base,atom,mode)
                    check([*base,atom],more)
                    assert sum(segments.values())+cuts==len(positions_here)
                    exact=segments[atom,0]
                    usable=0
                    if len(partition)==1:
                        enlarged=more["base"]
                        parsed=solution(enlarged,[v[0] for v in segments])
                        tests={}
                        for (carrier,i),multiplicity in segments.items():
                            assert carrier.startswith(atom,i)
                            seam=cutset(parsed[carrier])
                            if any(k in seam for k in range(i+1,i+len(atom))):
                                continue
                            left=max([0]+[v for v in seam if v<=i])
                            right=min([len(carrier)]+[v for v in seam if v>i])
                            pair=(carrier[left:right],i-left)
                            if pair not in tests:
                                tests[pair]=at_offset(enlarged,pair[0],atom,pair[1],mode)
                            usable+=int(tests[pair])*multiplicity
                    assert exact<=usable<=len(positions_here)-cuts
                    checks.append(dict(plan=name,phase=phase,mode=mode,atom=atom,n=len(positions_here),cut=cuts,
                                       possible=int(len(partition)==1),as_full=" ".join(partition),
                                       in_base=exact,usable=usable,
                                       open_example=examples[0],cut_example=examples[1]))
                    # An individually usable position need not work simultaneously with another.
            save(folder/(key+".json"),packet)
            print(key,"rank",len(minor["columns"]),len(letters),"free",main[-3]["base"],main[-3]["optional"],flush=True)
    rows(out/"inventories.csv",inventory)
    rows(out/"cuts.csv",main)
    rows(out/"units.csv",checks)
    rows(out/"transfer.csv",transfer)


def verify_yes(t,words,required,denied):
    c=t["codes"]
    assert 0<len(c)<=26 and len(c)==len(set(c))
    assert set(c)>=set(FIXED)|set(required) and not set(c).intersection(denied)
    assert instant(c) and all(1<=len(x)<=3 and set(x)<=set(string.ascii_lowercase) for x in c)
    tiles=solution(c,words)
    assert all(tiles.values())
    spare=26**3-sum(26**(3-len(x)) for x in c)
    assert spare>=26-len(c)
    return len(set(v for q in tiles.values() for v in q)),spare


def extension_cases(out):
    rows(out/"labels.csv",[r for t in ("ZL","IT","both") for r in sky(t)[1]])
    cases=[]
    conditional=[]
    record={}
    for name,data in extensions():
        seen=set(u.code for u in data)
        # An impossibility of the unmodified table also applies under any further restriction.
        baseline=steps(seen,FIXED)
        requests=[("plain","")]
        if name.startswith("stars-"):
            requests.extend(product(("include","avoid"),ATOMS))
        for how,atom in requests:
            required=[atom] if how=="include" else []
            denied=[atom] if how=="avoid" else []
            key=name+"-"+how+("-"+atom if atom else "")
            if how=="plain":
                res=baseline
            elif baseline["status"]=="no":
                res=dict(status="no",nodes=0,codes=[])
            else:
                res=steps(seen,FIXED,required,denied)
            used=spare=""
            if res["status"]=="yes":
                used,spare=verify_yes(res,seen,required,denied)
                if how=="plain":
                    cut=solution(res["codes"],seen)
                    conditional.extend(dict(plan=name,id=u.id,code=u.code,one_example=" ".join(cut[u.code]))
                                       for u in data if name.startswith("stars-"))
            cases.append(dict(plan=name,how=how,atom=atom,n=len(data),
                              loci=len({t.id.split("#")[0] for t in data}),forms=len(seen),
                              status=res["status"],nodes=res["nodes"],used=used,spare=spare,
                              size=len(res["codes"]),table=" ".join(res["codes"])))
            record[key]=res
        print(name,len(data),len(seen),baseline["status"],baseline["nodes"],flush=True)
    rows(out/"extensions.csv",cases)
    if conditional:
        rows(out/"example.csv",conditional)
    save(out/"completions.json",record)


def run(out,controls):
    if not __debug__:
        raise ValueError("Enable assertions")
    t=read_csv(controls/"cuts.csv")
    assert len(t)==64 and all(r["fit_false"]==r["test_false"]=="0" for r in t)
    gates=read_csv(controls/"decisions.csv")
    assert len(gates)==2 and not any(int(g["accepted"]) for g in gates)
    results(out)
    structure(out)
    extension_cases(out)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    p.add_argument("--controls",type=Path,default=HERE/"controles")
    run(**vars(p.parse_args()))
