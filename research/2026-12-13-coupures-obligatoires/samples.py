"""Admissible physical lines and star loci, with no fitted readings."""
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from collections import defaultdict
import json
import re
from resources import ROOT,clean,digest,plans,select
from corpus import read_pin, IVT, FNS, LINE


@dataclass(frozen=True)
class Token:
    id: str
    phase: str
    sheet: str
    code: str


@lru_cache(None)
def extract(tr,units):
    by_id={}
    tag=tr+("-char" if units=="literal" else "")
    for phase,part in zip(("fit","test"),plans(tag)):
        for q in part:
            if clean(q):
                assert q.loc not in by_id
                by_id[q.loc]=(phase,q.sheet,q.hand,q.group,q.words)
    return by_id


def words(tr,g,units):
    one=extract("ZL" if tr=="both" else tr,units)
    other=extract("IT",units) if tr=="both" else one
    tokens=[]
    for loc,v in one.items():
        if v[3]==g and v==other.get(loc):
            for k,w in enumerate(v[-1],1):
                tokens.append(Token(loc+"#"+str(k),v[0],v[1],w))
    assert len(tokens)==len({q.id for q in tokens})
    return tokens


def sets(tokens):
    sheets=defaultdict(set)
    for t in tokens:
        sheets[t.code].add(t.sheet)
    return dict(fit=[t for t in tokens if t.phase=="fit"],
                test=[t for t in tokens if t.phase=="test"],
                all=tokens,
                three=[t for t in tokens if len(sheets[t.code])>=3])


@lru_cache(None)
def labels():
    raw=(ROOT/"voynich_phase40/results/all_star_labels.json").read_bytes()
    assert digest(raw)=="b9c2e3347c66d3c8dca76613a525c96c5cde8555f519f762b31316395c79589a"
    registry=json.loads(raw)["records"]
    fresh={}
    for tr in ("ZL","IT"):
        lines=read_pin(IVT/FNS[tr]).decode("latin1").splitlines()
        docs={r["locus"]:r for r in registry if r["source"]==tr}
        assert len(docs)==64
        fresh[tr]={}
        for loc,row in docs.items():
            line=lines[row["source_line"]-1]
            assert line.strip()==row["line"].strip()
            m=LINE.match(line)
            assert m[1]+"."+m[2]==loc and m[4]=="Ls" and m[5].strip()==row["raw"]
            fresh[tr][loc]=row["raw"]
    assert set(fresh["ZL"])==set(fresh["IT"])
    return fresh


def sky(tr):
    raw=labels()
    known={p["locus"] for p in json.loads((ROOT/"voynich_phase40/ANCHORS.json").read_text())["anchors"]}
    assert len(known)==5
    log=[]
    tokens=[]
    for loc,a in raw["ZL"].items():
        b=raw["IT"][loc]
        value=b if tr=="IT" else a
        reason="kept"
        if tr=="both" and a!=b:
            reason="different"
        elif not re.fullmatch(r"[a-z]+(?:[.][a-z]+)*",value):
            reason="markup"
        anchor=int(loc in known)
        log.append(dict(source=tr,loc=loc,ZL=a,IT=b,reason=reason,anchor=anchor))
        if reason=="kept":
            tokens.extend(Token(loc+"#"+str(i),"anchor" if anchor else "other","",w)
                          for i,w in enumerate(value.split("."),1))
    return tokens,log


def corpora():
    for units,tr,g in product(("literal","composed"),("ZL","IT","both"),"AB"):
        yield "-".join([units,tr,g]),sets(words(tr,g,units))


def extensions():
    for tr in ("ZL","IT","both"):
        stars,log=sky(tr)
        yield "stars-"+tr+"-all",stars
        yield "stars-"+tr+"-other",[q for q in stars if q.phase=="other"]
        for g in "AB":
            yield "prose-"+tr+"-"+g,words(tr,g,"literal")
