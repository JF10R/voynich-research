"""Exhaustive scan with fixed registration and explicit missing-data policy."""
from borders import *
from typing import NamedTuple

DATA=ROOT/'voynich_20261028/data'
STARS=DIR.parent/'2026-12-14-deux-voix/resultats/02-liens/stars.csv'
PINS={'ZL3b':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
      'IT2a':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'}
DEST=OUT/'03-bords'


class Line(NamedTuple):
    page:str
    num:int
    rel:str
    kind:str
    raw:str
    index:int

    @property
    def loc(self):
        return f'{self.page}.{self.num}'


def records(ed):
    f=DATA/(ed+'-n.txt')
    assert sha(f)==PINS[ed]
    lookup={}
    for i,s in enumerate(f.read_text(encoding='latin1').splitlines(),1):
        m=re.fullmatch(r'<(f\w+)\.(\d+),(.)(\w\w)>\s*(.*)',s)
        if m:
            p,k,r,c,w=m.groups()
            a=Line(p,int(k),r,c,w,i)
            assert (p,int(k)) not in lookup
            lookup[p,int(k)]=a
        else:
            assert not re.match(r'<f.*,.P.>',s)
    return lookup


def lines(lookup,ed,material,joins):
    blocks=[]
    for (p,i),a in lookup.items():
        if a.kind not in (('P0','Pr','Pc','Pt') if material else ('P0',)):
            continue
        start=a
        if material and a.rel=='=':
            prev=lookup.get((p,i-1))
            if prev is None:
                assert a.loc=='f11v.6' and ed=='IT2a'
                desc='missing previous'
            elif a.kind=='Pt':
                assert prev.kind=='P0' and prev==blocks[-1][-1][1]
                desc='tail joined to P0'
            else:
                assert a.kind=='P0' and prev.kind=='L0'
                desc='label joined to P0'
                start=prev
            joins.append(dict(ed=ed,current=a.loc,source=a.index,prior=prev.loc if prev else '',
                              prior_index=prev.index if prev else '',decision=desc))
            if a.kind=='Pt':
                blocks[-1][-1]=(blocks[-1][-1][0],a)
                continue
        if not blocks or blocks[-1][-1][1].page!=p or blocks[-1][-1][1].num+1!=start.num:
            blocks.append([])
        blocks[-1].append((start,a))
    if material:
        assert sum(j['ed']==ed for j in joins)==46
    assert sum(map(len,blocks))==3885-(ed=='IT2a')+29*material
    return blocks


def stars(lookup,ed,entry):
    assert sha(STARS)=='034440e633d3ddc66942a5b247deda4891b727c08f5c65e1cc993a4b77ae4837'
    table=read(STARS)
    starts=[]
    for r in table:
        p,i=r['locus'].split('.')
        a=lookup[p,int(i)]
        assert a.page==r['page'] and a.index==int(r[ed[:2]+'_source'])
        assert a.kind==r[ed[:2]+'_family'] and a.kind in ['P0','Pr','Pc']
        if starts:
            assert starts[-1].index<a.index
        starts.append(a)
    assert len(starts)==323
    spans=[[],[]]
    bypage=defaultdict(list)
    for r in lookup.values():
        if r.kind in ['P0','Pr','Pc']:
            bypage[r.page].append(r)
    for j,a in enumerate(starts):
        limit=starts[j+1].index if j+1<len(starts) else 10**6
        end=max((r for r in bypage[a.page] if a.index<=r.index<limit),key=lambda r:r.index) if entry else a
        num=int(a.page[1:-1])
        assert (103<=num<=108 or 111<=num<=116)
        spans[int(num>=111)].append((a,end))
    assert spans[0][-1][0].page=='f108v' and spans[1][0][0].page=='f111r'
    return spans


def conflict(a,b):
    for j,(x,y) in enumerate(zip(a,b)):
        if '?' in (x,y):
            continue
        for i in range(j):
            if '?' not in (a[i],b[i]) and ((a[i]==x)!=(b[i]==y)):
                return str(i+1)+'-'+str(j+1)
    return ''


def run():
    assert json.loads((OUT/'01-etalon/gate.json').read_text())['gate']
    d=json.loads((OUT/'02-depart/summary.json').read_text())
    assert d['feasible']==d['n']==200 and d['blank_admitted']<2
    letters=len(set(json.loads((OUT/'01-etalon/edges.json').read_text())['aldhelm_left']))
    assert letters==15
    joins=[]
    tally=[]
    saved=[]
    pairs=[]
    abc=[]
    extrema=[]
    for ed in PINS:
        z=records(ed)
        schemes={'P0':lines(z,ed,False,joins),'material':lines(z,ed,True,joins),
                 'star_row':stars(z,ed,False),'star_entry':stars(z,ed,True)}
        for mode,scheme in itertools.product(('mark','char'),schemes):
            params=dict(ed=ed,mode=mode,scheme=scheme)
            s=schemes[scheme]
            marks=[]
            spectra=[]
            tests=[]
            record={}
            for idx,block in enumerate(s,1):
                col=[]
                for k,(a,b) in enumerate(block,1):
                    x=edge(a.raw,mode)[0]
                    y=edge(b.raw,mode)[1]
                    col.append((x,y))
                    marks.append(dict(**params,span=idx,pos=k,start=a.loc,stop=b.loc,
                                      from_line=a.index,to_line=b.index,left=x,right=y))
                for k in range(len(col)-ALPHA+1):
                    u,v=zip(*col[k:k+ALPHA])
                    spectra.append(dict(**params,span=idx,pos=k+1,start=block[k][0].loc,
                        stop=block[k+ALPHA-1][1].loc,left=distinct(u),right=distinct(v),
                        masked_left=u.count('?'),masked_right=v.count('?')))
                for k in range(len(col)-N+1):
                    u,v=zip(*col[k:k+N])
                    for orient,w in [('down',v),('up',v[::-1])]:
                        stats,classes=evaluate(u,w)
                        clash=conflict(u,w)
                        assert bool(clash)!=stats['possible']
                        row=dict(**params,span=idx,pos=k+1,start=block[k][0].loc,
                                 stop=block[k+N-1][1].loc,direction=orient,**stats,clash=clash)
                        tests.append(row)
                        if orient not in record or record[orient][0]['free']<row['free']:
                            record[orient]=(row,[])
                        if record[orient][0]['free']==row['free']:
                            record[orient][1].append((u,w,classes,row))
            saved.extend(marks)
            pairs.extend(tests)
            abc.extend(spectra)
            for orient,(_,winners) in record.items():
                for u,w,classes,row in winners:
                    assert replay(u,w)==classes
                    extrema.append(dict(**row,left=' '.join(u),right=' '.join(w),
                                        labels=' '.join(str(i+1) for i in classes)))
            tally.append(dict(**params,rows=len(marks),spans=len(s),
               masked_left=sum(m['left']=='?' for m in marks),masked_right=sum(m['right']=='?' for m in marks),
               n23=len(spectra),distinct_left=max(r['left'] for r in spectra),distinct_right=max(r['right'] for r in spectra),
               full_left=sum(r['left']==23 for r in spectra),full_right=sum(r['right']==23 for r in spectra),
               n36=len(tests)//2,tries=len(tests),
               **{col:sum(r[col] for r in tests) for col in ('first_ok','possible','announced','judged','correct','accepted')},
               free_down=record['down'][0]['free'],free_up=record['up'][0]['free'],
               as_rich=sum(r['free']>=letters for r in tests)))
    for k,z in [('joined',joins),('register',saved),('windows',pairs),('alphabet',abc),
                ('richest',extrema),('summary',tally)]:
        write(DEST/(k+'.csv'),z)
    print((DEST/'summary.csv').read_text())


if __name__=='__main__':
    run()
