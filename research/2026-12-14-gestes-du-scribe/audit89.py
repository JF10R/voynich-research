"""Audit earlier codebook ambiguity and locate contributions to the new aggregate.

Descriptive, after results. No fit or reassessment of the order gate.
"""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from itertools import groupby
import json
import math
from pathlib import Path
import sys

from data89 import HOME, STUDIES, create, dump, table, checked, read

OLD=STUDIES/"2026-12-13-coupures-obligatoires/manuscrit"
CONDITIONAL=dict(zip("a t y l o ch r d p".split(),"aceloprtx",strict=True))
PINS={"extensions.csv":"40ac69daabaa68f23e4ff97d16b27adae7447e670a5d11960bb51d8897fe9a89",
      "labels.csv":"1a9cb86fb0c9b895965da2540be548c57e7a659332a34628197853caccdc350b"}


def records(name):
    return csv.DictReader(checked(OLD/name,PINS[name]).decode().splitlines())


def instantaneous(code):
    return all(x and not any(y.startswith(x)for y in code if y!=x)for x in code)


def cuts(w,code):
    # Also works for non-prefix codes. Keep actual parses to expose ambiguities.
    ways=[[] for i in range(len(w)+1)]
    ways[0]=[()]
    for i in range(len(w)):
        if ways[i]:
            for s in code:
                if w.startswith(s,i):
                    ways[i+len(s)].extend(x+(s,)for x in ways[i])
    return ways[-1]


def counterexample(out):
    # Control: a surface distinguishing two possible repertoires, and an illegal
    # left-prefix collision. Extending a code with other names cannot undo it.
    sets=[tuple(r["table"].split())for r in records("extensions.csv")if
          r["plan"]=="stars-both-other" and (r["how"]=="plain"or
          r["how"]=="include"and r["atom"]=="cth")]
    x,y=sets
    assert set(x)-set(y)=={"ct"} and set(y)-set(x)=={"cth"}
    assert all(len(c)==len(set(c))==19 and instantaneous(c) and
               set(CONDITIONAL)<=set(c)for c in sets)
    assert cuts("octy",x)==[("o","ct","y")] and not cuts("octy",y)
    z=x+("cth",)
    assert not instantaneous(z) and len(cuts("octhey",z))==2
    rows=[]
    for r in records("labels.csv"):
        if r["source"]!="both" or r["reason"]!="kept" or int(r["anchor"]):
            continue
        assert r["ZL"]==r["IT"]
        for j,w in enumerate(r["ZL"].split("."),1):
            a,b=[cuts(w,c)for c in sets]
            assert len(a)==len(b)==1
            i,ii=a[0],b[0]
            s,t="".join(i),"".join(ii)
            assert w==s==t
            assert len(i)-len(ii)==w.count("cth")
            rows.append(dict(location=r["loc"],index=j,eva=w,table_I=" ".join(i),
                 table_II=" ".join(ii),len_I=len(i),len_II=len(ii),rendered_eva_I=s,
                 rendered_eva_II=t,distinct=int(i!=ii)))
    assert len(rows)==43 and len({r["location"]for r in rows})==41
    example=next(r for r in rows if r["location"]=="f68r1.13")
    assert example["eva"]=="octhey" and [example["len_I"],example["len_II"]]==[5,4]
    # A common projective surface model first concatenates the encoded units and
    # then draws the same string. The codebooks alone do not specify pen lifts.
    table(out/"roundtrip.csv",rows)
    return dict(words=len(rows),places=len({r["location"]for r in rows}),
        differ=sum(r["distinct"]for r in rows),example=example,
        theoretical_control="octy",ambiguous_control="cth added to I",both_prefix_free=True,
        qualification="Same EVA strings; no imposed unit-to-gesture relation or raw pixel prediction.")


def locate(out):
    # No further tests. Decompose the observed minus expected count of
    # overlapped t's by whether the tall composite starts its word.
    root=HOME/"resultats/17-politique"
    baseline=read(root/"results.csv")
    allrows=[]
    for ed in ("ZL","IT"):
        x=read(root/(ed+"-front-all.csv"))
        fixed=next(r for r in baseline if r["edition"]==ed and r["order"]=="front"and r["sample"]=="all")
        assert len(x)==len({r["word"]for r in x})
        cells=defaultdict(list)
        sheets=defaultdict(set)
        for k,group in groupby(x,key=lambda r:r["gid"]):
            g=list(group)
            assert len({(r["sheet"],r["pre"],r["post"],r["role"]) for r in g})==1
            start="prefix" if g[0]["pre"] else "initial"
            n=len(g)
            observed=sum(int(r["t"])*int(r["crossed"])for r in g)
            t=sum(int(r["t"])for r in g)
            crossed=sum(int(r["crossed"])for r in g)
            for att in ("all",start):
                cells[att].append((n,observed,t,crossed-observed,n-t,Fraction(t*crossed,n)))
                sheets[att].add(g[0]["sheet"])
        for att in ("all","initial","prefix"):
            n,a,b,c,d,e=map(sum,zip(*cells[att]))
            if att=="all":
                assert n==int(fixed["words"]) and a==int(fixed["observed"])
                assert math.isclose(float(e),float(fixed["expected"]))
            allrows.append(dict(edition=ed,position=att,strata=len(cells[att]),sheets=len(sheets[att]),
                    n=n,t_overlap=a,t_total=b,k_overlap=c,k_total=d,t_expected=float(e),
                    t_excess=float(a-e)))
    table(out/"by_position.csv",allrows)


def gate(out):
    def j(path):
        return json.loads((HOME/"resultats"/path).read_text())
    sim=j("20-ordre/decision.json")["pass_controls"]
    hist=j("22-arbitrage/decision.json")["pass_history"]
    dump(out/"audit.json",dict(surface=counterexample(out),
          simulated_gate=sim,historical_gate=hist,order_test_eligible=sim and hist,
          order_test_applied=False,source_hashes=PINS))


if __name__=="__main__":
    dest=create(sys.argv[1])
    locate(dest)
    gate(dest)
