"""Validate optimality from the editions and certificate only. Standard library, no optimizer."""
from verification95 import ED,read,checker,CUT,add,learn
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
import json
import csv
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
INIT=HERE.parent/"2026-12-19-fabrication"


def antecedents(word,next_word):
    assert word not in CUT
    src={word}
    if next_word in CUT:
        src.add(word+next_word)
    out=set(src)
    for s in src:
        out.add("d"+s)
        if s.startswith("qo"):
            out.add(s[1:])
        if s.startswith("o"):
            out.add("q"+s)
    return out


def readstock():
    pool=set()
    base=set()
    pages=defaultdict(Counter)
    books=[]
    for ed,(name,digest) in ED.items():
        rows=read(ROOT/"voynich_20261028/data"/name,digest)
        books.append(rows)
        counts=defaultdict(Counter)
        for pg,g,n,text,line,strict in rows.values():
            counts[g].update(line)
            pool.update(line)
            for w in line:
                add(pages[pg],w,1)
        for g,c in counts.items():
            cfg={"A":"6_A","B":"4b"}[g]
            size=json.loads((INIT/("REGLAGES"+cfg+".json")).read_text())["reserve"]
            cutoff=sorted(c.values(),reverse=True)[size-1]
            base.update(k for k,v in c.items() if v>=cutoff)
    return pool,base,pages,books


def check(path):
    if not __debug__:
        raise RuntimeError("Do not disable assertions")
    with path.open(encoding="utf8") as fh:
        proof=list(csv.DictReader(fh))
    pool,base,pages,(zl,it)=readstock()
    budget={q["supply"] for q in proof}
    assert len(budget)==len(proof) and budget<=pool-base
    # Upper certificate. Check every target without consulting its saved result.
    plain=checker(base)[0]
    fixed=checker(base|budget)[0]
    tasks={}
    n=0
    for loc,(pg,g,zn,raw,line,strict) in zl.items():
        if not strict or loc not in it or it[loc][3]!=raw or it[loc][-1]!=strict:
            continue
        assert line==it[loc][4]
        for i in range(1,len(line)-1):
            word=line[i]
            if len(word)<4:
                continue
            n+=1
            current=pages[pg]
            add(current,word,-2)
            triple=line[i-1:i+2]
            if plain(current,*triple,True):
                tasks[loc+".w"+str(i+1)]=(pg,zn,it[loc][2],triple)
            assert not fixed(current,*triple,True)
            add(current,word,2)
    # Lower certificate. Classify all single additions by rebuilding their
    # independent transition endings. Any whole donor word costs one slot.
    features={w:tuple(sorted(learn([w])[0])) for w in pool-base}
    initial=tuple(sorted(learn(base)[0]))
    @lru_cache(None)
    def pool_for(prefix):
        tail="^^"+prefix
        assert not tail.endswith(initial)
        assert not any(w.startswith(prefix) for w in base)
        return {w for w,terms in features.items() if w.startswith(prefix) or tail.endswith(terms)}
    seen=set()
    for j,q in enumerate(proof,1):
        assert int(q["number"])==j
        pg,zn,nn,triple=tasks[q["id"]]
        assert pg==q["page"] and zn==int(q["ZL"]) and nn==int(q["IT"])
        assert triple==(q["previous"],q["word"],q["following"])
        options=antecedents(triple[1],triple[2])
        branch=dict(pair.split("=") for pair in q["branch"].split())
        assert set(branch)==options
        joint=set()
        for alt,p in branch.items():
            assert p and alt.startswith(p)
            assert pages[pg][p]-(2 if triple[1].startswith(p) else 0)==0
            joint.update(pool_for(p))
        assert joint and joint==set(q["donors"].split())
        assert int(q["alternatives"])==len(joint) and q["supply"] in joint
        assert not joint&seen
        seen.update(joint)
    return dict(base=len(base),added=len(budget),other_candidates=len(pool-base),interiors=n,
             blocked_before=len(tasks),blocked_after=0,independent_requirements=len(proof),
             distinct_donors_in_proof=len(seen),attained_lower_bound=len(budget)==len(proof))


if __name__=="__main__":
    p=Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"resultats/07-exact/certificate.csv"
    print(json.dumps(check(p),indent=2))
