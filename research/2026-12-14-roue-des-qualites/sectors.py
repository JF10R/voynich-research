"""Locate the eight floating blocks. Keep IVTFF locus and token numbers."""
from wheel import *
from functools import lru_cache
OUTPUT=OUT/'02-secteurs'
PINS={'ZL3b':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
      'IT2a':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
      'GC2a':'b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f'}
BLOCKS={'f85r2':[(2,6),(7,11),(12,17),(18,23)],
        'f86v3':[(1,8),(23,28),(29,36),(9,14)]}


def gate():
    with (OUT/'01-controles/summary.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==2 and {r['model'] for r in rows}==set(MODES)
    assert all(int(r['logical_gate']) and not int(r['prediction_gate']) for r in rows)


@lru_cache(None)
def panels(ed,page):
    home=ROOT/'voynich_20261028/data' if ed!='GC2a' else Path(os.environ['PLACE_91'])
    data=checksum(home/(ed+'-n.txt'),PINS[ed]).decode('latin1').splitlines()
    records={}
    for i,line in enumerate(data,1):
        m=re.fullmatch('<'+page+r'\.(\d+),.Pb>\s*(.*)',line)
        if m:
            n=int(m[1])
            k,=[j for j,(a,b) in enumerate(BLOCKS[page]) if a<=n<=b]
            if ed=='ZL3b':
                assert m[2].startswith('<!'+COMPASS[k]+'>')
            raw=re.sub(r'<![^>]*>|<[%$]>','',m[2]).strip()
            # Alternatives, unreadable groups and special codes do not split into extra words.
            raw=re.sub(r'\[[^]]+\]|\{[^}]+\}|@[0-9]+;','?',raw)
            assert not re.search('[<> ]',raw)
            assert n not in records
            records[n]=(page+'.'+str(n),i,raw)
    return tuple(tuple(records[n] for n in range(a,b+1)) for a,b in BLOCKS[page])


def degree(rows):
    return sum(t.count(',') for _,_,t in rows)


def resolve(ed,rows,bits):
    seq=[]
    iterator=iter(bits)
    for loc,line,raw in rows:
        buf=''.join(('.' if next(iterator)=='1' else '') if ch==',' else ch for ch in raw)
        for k,t in enumerate(buf.split('.'),1):
            assert t
            ok=re.fullmatch('[a-z]+' if ed!='GC2a' else '[0-9A-Za-z]+',t)
            seq.append((loc,line,k,t if ok else ''))
    assert next(iterator,None) is None
    return seq


def join4(ed,pg,bit):
    return [resolve(ed,r,bit*degree(r)) for r in panels(ed,pg)]


def materialize(sample):
    return [tuple(r[3] for r in seq) for seq in sample]


def selections(ed,pg):
    all_blocks=[]
    for rows in panels(ed,pg):
        options=[]
        for bits in product('01',repeat=degree(rows)):
            b=''.join(bits)
            raw=resolve(ed,rows,b)
            v=tuple(r[3] for r in raw)
            assert len(v)==sum(1+t.count('.') for _,_,t in rows)+b.count('1')
            options.append((b,{mode:index(dyads(v),mode) for mode in MODES}))
        all_blocks.append(options)
    return all_blocks


def cycles(ed,pg):
    options=selections(ed,pg)
    counts=[]
    matches=[]
    for x in product(*options):
        code='b'+'-'.join(a[0] for a in x)
        info=dict(edition=ed,page=pg,choices=code)
        t={}
        for mode in MODES:
            found=finish([a[1][mode] for a in x],mode)
            t[mode]=len(found)
            for sol in sorted(found):
                matches.append(dict(**info,model=mode,**describe(sol)))
        counts.append(dict(**info,**t))
    assert len(counts)==2**sum(degree(rows) for rows in panels(ed,pg))
    return counts,matches


def describe(sol):
    return dict(roots=' '.join(a.left for a in sol),endings=' '.join(a.ending or '-' for a in sol),
          **{unit:'/'.join(q) for unit,q in zip(COMPASS,rendered(sol))})


def run():
    gate()
    log=[]
    summaries=[]
    records=[]
    allcounts=[]
    hits=[]
    inventory=[]
    diagnostics=[]
    for ed,pg in product(PINS,BLOCKS):
        cnt,found=cycles(ed,pg)
        allcounts.extend(cnt)
        hits.extend(found)
        summaries.append(dict(edition=ed,page=pg,commas=sum(degree(r) for r in panels(ed,pg)),variants=len(cnt),
            **{m:sum(bool(a[m]) for a in cnt) for m in MODES},**{'max_'+m:max(a[m] for a in cnt) for m in MODES}))
        for bit,policy in [('0','join'),('1','split')]:
            if policy=='split' and len(cnt)==1:
                continue
            parts=join4(ed,pg,bit)
            v=materialize(parts)
            base=dict(edition=ed,page=pg,boundary=policy)
            for direction,block in zip(COMPASS,parts):
                for n,(loc,line,j,form) in enumerate(block,1):
                    records.append(dict(**base,sector=direction,rank=n,locus=loc,file_line=line,slot=j,form=form))
            for i in range(4):
                j=(i+1)%4
                inter=set(v[i])&set(v[j])-{''}
                inventory.append(dict(**base,sector=COMPASS[i],size=len(v[i]),obscure=v[i].count(''),
                        unique=len(set(v[i])-{''}),next=COMPASS[j],shared=len(inter),forms=' '.join(sorted(inter))))
            for mode in MODES:
                result=evaluate(v,mode)
                log.append(dict(**base,model=mode,**stats(*result)))
                row,=[c for c in cnt if set(c['choices'][1:].replace('-',''))<={bit}]
                assert len(result[0])==row[mode]
            for axes in ((0,1,2,3),(0,1,3,2),(0,2,1,3)):
                arr=[v[i] for i in axes]
                free=[index(dyads(x,len(x)),'same') for x in arr]
                s=finish(free,'same')
                diagnostics.append(dict(**base,order=''.join(COMPASS[i] for i in axes),cycles=len(s),
                                first=' '.join(q.left for q in min(s)) if s else ''))
    write(OUTPUT/'groups.csv',records)
    write(OUTPUT/'overlap.csv',inventory)
    write(OUTPUT/'summary.csv',summaries)
    write(OUTPUT/'panels.csv',log)
    write(OUTPUT/'variants.csv',allcounts)
    dump(OUTPUT/'hits.json',hits)
    write(OUTPUT/'unrestricted.csv',diagnostics)
    print(summaries,'solutions',len(hits))


if __name__=='__main__':
    run()
