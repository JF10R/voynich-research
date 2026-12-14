"""Audit the strict joint core using intersections of ALL gaps and IVTFF source lines.
Independent implementation. Python standard library, no imports from the project.
"""
from collections import defaultdict,Counter
from pathlib import Path
from itertools import combinations
import csv,re,json,hashlib,sys
if not __debug__:
    raise RuntimeError("Run without -O")
here=Path(__file__).resolve().parent
data=here.parents[1]/'voynich_20261028/data'
out=here/'resultats/02-lignes'


def readcsv(p):
    with p.open('r',encoding='utf-8',newline='') as fh:
        return list(csv.DictReader(fh))


def stream(fn):
    raw={}
    for n,line in enumerate((data/fn).read_text(encoding='latin1').splitlines(),1):
        if not line.startswith('<f'):
            continue
        pos,_,s=line.partition('>')
        if '.' not in pos:
            page=pos[1:]
            meta={v.split('=')[0]:v.split('=')[1] for v in s.replace('>',' ').split() if v.startswith('$') and '=' in v}
            continue
        if '<@H=' in s:
            meta['$H']=s.split('<@H=')[1][0]
        if not pos.endswith('P0') or meta.get('$L') not in ('A','B'):
            continue
        loc=pos[1:].split(',')[0]
        assert loc.split('.')[0]==page
        words=re.sub(r'<@[a-zA-Z0-9_]=[a-zA-Z0-9_@]>','',s.strip()).removeprefix('<%>').removesuffix('<$>').split('.')
        if all(w and w.isascii() and w.isalpha() and w.islower() for w in words):
            assert loc not in raw
            raw[loc]=(n,words,meta.get('$H','?'),meta['$L'],meta['$Q']+meta['$B'])
    return raw


def atoms(words,code):
    if code=='words':
        return tuple(words)
    if code=='EVA':
        return tuple(''.join(words))
    parts={'ch','sh','cph','cfh','ckh','cth'}
    if code=='runs':
        parts.update(['ii','iii','ee','eee'])
    out=[]
    for word in words:
        while word:
            val=max([a for a in parts if word.startswith(a)]+[word[0]],key=len)
            out.append(val)
            word=word[len(val):]
    return tuple(out)


def exclusions(section):
    """Every gap test is a count equality, without generating pair projections."""
    intervals={}
    counts=Counter()
    for v in section.values():
        counts.update(v)
        locs=defaultdict(list)
        for j,x in enumerate(v):
            locs[x].append(j)
        for x,ll in locs.items():
            for a,b in zip(ll,ll[1:]):
                once={s for s,n in Counter(v[a+1:b]).items() if n==1}
                if x in intervals:
                    intervals[x].intersection_update(once)
                else:
                    intervals[x]=once
    excluded={u for u,vs in intervals.items()
              if all(v in intervals and u not in intervals[v] for v in vs)}
    return counts,excluded


def verify():
    a,b=stream('ZL3b-n.txt'),stream('IT2a-n.txt')
    overlap={loc for loc in a.keys() & b.keys() if a[loc][1]==b[loc][1]}
    core=readcsv(out/'concordance.csv')
    assert len(overlap)==len(core) and {r['tag'] for r in core}=={t+'#1' for t in overlap}
    for r in core:
        loc=r['tag'].split('#')[0]
        z,q=a[loc],b[loc]
        assert (z[0],q[0])==(int(r['ZL']),int(r['IT']))
        assert z[3:]==q[3:]==(r['group'],r['sheet'])
        h=z[2] if z[2]==q[2] and z[2].isdecimal() else '?'
        assert r['hand']==h
    verified=0
    groups=0
    witnesses=readcsv(out/'witnesses.csv')
    index=defaultdict(dict)
    for r in witnesses:
        d=index[r['code'],r['key'],r['domain']]
        assert r['unit'] not in d
        d[r['unit']]=r
    for row in readcsv(out/'totals.csv'):
        if row['edition']!='same':
            continue
        c,k=row['code'],row['key']
        blocks=defaultdict(dict)
        for r in core:
            loc=r['tag'].split('#')[0]
            domain={'page':loc.partition('.')[0],'cls':r['group'],'hand':r['hand'],'sheet':r['sheet']}[k]
            if domain=='?':
                continue
            blocks[domain][r['tag']]=atoms(a[loc][1],c)
        assert len(blocks)==int(row['domains'])
        length=blocked=types=cases=0
        for d,records in blocks.items():
            groups+=1
            counts,excluded=exclusions(records)
            length+=sum(counts.values())
            types+=len(counts)
            blocked+=sum(counts[u] for u in excluded)
            cases+=len(excluded)
            w=index[c,k,d]
            assert set(w)==excluded
            for x in w:
                p=w[x]
                v=records[p['first']]
                l,r=int(p['left'])-1,int(p['right'])-1
                assert v[l]==v[r]==x and l<r and x not in v[l+1:r]
                assert counts[x]==int(p['count'])
                forbidden={u for u,n in Counter(v[l+1:r]).items() if n==1}
                other=json.loads(p['failures'])
                assert {u for u,_ in other}==forbidden and len(other)==len(forbidden)
                for u,ref in other:
                    filtered=[t for t in records[ref] if t in {x,u}]
                    assert any(i==j for i,j in zip(filtered,filtered[1:]))
                verified+=1
        assert (length,blocked,types,cases)==tuple(int(row[n]) for n in
                                                ('positions','excluded','types','forced'))
    assert verified==len(witnesses)
    pairs=0
    for row in readcsv(out/'pairs.csv'):
        if row['edition']!='same':
            continue
        outliers=total=0
        for t in overlap:
            if a[t][3]!=row['domain']:
                continue
            seq=atoms(a[t][1],row['code'])
            pos=[i for i,u in enumerate(seq) if u==row['a'] or u==row['b']]
            d=sum(seq[s]==seq[j] for s,j in zip(pos,pos[1:]))
            outliers+=int(d>0)
            total+=d
        assert (outliers,total,(total+1)//2)==tuple(int(row[n]) for n in
                                                    ('broken','defects','minimum_edits'))
        pairs+=1
    print('Source-concordant lines',len(core),'domains',groups,'verified certificates',verified,
          'fixed-pair rows',pairs)


if __name__=='__main__':
    verify()
