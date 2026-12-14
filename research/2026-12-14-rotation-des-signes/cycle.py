"""Tests on anonymised streams. A run consists of consecutive lines on one panel."""
from collections import defaultdict,Counter
from itertools import combinations
from pathlib import Path
import csv, json, hashlib, sys

if not __debug__:
    raise RuntimeError("Use standard Python without -O")
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
RESULT=HERE/'resultats'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def dump(path,obj):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf8')


def save(path,rows,columns):
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('w',encoding='utf8',newline='') as fd:
        w=csv.DictWriter(fd,fieldnames=columns.split(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def pair_data(runs):
    """Index of the positions in each run. Lines keep original vertical order."""
    hits=defaultdict(list)
    panels={}
    for j,(panel,lines) in enumerate(runs):
        panels[j]=panel
        for i,row in enumerate(lines):
            for k,s in enumerate(row):
                hits[s].append((j,i,k,s))
    return hits,panels


def discovery(runs,targets=None,detail=False):
    hits,panels=pair_data(runs)
    pool=sorted(s for s,h in hits.items() if len(h)>=20)
    candidates={}
    audit=Counter()
    if targets is None:
        targets=combinations(pool,2)
    for a,b in targets:
        audit['tested']+=1
        if min(len(hits[a]),len(hits[b]))<20:
            audit['rare']+=1
            if detail:
                candidates[(a,b)]={'status':'rare','na':len(hits[a]),'nb':len(hits[b])}
            continue
        before=None
        inside=jumps=ab=ba=defects=jump_defects=0
        links=set()
        for j,i,k,s in sorted(hits[a]+hits[b]):
            if before is not None and before[0]==j:
                if s==before[-1]:
                    defects+=1
                    if not detail:
                        break
                if i==before[1]:
                    inside+=1
                else:
                    links.add(panels[j])
                    jumps+=1
                    ab+=int(before[-1]==a and s==b)
                    ba+=int(before[-1]==b and s==a)
                    jump_defects+=int(s==before[-1])
            before=(j,i,k,s)
        if defects: state='break'
        elif inside<8: state='within'
        elif jumps<10 or min(ab,ba)<3 or len(links)<3: state='boundaries'
        else: state='pass'
        audit[state]+=1
        if state=='pass' or detail:
            candidates[a,b]=dict(status=state,na=len(hits[a]),nb=len(hits[b]),
                                  inside=inside,jumps=jumps,ab=ab,ba=ba,panels=len(links),
                                  defects=defects,wrong_jumps=jump_defects)
    return candidates,dict(audit)


def oneline(seq,a,b):
    last=None
    defects=0
    for s in seq:
        if s in (a,b):
            defects+=int(s==last)
            last=s
    return defects


def singletons(records,cert=False):
    """records = list of (unique record ID, sequence). Each record restarts freely.
    If the first repeated x brackets a gap with no possible y, x is excluded.
    Candidates from that gap are checked in both directions on every record.
    """
    starters={}
    touch=defaultdict(list)
    counts=Counter()
    for ix,(_,seq) in enumerate(records):
        counts.update(seq)
        latest={}
        for k,x in enumerate(seq):
            if x not in latest:
                touch[x].append(ix)
            elif x not in starters:
                starters[x]=ix,latest[x],k
            latest[x]=k
    forced=set()
    rows=[]
    for x,(ix,l,r) in sorted(starters.items()):
        id1,seq=records[ix]
        options=sorted(y for y,n in Counter(seq[l+1:r]).items() if n==1)
        against=[]
        for y in options:
            for j in sorted(set(touch[x]).union(touch[y])):
                id2,other=records[j]
                if oneline(other,x,y):
                    against.append([y,id2])
                    break
            else:
                break
        else:
            forced.add(x)
            if cert:
                rows.append(dict(unit=x,count=counts[x],first=id1,left=l+1,right=r+1,
                                 failures=json.dumps(against,separators=(',',':'))))
    return forced,counts,rows,set(starters)
