"""Offline verification on stored data. Does not import the extension search or hull builder."""
from collections import Counter
from itertools import product
from math import perm
import json
import string
import sys

from resources import HERE,MODES,ATOMS,FIXED,mark,read_csv
from samples import corpora, extensions, sky
from inspect_code import check, instant, decompose
sys.path.insert(0,str(HERE.parent/"2026-12-13-retour-au-repere"))
from replay import manifest
from check import exact


def table(p):
    return read_csv(HERE/(p+".csv"))


def obj(p):
    return json.loads((HERE/(p+".json")).read_text(encoding="utf8"))


def bench():
    mech=obj("controles/mechanical")
    assert (mech["samples"],mech["extensions"],mech["accepted"])==(1407,7035,2047)
    assert mech["sets"]==dict(free=1033,prefix=675,suffix=675)
    cuts=table("controles/cuts")
    assert len(cuts)==64 and all(r["fit_false"]==r["test_false"]=="0" for r in cuts)
    for case,gold in [("positive",[26420,42684,5828,1364]),("shuffled",[42480,42684,9569,31])]:
        subset=[r for r in cuts if r["mode"]=="free" and r["case"]==case]
        assert len(subset)==16 and all(int(r["test_uncovered"])>0 or case=="shuffled" for r in subset)
        assert [sum(int(r["test_"+k]) for r in subset)
                for k in ("hits","gold","exact","uncovered")]==gold
    scores=table("controles/reading")
    assert len(scores)==32 and all(r["success"]=="0" for r in scores)
    assert Counter(r["case"] for r in scores if int(r["attempt"]))=={"shuffled":11}
    assert {r["lang"]:int(r["accepted"]) for r in table("controles/decisions")}=={"latin":0,"italien":0}
    print("Control summaries and abstention checked.",flush=True)


def verify_packets():
    cuts={(r["plan"],r["phase"],r["mode"]):r for r in table("manuscrit/cuts")}
    pop={(r["plan"],r["phase"]):r for r in table("manuscrit/inventories")}
    trans={(r["plan"],r["mode"]):r for r in table("manuscrit/transfer")}
    assert (len(pop),len(cuts),len(trans))==(48,144,36)
    count=0
    for name,cohort in corpora():
        for phase,data in cohort.items():
            key=name+"-"+phase
            proof=obj("manuscrit/proofs/"+key)
            count+=1
            source={x.id:x.code for x in data}
            forms=set(source.values())
            alpha="".join(sorted(set("".join(forms))))
            row=pop[name,phase]
            assert proof["name"]==key and proof["hash"]==mark(list(source.items()))==row["source"]
            assert (len(source),len(forms),alpha)==(int(row["n"]),int(row["forms"]),row["alphabet"])
            rank=proof["rank"]
            cols=rank["columns"]
            assert cols==alpha and len(cols)==int(row["lower"])==int(row["units"])
            assert all(source[k]==v for k,v in rank["words"].items())
            # rank.witness processes shortest words first. JSON object keys are sorted by locus.
            ordered=sorted(rank["words"].values(),key=lambda x:(len(x),x))
            matrix=[[w.count(c) for c in cols] for w in ordered]
            assert len(matrix)==len(cols) and exact(matrix)==rank["determinant"]==int(row["det"])!=0
            for mode in MODES:
                c=proof["proofs"][mode]
                assert c["mode"]==mode
                r=cuts[name,phase,mode]
                assert check(forms,c)==int(r["base"])
                lex=set(c["base"])
                lens=sorted(set(map(len,lex)))
                dec={w:decompose(w,lex,lens) for w in forms}
                mass=sum(len(dec[w])-1 for w in source.values())
                sites=sum(len(w)-1 for w in source.values())
                assert sites==int(r["sites"]) and mass==int(r["forced"])==sites-int(r["optional"])
                assert len(c["steps"])==int(r["steps"])
                if phase=="fit":
                    pieces=[decompose(t.code,lex,lens) for t in cohort["test"]]
                    s=trans[name,mode]
                    assert [int(s[f]) for f in ("test","covered","forced")]==[
                        len(pieces),sum(bool(v) for v in pieces),sum(len(v)-1 for v in pieces if v)]
    assert count==48
    assert [int(cuts["literal-both-"+g,p,"free"]["forced"]) for p in ("all","three") for g in "AB"]==[
        4405,14674,296,2094]
    units={(r["plan"],r["phase"],r["mode"],r["atom"]):r for r in table("manuscrit/units")}
    assert len(units)==864
    for g,p in product("AB",("all","three")):
        k=("literal-both-"+g,p,"free")
        assert units[k+("or",)]["possible"]=="0"
        assert units[k+("ee",)]["possible"]==str(int(p=="three"))
    ii=units["literal-IT-A","all","free","ii"]
    assert (ii["n"],ii["cut"],ii["possible"])==("958","0","0")
    print("48 source populations, full-rank minors, 144 codes and 36 transfers checked.",flush=True)


def obstruction(node,forms,lex,denied):
    """Check only cited words. Take the longest independently decodable prefix by DP."""
    def suffix(w):
        assert w in forms
        reach={0}
        for j in range(1,len(w)+1):
            if any(i in reach and w[i:j] in lex for i in range(j)):
                reach.add(j)
        assert len(w) not in reach
        return w[max(reach):]

    if set(node)=={"forbidden"}:
        assert node["forbidden"] in lex & denied
    elif set(node)=={"collision"}:
        a,b=node["collision"]
        assert a in lex and b in lex and a!=b and b.startswith(a)
    elif set(node)=={"capacity"}:
        assert instant(lex)
        assert len(lex)+len({suffix(w)[0] for w in node["capacity"]})>26
    else:
        assert set(node)=={"word","children"} and instant(lex)
        rest=suffix(node["word"])
        allowed={rest[:k] for k in (1,2,3) if k<=len(rest)}-denied-lex
        domains={c for c in allowed if instant(lex|{c})}
        assert domains==set(node["children"])
        for c,child in node["children"].items():
            obstruction(child,forms,lex|{c},denied)


def verify_tables():
    assert table("manuscrit/labels")==[{k:str(v) for k,v in row.items()}
                                      for tr in ("ZL","IT","both") for row in sky(tr)[1]]
    # Reconcile the 48 previously reported single labels and the 45 loci here.
    old=read_csv(HERE.parent/"2026-12-12-unites-de-lecture"/"images"/"inventaire"/"lines.csv")
    simple={r["locus"]:r["word"] for r in old if r["kind"]=="Ls" and r["word"]}
    current={r["loc"]:r["ZL"] for r in table("manuscrit/labels")
             if r["source"]=="both" and r["reason"]=="kept"}
    assert len(simple)==len(set(simple.values()))==48 and len(current)==45
    assert set(simple)-set(current)=={"f67r2."+s for s in ("52","55","60","61","62")}
    assert set(current)-set(simple)=={"f68r2.25","f68r3.18"}
    assert all(simple[k]==current[k] for k in set(simple)&set(current))
    assert sum(k.startswith(("f68r1.","f68r2.")) for k in simple)==39
    raw=dict(extensions())
    assert len(raw)==12
    sample=table("manuscrit/extensions")
    cases=obj("manuscrit/completions")
    trees=obj("contradictions/trees")
    assert len(sample)==len(cases)==156 and len(trees)==27
    used=set()
    expected=[]
    alphabet=set(string.ascii_lowercase)
    for r in sample:
        name,how,atom=(r[k] for k in ("plan","how","atom"))
        seq=raw[name]
        forms={q.code for q in seq}
        assert (int(r["n"]),int(r["loci"]),int(r["forms"]))==(
            len(seq),len({q.id.split("#")[0] for q in seq}),len(forms))
        assert (how=="plain" and not atom) or (how in ("include","avoid") and atom in ATOMS and name.startswith("stars-"))
        fixed=set(FIXED)|({atom} if how=="include" else set())
        denied={atom} if how=="avoid" else set()
        key=name+"-"+how+("-"+atom if atom else "")
        assert key not in used
        used.add(key)
        assert cases[key]==dict(codes=r["table"].split(),nodes=int(r["nodes"]),status=r["status"])
        if r["status"]=="no":
            assert not r["table"]
            obstruction(trees.pop(key),forms,fixed,denied)
            continue
        assert r["status"]=="yes" and key not in trees
        lex=set(r["table"].split())
        assert fixed<=lex and not lex & denied and len(lex)==int(r["size"])<=26
        assert all(set(x)<=alphabet and 1<=len(x)<=3 for x in lex) and instant(lex)
        cover={w:decompose(w,lex,(1,2,3)) for w in forms}
        assert all(cover.values())
        active={piece for v in cover.values() for piece in v}
        assert len(active)==int(r["used"])
        left=26**3-sum(26**(3-len(k)) for k in lex)
        assert int(r["spare"])==left>=26-len(lex)
        if how=="plain" and name.startswith("stars-"):
            expected.extend(dict(plan=name,id=q.id,code=q.code,one_example=" ".join(cover[q.code])) for q in seq)
        if how=="plain" and name.startswith("prose-"):
            assert all(decompose(q.code,lex,(1,2,3)) for q in raw["stars-both-all"])
        if key in ("stars-both-other-plain","stars-both-other-include-cth"):
            assert len(seq)==len(forms)==43 and len(lex)==19 and active==lex
            assert perm(26-len(FIXED),len(active-set(FIXED)))==70572902400
            target=("o","ct","h","e","y") if how=="plain" else ("o","cth","e","y")
            assert cover["octhey"]==target and cover["otys"]==("o","t","y","s")
    assert len(used)==156 and not trees and expected==table("manuscrit/example")
    print("129 extensions, 27 contradiction trees and both 19-piece examples checked.",flush=True)


if __name__=="__main__":
    if not __debug__:
        raise ValueError("Assertions required")
    bench()
    verify_packets()
    verify_tables()
    if (HERE/"REPLAY.json").exists():
        replay=obj("REPLAY")
        assert not replay["differences"] and replay["study"]==88 and replay["files"]==63
        assert all(manifest(HERE,k)==v for k,v in replay["directories"].items())
    print("OK")
