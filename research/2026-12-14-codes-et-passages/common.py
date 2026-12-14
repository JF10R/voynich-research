"""Shared inputs for study 104. Paths may be outside the Git tree."""
from pathlib import Path
import csv,json,hashlib,re,sys,random,struct,os,itertools
from collections import defaultdict,Counter
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OLD=HERE.parent/'2026-12-12-unites-de-lecture'
PANEL=HERE.parent/'2026-12-16-repertoire'
OUT=HERE/'resultats'
SOURCE=ROOT/'voynich_20261028/data'
CUT=64
SIZE=96
rng_seed=104121400
if not __debug__:
    raise RuntimeError("Use standard Python without -O")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path,rows,keys):
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('w',encoding='utf8',newline='') as fh:
        w=csv.DictWriter(fh,keys.split(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def dump(path,data):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(data,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf8')


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def table(path):
    with path.open('r',encoding='utf8',newline='') as fh:
        return list(csv.DictReader(fh))


def anonymise(seq,null=None):
    ids={}
    return [ids.setdefault(x,len(ids)+1) if x!=null else 0 for x in seq]


def constraints(prefix):
    assert len(prefix)==CUT
    last={}
    for i,u in enumerate(prefix):
        if u:
            if u in last:
                yield last[u],i
            last[u]=i


def info(prefix):
    p=list(constraints(prefix))
    return len(p),len({prefix[j] for i,j in p})


def eligible(prefix):
    n,k=info(prefix)
    return n>=8 and k>=4


def predictable(seq):
    known=set(seq[:CUT])-{0}
    test=[x for x in seq[CUT:] if x in known]
    return len(test),len(set(test))


def equations_match(seq,ref):
    assert len(seq)==len(ref)
    key={}
    for code,y in zip(seq,ref):
        if code and key.setdefault(code,y)!=y:
            return False
    return True
