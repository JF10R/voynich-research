"""Search unordered pairs of properties on four cyclically ordered sectors."""
from pathlib import Path
from collections import defaultdict,Counter
from itertools import product,permutations,combinations
from typing import NamedTuple
import csv,hashlib,html,json,os,random,re

if not __debug__:
    raise RuntimeError("Enable assertions")
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=HERE/'resultats'
SEED=1161412
COMPASS='NESW'
MODES=('same','agreement')


def write(file,rows):
    file.parent.mkdir(parents=True,exist_ok=True)
    with file.open('w',encoding='utf8',newline='') as fh:
        out=csv.DictWriter(fh,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def dump(file,data):
    file.parent.mkdir(parents=True,exist_ok=True)
    file.write_text(json.dumps(data,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf8')


def checksum(path,expected):
    b=path.read_bytes()
    assert hashlib.sha256(b).hexdigest()==expected,path.name
    return b


def dyads(words,span=2):
    # An unreadable group consumes a position. Never create an equality from it.
    return {(x,y) if x<y else (y,x)
            for i,x in enumerate(words) if x
            for y in words[i+1:i+1+span] if y and x!=y}


class Arc(NamedTuple):
    left:str
    right:str
    ending:str


def arcs(pairs,mode):
    assert mode in MODES
    for a,b in sorted(pairs):
        size=0 if mode=='same' else min(2,len(a)-2,len(b)-2)
        for n in range(0,size+1):
            if n and a[-n:]!=b[-n:]:
                break
            x,y,e=(a[:-n],b[:-n],a[-n:]) if n else (a,b,'')
            yield Arc(x,y,e)
            yield Arc(y,x,e)


def index(pairs,mode):
    left=defaultdict(list)
    ends=defaultdict(list)
    for entry in arcs(pairs,mode):
        left[entry.left].append(entry)
        ends[entry.left,entry.right].append(entry)
    return dict(left),dict(ends)


def path(three,mode):
    # No argument for the missing sector. Three oriented pairs must cover four distinct roots.
    (A,_),(B,_),(C,_)=three
    for strip in B.values():
        for b in strip:
            for rev in A.get(b.left,()):
                if rev.right==b.right:
                    continue
                a=Arc(rev.right,rev.left,rev.ending)
                for c in C.get(b.right,()):
                    if c.right==a.left or c.right==b.left:
                        continue
                    if mode=='same':
                        suffix=''
                    else:
                        counts=Counter((a.ending,b.ending,c.ending))
                        if len(counts)!=2:
                            continue
                        suffix=next(e for e,count in counts.items() if count==1)
                    d=Arc(c.right,a.left,suffix)
                    yield a,b,c,d


def words(arc):
    return tuple(sorted([arc.left+arc.ending,arc.right+arc.ending]))


def rendered(arcs):
    return tuple(words(a) for a in arcs)


def finish(idx,mode):
    closing=idx[3][1]
    return {s for s in path(idx[:3],mode) if s[3] in closing.get(s[3][:2],())}


def predict(idx,mode,h):
    assert len(idx)==4
    seen=idx[h+1:]+idx[:h]
    assert len(seen)==3
    return {words(s[3]) for s in path(seen,mode)}


def evaluate(data,mode,span=2):
    pos=[dyads(block,span) for block in data]
    indices=[index(p,mode) for p in pos]
    solutions=finish(indices,mode)
    proposals=[predict(indices,mode,h) for h in range(4)]
    # Four equivalent tests of existence, each with a different sector closed last.
    for h in range(4):
        assert proposals[h]&pos[h]=={words(s[h]) for s in solutions}
    return solutions,proposals,pos


def stats(solutions,proposals,pos):
    return dict(cycles=len(solutions),distinct_bundles=len({rendered(s) for s in solutions}),
                forecasts=' '.join(str(len(q)) for q in proposals),
                unique=sum(len(q)==1 for q in proposals),
                fit=sum(len(q)==1 and bool(q&p) for q,p in zip(proposals,pos)))


def independent(data,mode):
    # Slower check for four short vocabularies. No factorization into three sectors.
    possibilities=[]
    for arr in data:
        part=[]
        for i,j in permutations(range(len(arr)),2):
            if not 1<=abs(i-j)<=2 or not (arr[i] and arr[j]) or arr[i]==arr[j]:
                continue
            for d in ([0] if mode=='same' else [0,1,2]):
                a,b=arr[i],arr[j]
                x,y=len(a)-d,len(b)-d
                if mode=='agreement' and min(x,y)<2:
                    continue
                if a[x:]==b[y:]:
                    part.append(Arc(a[:x],b[:y],a[x:]))
        possibilities.append(set(part))
    cycles=set()
    for four in product(*possibilities):
        if any(four[i-1].right!=four[i].left for i in range(4)):
            continue
        if len({q.left for q in four})!=4:
            continue
        if mode=='agreement' and sorted(Counter(q.ending for q in four).values())!=[2,2]:
            continue
        cycles.add(four)
    return cycles
