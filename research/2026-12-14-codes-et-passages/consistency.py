"""A stable but arbitrarily homophonous code must survive arc consistency."""
from line_check import *
TEN=OUT/'10-accord'


def requirements(lines):
    counts=need(lines.values())
    groups=Counter(y for v in lines.values() for y in set(v))
    return counts,groups


def filter_starts(seq,lines,must=None):
    costs,groups=requirements(lines)
    patterns={d for c in costs.values() if len(c)>1 for d in c}
    catalogs={}
    X=np.asarray(seq)
    freq=np.bincount(X)
    for d in patterns-{()}:
        catalogs[d]=np.bincount(X[where(X,d)],minlength=len(freq))
    rarity=freq[X]
    first={}
    stages=[]
    seen=0
    # Computing all pairs can be expensive. Dropping lines with large
    # domains is conservative, and those lines still count for frequency.
    for k,line in lines.items():
        length,pairs=layout(line)
        m=len(X)-length+1
        assert m>0
        if not pairs and len(X)>10000 and not any(len(costs[x])>2 for x in line):
            continue
        poss=np.ones(m,dtype=bool)
        for i,j in pairs:
            poss&=X[i:i+m]==X[j:j+m]
        raw=int(poss.sum())
        for i,x in enumerate(line):
            poss&=rarity[i:i+m]>=costs[x][()]
        abundant=int(poss.sum())
        for i,x in enumerate(line):
            for d,v in costs[x].items():
                if d:
                    poss&=catalogs[d][X[i:i+m]]>=v
        keep=np.flatnonzero(poss)
        if must is not None:
            assert must[k] in keep
        stages.append(dict(locus=k,raw=raw,frequent=abundant,joint=len(keep)))
        if len(keep)<=5000:
            first[k]=keep
        seen+=1
    fail=next((s for s in sorted(stages,key=lambda r:(r['frequent'],r['raw'],r['locus'])) if not s['joint']),None)
    if fail is not None:
        return (['local',fail['locus']],stages,[])
    traces=[]
    links=[]
    for k,q in itertools.combinations(sorted(first,key=lambda x:(len(first[x]),x)),2):
        shared=sorted(set(lines[k])&set(lines[q]))
        if not shared:
            continue
        links.extend([(k,q,shared),(q,k,shared)])
    changed=True
    while changed:
        changed=False
        for k,q,shared in links:
            # Permit overlap here. This can miss contradictions, never create one.
            def ids(tag):
                keys=[lines[tag].index(x) for x in shared]
                return list(zip(*(X[first[tag]+i] for i in keys)))
            other=set(ids(q))
            ok=np.array([x in other for x in ids(k)])
            if not ok.all():
                smaller=first[k][ok]
                traces.append([k,q,shared,len(first[k]),len(smaller)])
                first[k]=smaller
                if must is not None:
                    assert must[k] in first[k]
                if not len(smaller):
                    return (['pair',k,q],stages,traces)
                changed=True
    return ([],stages,traces)


def controls():
    rng=random.Random(1041095)
    negative={'l1':('x','x'),'l2':('x','y','x')}
    r=filter_starts([1,1,2,6,3,3,4,3,5,2,8],negative)
    # The word 3 repeats at both distances here but occurs only three times.
    assert r[0] and r[0][0]=='local'
    # Isolate contradictory readings of non-repeated neighbours.
    neg2={'a':('g','g','x'),'b':('x','h','t','h')}
    seq=[1,1,5,3,4,9,3,6,3,8,5,9]
    r=filter_starts(seq,neg2)
    assert r[0][0]=='pair'
    for j in range(1000):
        n=rng.randrange(12,300)
        size=rng.randint(1,16)
        plain=[rng.randrange(size) for _ in range(n)]
        code=[(x,rng.randrange(3)) for x in plain]
        rows=[]
        i=rng.randrange(5)
        while i<n:
            k=min(n,rng.randint(2,10)+i)
            rows.append((i,code[i:k]))
            i=k+rng.randint(0,6)
        rng.shuffle(rows)
        assert not filter_starts(plain,dict(rows),{i:i for i,l in rows})[0]
    dump(TEN/'controls.json',dict(qualified=True,synthetic=1000,negative=2))
    print('controls qualified')


def main(work):
    assert load(TEN/'controls.json')['qualified']
    bank=Bank(Path(work))
    rows=[]
    stages=[]
    traces=[]
    core=agreements()
    for old in table(HERE9/'all.csv'):
        if old['state']!='open':
            continue
        cls=old['cls']
        j,r=int(old['doc']),int(old['layout'])
        seq=bank.get(j)[r]
        lines={k:l.words for k,l in core.items() if l.cls==cls}
        ans,local,trace=filter_starts(seq,lines)
        info=dict(cls=cls,doc=j,layout=r)
        rows.append(dict(**info,decision=ans[0] if ans else 'open',
                         point=ans[1] if ans else '',old=int(old['previous_open']),
                         tested=len(local),traces=len(trace)))
        stages.extend([dict(**info,**step) for step in local])
        traces.append(dict(**info,proof=trace))
        print(cls,j,r,ans,len(local),len(trace),flush=True)
    assert len(rows)==10
    for label,data in [('coverage',rows),('starts',stages)]:
        save(TEN/(label+'.csv'),data,' '.join(data[0]))
    dump(TEN/'traces.json',traces)


if __name__=='__main__':
    if len(sys.argv)==1:
        controls()
    else:
        main(sys.argv[1])
