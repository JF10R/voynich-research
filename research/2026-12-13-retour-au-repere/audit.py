"""Check report numbers, source alignment, arithmetic proofs and folded graphs offline."""
from collections import Counter
from functools import lru_cache
from itertools import product
import argparse
import json

from replay import manifest
from common import AREA, filtered, generate, mark, read_csv
from channels import printable
from check import verify_graph, verify_minors
from example import raw_rows
from fold import independent
from verify_turns import verify as verify_signed


def table(p):
    return read_csv(AREA/(p+".csv"))


def obj(p):
    return json.loads((AREA/(p+".json")).read_text(encoding="utf8"))


def calibration():
    tests = table("controles/calibration")
    groups = table("controles/decisions")
    assert len(tests)==144 and len({r["id"] for r in tests})==144
    assert len(groups)==6 and len({(r["mode"],r["prime"]) for r in groups})==6
    assert set(Counter(r["case"] for r in tests).values())=={24}
    pos = [r for r in tests if r["case"]=="positive"]
    assert all(r["identified"]=="1" and r["fails"]=="0" for r in pos)
    assert [sum(int(r[k]) for r in pos) for k in ("recovered","calls","whole","correct","total")]==[23,17,9,85925,95868]
    assert [r["id"] for r in pos if r["recovered"]=="0"]==["dante-stop-2-positive"]
    assert all(len(r["step"])==(21 if r["recovered"]=="0" else 22) for r in pos)
    assert sum(float(r["accuracy"])>=.95 for r in pos)==21
    for r in tests:
        if r["case"]!="positive":
            assert r["calls"]=="0"
        if r["case"] in ("one-fit","unconstrained"):
            assert r["identified"]=="0"
        if r["case"]=="one-test":
            assert r["fails"]=="1"
        if r["case"] in ("shuffled","scrambled"):
            assert r["identified"]=="1" and r["fails"]=="0"
    for g in groups:
        rows = [r for r in pos if r["mode"]==g["mode"] and r["prime"]==g["prime"]]
        assert len(rows)==4
        hits = sum(r["recovered"]=="1" and float(r["accuracy"])>=.95
                   and float(r["bits"])<=3.60 and float(r["gain"])>=2 for r in rows)
        assert int(g["passed"])==hits and int(g["accepted"])==(hits==4)
    assert sum(int(r["passed"]) for r in groups)==16
    assert [(r["mode"], r["prime"]) for r in groups if int(r["accepted"])]==[("stop","3")]
    small = obj("controles/mechanical")
    assert [small[k] for k in ("small","permutation_trials","modular")]==[92,11928,644]
    cases = obj("mecanismes/noncommuting")["cases"]
    assert len(cases)==4 and all(r["size"]==4500 and r["read_back"]==r["message"] for r in cases)
    tests = obj("temoins-sens/calibration")
    assert sum(r["tested"] for r in tests["direct"])==1980
    assert len(tests["rotations"])==6
    assert all(r["candidates"][str(r["mask"])]=="movement" for r in tests["rotations"])
    readers = table("manuscrit/reader")
    assert len(readers)==6 and all(r["dimensions"]=="2:0 3:0 5:0" and not int(r["read_attempted"]) for r in readers)
    assert not obj("manuscrit/attempts")
    print("24 hidden-key and 120 comparison cases, 16 full passes. No manuscript reader admitted.",flush=True)


@lru_cache(None)
def series(tr,g,k):
    return generate(tr,g,k)


def inputs(plan):
    tr,g,kind,*suffix = plan.split("-")
    if kind in ("full","three"):
        rows = series(tr,g,"line")
        if kind=="three":
            rows = filtered(rows)
        if not suffix:
            return rows
        assert len(suffix)==2 and suffix[0]=="without"
        return [u for u in rows if u.sheet!=suffix[1]]
    phase, = suffix
    assert phase in ("all","fit","test")
    return [u for u in series(tr,g,kind) if phase in ("all",u.phase)]


def check_archive():
    archive = obj("manuscrit/minors")
    systems = table("manuscrit/systems")
    omitted = table("manuscrit/leave_one_out")
    main = table("manuscrit/main")
    assert (len(systems),len(omitted),len(archive),len(main))==(78,288,366,12)
    assert len([r for r in omitted if r["lost"]])==5
    assert set(archive)=={r["plan"] for r in systems+omitted}
    assert sum(r["kind"]=="word" for r in systems)==18
    for r in systems+omitted:
        key = r["plan"]
        data = inputs(key)
        words = {u.id:u.code for u in data}
        assert len(data)==len(words)==int(r["paths"])
        assert sum(map(len,words.values()))==int(r["n"])
        assert mark(list(words.items()))==r["hash"]
        assert r["status"]==archive[key]["status"]=="stationary"
        assert verify_minors(archive[key], r["units"], words)==int(r["gcd"])==1
        if "vertices" in r:
            graph = independent(words.values())
            assert verify_graph(words.values(),graph)==int(r["vertices"])
            assert graph["end"]==int(r["end"]) and graph["rounds"]==int(r["rounds"])
            assert (int(r["vertices"])==1)==(r["kind"]=="word")
            graph.pop("rounds")
            graph.update(start=0,initial_vertices=2+int(r["n"])-len(words))
            assert mark(graph)==r["graph_hash"]
        else:
            full = inputs(r["preset"])
            expected = set("".join(u.code for u in full))-set(r["units"])
            assert expected==set(r["lost"])
    assert {r["preset"]+"-without-"+r["removed"] for r in omitted}=={
        r["plan"]+"-without-"+u.sheet for r in main for u in inputs(r["plan"])}
    for r in main:
        key = r["plan"]
        ref = key.replace("-full","-line-all")
        summary, = [q for q in systems if q["plan"]==ref]
        assert all(summary[k]==r[k] for k in summary if k!="plan")
        rows = {u.id:u.code for u in inputs(key)}
        cover = obj("manuscrit/proofs/"+key)
        assert cover["alphabet"]==r["units"] and len(cover["cover"])==int(r["disjoint"])
        used = set()
        for certificate in cover["cover"]:
            selected = certificate["selected"]
            assert not used.intersection(selected)
            assert all(rows[k]==v for k,v in selected.items())
            assert verify_minors(certificate["proof"],r["units"],selected)==1
            used.update(selected)
        assert len(used)==cover["used"]==int(r["used"])
        if key=="IT-B-full":
            assert len(used)==615 and len(cover["cover"])==10
    print("366 additive systems, 78 folded graphs, 12 sets of disjoint certificates verified.",flush=True)


def examples():
    numbers = {tr:raw_rows(tr) for tr in ("ZL","IT")}
    for g,n,k in (("A",347,27),("B",571,29)):
        words = {q.id:q.code for q in series("both",g,"word")}
        rows = table("exemple/"+g)
        assert [r["code"] for r in rows[:3]]==["o","r","or"]
        known = set()
        for i,r in enumerate(rows,1):
            key = r["loc"]+"#"+r["word"]
            w = words[key]
            assert r["code"]==w and r["EVA"]==printable(w,"ZL")
            assert r["units"].split()==[printable(x,"ZL") for x in w]
            assert int(r["n"])==i and r["group"]==g
            assert all(int(r[tr])==numbers[tr][r["loc"]] for tr in numbers)
            if i<=2:
                assert r["fixes"]==""
            elif i==3:
                assert r["fixes"]=="o r"
                known.update(w)
            else:
                x, = [a for a in w if a not in known]
                assert r["fixes"]==printable(x,"ZL")
                known.add(x)
        assert known==set("".join(words.values())) and len(known)==k
        doc = obj("sens/"+g)
        lines = {q.id:q.code for q in series("both",g,"line")}
        assert len(lines)==n
        actual = {a:w for a,w in lines.items() if set(w)<=set(doc["core"])}
        assert doc["paths"]==actual and doc["order"]==list(actual)
        fixed = set(doc["core"])
        for step in doc["extend"]:
            assert lines[step["id"]]==step["word"]
            assert [x for x in step["word"] if x not in fixed]==[step["add"]]
            fixed.add(step["add"])
        assert fixed==known
    print("All 58 example records and both signed cores linked to the IVTFF inputs.",flush=True)


def run(fast):
    if not __debug__:
        raise ValueError("Assertions required")
    calibration()
    examples()
    check_archive()
    stats = table("sens/summary")
    assert len(stats)==4 and sum(int(r["minors"]) for r in stats)==151932
    assert sum(int(r["tested"]) for r in stats)==73728
    assert all(r["tested"]==r["stationary"] and int(r["other"])==0 for r in stats)
    if not fast:
        exact = verify_signed(AREA/"sens")
        for r in stats:
            k = r["group"]+("-reversed" if int(r["reverse"]) else "-forward")
            assert exact[k]["masks"]==int(r["tested"]) and exact[k]["minors"]==int(r["minors"])
    else:
        print("Fast mode skips modular recomputation of the signed determinants.")
    if (AREA/"REPLAY.json").exists():
        log = obj("REPLAY")
        assert not log["differences"] and log["study"]==87 and log["files"]==36
        assert all(manifest(AREA,k)==v for k,v in log["directories"].items())
    print("OK")


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--fast",action="store_true")
    run(**vars(cli.parse_args()))
