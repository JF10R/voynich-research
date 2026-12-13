"""Inputs shared with the junction project. Sequences contain abstract signs, not Latin letters."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import sys

AREA=Path(__file__).resolve().parent
STUDY=AREA.parent/"2026-12-13-signes-aux-espaces"
sys.path.insert(0,str(STUDY))

from channels import PLANS, clean, mark, plans, read_csv, results, rows, save, select


@dataclass(frozen=True, slots=True)
class Item:
    id: str
    sheet: str
    hand: str
    phase: str
    code: str


def source(tr):
    return [[l for l in part if clean(l)] for part in plans(tr)]


def generate(tr,group,kind):
    lines=select(group,source(("ZL" if tr=="both" else tr)+("-char" if kind=="literal" else "")))
    both=tr=="both"
    if both:
        others=select(group,source("IT"+("-char" if kind=="literal" else "")))
    out=[]
    for i,part in enumerate(lines):
        phase=("fit","test")[i]
        if both:
            compare={l.loc:(l.words,l.hand,l.sheet) for l in others[i]}
        for l in part:
            if both and compare.get(l.loc)!=(l.words,l.hand,l.sheet):
                continue
            if kind=="word":
                for j,w in enumerate(l.words,1):
                    out.append(Item(l.loc+"#"+str(j),l.sheet,l.hand,phase,w))
            elif kind in ("line","literal","spaces"):
                out.append(Item(l.loc,l.sheet,l.hand,phase,("." if kind=="spaces" else "").join(l.words)))
            else:
                raise ValueError(kind)
    assert len({q.id for q in out})==len(out)
    return out


def filtered(items,k=3):
    unit_sheet=Counter(ch for sh in {u.sheet for u in items}
                       for ch in set("".join(u.code for u in items if u.sheet==sh)))
    return [u for u in items if all(unit_sheet[z]>=k for z in u.code)]


def geometry():
    g=[[],[]]
    for j,p in enumerate(source("ZL")):
        a,b=([sum(map(len,l.words)) for l in p if l.group==k and sum(map(len,l.words))>=7] for k in "AB")
        for i in range(2*max(len(a),len(b))):
            s=(a,b)[i%2]
            g[j].append(s[(i//2)%len(s)])
    return g
