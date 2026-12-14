"""Independent pass on word capacities, using all groups on each complete line."""
from line_check import *
ELEVEN=OUT/'11-capacite'


def distribute(seq,lines):
    # A line may start at any position satisfying the full equality pattern.
    # Also keep exact offsets of groups for later occurrence checks.
    # f(v) is counted from distinct positions of each graphy.
    req=need(lines.values())
    catalogs={}
    for d in {pat for z in req.values() for pat in z}:
        available=Counter()
        for i in range(len(seq)-(d[-1] if d else 0)):
            if all(seq[i+t]==seq[i] for t in d):
                available[seq[i]]+=1
        catalogs[d]=available
    possible={v:{x for x in catalogs[()] if all(catalogs[d][x]>=m for d,m in c.items())}
              for v,c in req.items() if len(c)>1 or c[()]>=2}
    candidates={}
    for loc,line in lines.items():
        nearby=layout(line)[1]
        # Positions, unordered between lines, never reused in a true placement.
        found=[]
        for i in range(len(seq)-len(line)+1):
            if all(seq[i+a]==seq[i+b] for a,b in nearby) and all(
                    v not in possible or seq[i+j] in possible[v] for j,v in enumerate(line)):
                found.append(i)
        candidates[loc]=np.array(found,dtype='i4')
    changed=True
    roundno=0
    logs=[]
    ar=np.asarray(seq)
    while changed:
        changed=False
        for k in sorted(lines,key=lambda w:(len(candidates[w]),w)):
            line=lines[k]
            old=candidates[k]
            vis=np.ones(len(old),dtype=bool)
            for j,v in enumerate(line):
                if v in possible and len(possible[v])<len(catalogs[()]):
                    vis&=np.isin(ar[old+j],list(possible[v]))
            new=old[vis]
            candidates[k]=new
            if len(new)<len(old):
                changed=True
            if len(new)==0:
                return req,possible,candidates,logs,('empty',k)
            for j,v in enumerate(line):
                if v not in possible:
                    continue
                hit=set(ar[new+j].tolist())
                if possible[v]-hit:
                    logs.append((roundno,k,v,len(possible[v]),len(hit)))
                    possible[v]&=hit
                    changed=True
        roundno+=1
    return req,possible,candidates,logs,None


def contradictions(req,possible,counts):
    # Use the candidate sets themselves, their unions in increasing
    # cardinality, and every pair of sets. This need not be exhaustive.
    data=sorted({tuple(sorted(v)) for v in possible.values()},key=lambda x:(len(x),x))
    keys=[set(z) for z in data]
    covers=set(data)
    joint=set()
    for z in keys:
        joint|=z
        covers.add(tuple(sorted(joint)))
    if len(keys)<500:
        for a,b in itertools.combinations(keys,2):
            if len(a)+len(b)<100:
                covers.add(tuple(sorted(a|b)))
    failed=[]
    for z in sorted(covers,key=lambda x:(len(x),x)):
        bag=set(z)
        capacity=sum(counts[x] for x in z)
        occupants=sorted(w for w,a in possible.items() if a<=bag)
        total=sum(req[w][()] for w in occupants)
        if total>capacity:
            failed.append((z,occupants,total,capacity))
    return failed


def occupied(lines,candidates):
    # For sets of rows requiring intervals inside the same short window,
    # total number of distinct positions in these rows <= window length.
    windows=sorted({(int(min(v)),int(max(v))+len(lines[k])) for k,v in candidates.items() if len(v)})
    report=[]
    for lo,hi in windows:
        required=sorted(k for k,c in candidates.items() if min(c)>=lo and max(c)+len(lines[k])<=hi)
        K=sum(len(lines[k]) for k in required)
        if K>hi-lo:
            report.append((lo,hi,K,required))
    return report


def calibration():
    rng=random.Random(1041100)
    false={'x':Counter({():4}),'y':Counter({():3}),'z':Counter({():2})}
    assert contradictions(false,{'x':{0},'y':{0},'z':{1}},Counter({0:6,1:15}))==[((0,),['x','y'],7,6)]
    assert occupied({'a':[1,3],'b':[1,3]},{'a':[0,1],'b':[1]})==[(0,3,4,['a','b'])]
    kept=0
    for i in range(300):
        n=rng.randrange(18,175)
        seq=[rng.randrange(8) for _ in range(n)]
        code=[(x,rng.randrange(4)) for x in seq]
        at={}
        start=rng.randrange(4)
        while start<n:
            at[start]=code[start:start+rng.randint(1,10)]
            start+=len(at[start])+rng.randrange(6)
        req,possible,candidates,_,bad=distribute(seq,at)
        assert bad is None
        assert not contradictions(req,possible,Counter(seq))
        assert not occupied(at,candidates)
        assert all(s in v for s,v in candidates.items()) and all(w[0] in box for w,box in possible.items())
        kept+=len(at)
    dump(ELEVEN/'checks.json',dict(qualified=True,examples=300,lines=kept,negative=2))
    print(kept)


def words(bank,j,r):
    letter,x,y,n,m=bank.get(j)
    seq,lengths=[(x,n),(y,m)][r-1]
    a=bytes(letter).decode()
    result=[]
    offset=0
    for k in lengths.tolist():
        result.append(a[offset:offset+k])
        offset+=k
    key=['standard_sha256','second_sha256'][r-1]
    assert digest(' '.join(result).encode())==bank.register[j][key]
    assert offset==len(a)
    return result


def main(work):
    assert load(ELEVEN/'checks.json')['qualified']
    book=Bank(Path(work))
    rows=[]
    stats=[]
    outputs=[]
    cases=table(OUT/'10-accord/coverage.csv')
    assert {(r['doc'],r['layout'],r['cls']) for r in cases if r['decision']=='open'}=={
          ('2157','1','A'),('2157','2','A')}
    lines={k:l.words for k,l in agreements().items() if l.cls=='A'}
    for i in [1,2]:
        s=words(book,2157,i)
        freq=Counter(s)
        req,possible,candidates,log,err=distribute(s,lines)
        problems=contradictions(req,possible,freq)
        tight=occupied(lines,candidates) if not err else []
        res=dict(layout=i,error=err,capacities=len(problems),overlap=len(tight),
                 smallest=problems[0] if problems else None,
                 window=min(tight,key=lambda x:x[1]-x[0]) if tight else None)
        print(i,res['error'],len(problems),len(tight),str(res['smallest'])[:170],str(res['window'])[:150])
        outputs.append(res)
        for x,box in sorted(possible.items()):
            if len(box)>100:
                continue
            rows.append(dict(layout=i,word=x,count=req[x][()],choices=len(box),candidates=' '.join(
                   v+'/'+str(freq[v]) for v in sorted(box))))
        for k,b in sorted(candidates.items()):
            stats.append(dict(layout=i,loc=k,width=len(lines[k]),spots=len(b),
                    starts=' '.join(map(str,b)) if len(b)<150 else ''))
    save(ELEVEN/'candidates.csv',rows,' '.join(rows[0]))
    save(ELEVEN/'locations.csv',stats,' '.join(stats[0]))
    dump(ELEVEN/'result.json',outputs)


if __name__=='__main__':
    if len(sys.argv)==1:
        calibration()
    else:
        main(sys.argv[1])
