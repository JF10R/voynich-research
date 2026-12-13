"""Offline integrity checks for the junction and binary reports. No external books required."""
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent/"2026-12-13-retour-au-repere"))
from replay import manifest
from channels import BASE, MANIFEST, PLANS, V_RULES, check_pin, mark, plans, read_csv, select, statistics
from channels import packets, symbols, counts_v, errors, rule_id
from segments import segments
from verify import verify


def table(p):
    return read_csv(BASE/(p+".csv"))


def obj(p):
    return json.loads((BASE/(p+".json")).read_text(encoding="utf8"))


def tot(rows, k):
    return sum(int(r[k]) for r in rows)


def controls():
    reg = table("etalonnage/positives")
    neg = table("etalonnage/negatives")+table("etalonnage/scrambles")
    assert len(reg)==80 and len(neg)==108 and tot(neg,"calls")==0
    assert len(table("etalonnage/materials"))==48
    assert Counter((r["mode"],float(r["accuracy"])>=.90 and bool(int(r["calls"]))) for r in reg)=={
        ("J",True):45, ("J",False):3, ("R",True):32}
    assert tot(reg,"whole")==36
    certificates = table("etalonnage/certificates")
    assert len(certificates)==240 and all(int(r["true_cut"])<=int(r["cap"]) for r in certificates)
    assert obj("etalonnage/tests")==dict(n=67,excess={"0":65,"1":2})
    assert obj("comparaison/self_test")==dict(cases=237,starts=10888)
    alt = table("frequences/profiles")
    assert len(alt)==32 and (tot(alt,"pass_case"),tot(alt,"whole"),tot(alt,"false_call"))==(15,1,0)
    trim = table("notices/profiles")
    assert len(trim)==16 and tot(trim,"pass_case")==7
    assert tot(table("notices/prefixes"),"removed")==151633
    for src,n in (("manuscrit",12),("notices",6)):
        target=table(src+"/transfer")
        assert len(target)==n and tot(target,"calls")==0
        assert all(float(q["bits"])>3.6 and float(q["gain"])<2 for q in target)
        if src=="manuscrit":
            assert round(min(float(q["bits"]) for q in target),3)==6.216
            assert round(max(float(q["gain"]) for q in target),3)==.621
    print("Calibration and abstention checks passed.",flush=True)


@lru_cache(None)
def packets_for(plan,mode):
    tr,g = plan.rsplit("-",1)
    return tuple(packets(part,mode) for part in select(g,plans(tr)))


def check_graphs():
    hist = {r["tag"]:r for r in table("manuscrit/histograms")}
    graph = {(r["mode"],r["plan"],r["phase"],r["rule"]):r for r in table("manuscrit/graphs")}
    layouts = obj("manuscrit/layouts")
    assert (len(graph),len(hist),len(layouts))==(684,960,102)
    covered,primary = set(),set()
    positions = []
    for mode,plan,phase,name in list(graph)+[(r["mode"],r["plan"],"fit",r["rule"])
                                            for r in hist.values() if r["phase"]=="fit"]:
        fit,test = packets_for(plan,mode)
        if phase.startswith("hand"):
            src=[q for q in fit+test if q[1]==phase[4:]]
        else:
            src={"all":fit+test,"fit":fit,"test":test}[phase]
        tag="-".join((mode,plan,phase,name))
        rule=None if mode=="J" else (int(name[0]),name[1],int(name[2]))
        seq=symbols(src,rule)
        if mode!="J":
            assert rule in V_RULES and rule_id(rule)==name
            h=hist[tag]
            v=counts_v(seq)
            assert v==[int(h[f"code{i:02d}"]) for i in range(32)]
            assert sum(v)==int(h["n"]) and sum(i>0 for i in v)==int(h["types"])
            assert all(errors(v,m)==int(h[f"bad{m}"]) for m in (22,26))
            covered.add(tag)
            if phase=="fit":
                continue
        elif phase=="all":
            positions.extend(dict(plan=plan,locus=k,hand=hand,n=str(len(w)),edges=str(len(w)-1),
                                  units=" ".join(w)) for (k,hand,_),w in zip(src,seq,strict=True) if w)
        row=graph[mode,plan,phase,name]
        assert all(str(v)==row[k] for k,v in statistics(seq).items())
        sizes=[len(w) for w in seq if w]
        assert mark(sizes)==row["mask"] and sizes==layouts[row["mask"]]
        if not row["proof"]:
            assert mode!="J" and phase=="test"
            continue
        assert tag==row["proof"]
        proof=obj("manuscrit/proofs/"+tag)
        assert proof["scope"]==tag and mark(seq)==mark(proof["sequences"])
        assert proof["locus"]==[q[0] for q in src]
        cert=proof["certificate"]
        assert verify(seq,cert)==int(row["upper"])
        assert cert["changes"]==int(row["lower"]) and cert["loops"]==int(row["loops"])
        primary.add(tag)
    assert sorted(positions,key=str)==sorted(table("manuscrit/positions"),key=str)
    assert len(primary)==364 and covered==set(hist)
    assert {p.stem for p in (BASE/"manuscrit/proofs").glob("*.json")}==primary
    assert all(q["units"]=="y|q y|q y|q y|q y|l" for q in positions if q["locus"]=="f75r.38")
    for mode,expected in (("V",[(29,11,4),(32,45,17),(32,31,14),(32,113,43)]),
                          ("R",[(30,24,10),(32,66,30),(32,107,46),(32,289,120)])):
        for plan,values in zip(PLANS,expected,strict=True):
            items=[v for v in hist.values() if (v["plan"],v["mode"],v["phase"])==(plan,mode,"all")]
            assert len(items)==40
            assert tuple(min(int(r[k]) for r in items) for k in ("types","bad22","bad26"))==values
    print("684 sequence lists, 364 primary certificates and 960 histograms checked.",flush=True)
    return graph


def comparisons(graph):
    check_pin(MANIFEST)
    sizes={(r["source"],r["book"]):int(r["n"]) for r in read_csv(MANIFEST)}
    assert len(sizes)==190
    raw=defaultdict(list)
    for q in table("comparaison/minima"):
        raw[q["mask"]].append(q)
    assert len(raw)==102 and sum(map(len,raw.values()))==18782
    full=table("comparaison/bounds")
    for r in (a for a in full if a["scope"]=="all"):
        phase=r["phase"]
        key=(r["mode"],r["plan"],"all" if phase=="separate" else phase,r["rule"])
        parent=graph[key]
        if phase=="separate":
            hands=[a for a in graph.values() if a["plan"]==r["plan"] and a["phase"].startswith("hand")]
            assert tot(hands,"upper")==int(r["upper"])
        else:
            assert parent["upper"]==r["upper"]
        runs=raw[parent["mask"]]
        width=int(parent["n"])
        assert len(runs)==int(r["books"])==sum(v>=width for v in sizes.values())
        assert int(r["too_short"])+len(runs)==190
        assert tot(runs,"windows")==int(r["windows"])==sum(max(0,v-width+1) for v in sizes.values())
        assert tot(runs,"blocks")==int(r["fixed"])==sum(v//width for v in sizes.values())
        assert min(int(q["min_changes"]) for q in runs)==int(r["min_window"])
        assert min(int(q["min_fixed"]) for q in runs)==int(r["min_fixed"])
        assert min(int(q["min_unbroken"]) for q in runs)==int(r["min_unbroken"])
        counts=[next(x.split(":")[1:] for x in q["survivors"].split() if x.split(":")[0]==r["upper"])
                for q in runs]
        assert [sum(map(int,seq)) for seq in zip(*counts)]==[int(r["window_pass"]),int(r["fixed_pass"])]
    def junctions(rows,phase):
        return {q["plan"]:q for q in rows if q["scope"]=="all" and q["plan"] in PLANS
                and q["phase"]==phase and q["mode"]=="J"}
    before=junctions(full,"all")
    after=junctions(table("notices/bounds"),"all")
    def column(d,k):
        return [int(d[p][k]) for p in PLANS]
    assert column(before,"upper")==[1242,3648,2871,9259]
    assert column(before,"min_window")==[1103,3715,2872,10020]
    assert column(before,"window_pass")==[84659,0,0,0] and column(after,"window_pass")==[4604,0,0,0]
    assert column(junctions(full,"separate"),"upper")==[1272,3771,2929,9425]
    assert column(after,"min_window")==[1103,3842,2902,10246]
    assert int(before["IT-B"]["min_unbroken"])-2137==9286
    assert int(after["IT-B"]["min_unbroken"])-2137==9530
    assert int(junctions(full,"test")["IT-B"]["window_pass"])==31
    assert int(junctions(table("notices/bounds"),"test")["IT-B"]["window_pass"])==0
    for mode,n in (("V",36),("R",0)):
        rows=[r for r in full if (r["plan"],r["mode"],r["phase"],r["scope"])==("IT-B",mode,"all","all")]
        assert len(rows)==40 and sum(int(r["window_pass"])>0 for r in rows)==n
        if mode=="R":
            assert min(int(q["min_window"])-int(q["upper"]) for q in rows)==174
    print("Document lengths, summary counts and comparison bounds checked.",flush=True)


def local():
    inputs,stats=segments()
    assert len(inputs)==6
    assert [{k:str(v) for k,v in r.items()} for r in stats]==table("extraits/runs")
    cuts=table("extraits/local_cuts")
    assert len(cuts)==7
    for r in cuts:
        key=r["label"]
        proof=obj("extraits/proofs/"+key)
        if r["scope"]=="longest":
            src=inputs[key.removeprefix("J-")]
            assert proof["locus"]==[q[0] for q in src] and mark(proof["sequences"])==mark(symbols(src))
        else:
            assert proof["locus"]==["f75r.38"] and proof["sequences"]==[["y|q"]*4+["y|l"]]
        assert verify(proof["sequences"],proof["certificate"])==int(r["upper"])
    t=table("localisation/plants")
    assert len(t)==tot(t,"included")==84 and all(q["books"]=="2" for q in t)
    assert sum(int(q["survive"])==1 for q in t)==72
    assert sum(int(q["shuffled"])>0 for q in t)==12 and tot(t,"shuffled_same")==1
    matches=table("extraits/matches")
    assert len(matches)==993 and len({q["label"] for q in matches if q["scope"]=="aggregate"})==324
    assert all(not int(q["survive"]) for q in matches if q["scope"]!="example" and q["style"]!="free")
    free={r["label"]:r for r in matches if r["style"]=="free" and int(r["survive"])}
    mixed=table("orientations/mixed")
    assert len(mixed)==44 and set(free)=={r["label"] for r in mixed}
    for r in mixed:
        prior=free[r["label"]]
        assert r["free"]==prior["survive"] and r["windows"]==prior["windows"]
        assert int(r["same_table"])==(1521 if prior["scope"]=="example" else 0)
    assert obj("orientations/controls")==dict(brute=2128,plants=84,positive=567)
    print("Six longest runs, one example, 84 planted positions and 44 orientation checks verified.")


def run():
    if not __debug__:
        raise ValueError("Assertions required")
    controls()
    comparisons(check_graphs())
    local()
    if (BASE/"REPLAY.json").exists():
        log = obj("REPLAY")
        assert not log["differences"] and log["study"]==86 and log["files"]==421
        assert all(manifest(BASE,k)==v for k,v in log["directories"].items())
    print("OK")


if __name__=="__main__":
    run()
