"""Diagnostic simplification after the full results. No window or layout alignment."""
from capacity import *
TH=OUT/'13-court'


def amounts(core,g):
    freq=Counter()
    doubles=Counter()
    for line in core.values():
        if line.cls==g:
            freq.update(line.words)
            doubles.update(x for x,y in itertools.pairwise(line.words) if x==y)
    return freq,doubles


def demanded(line):
    return [(i,j) for j,y in enumerate(line) for i,x in enumerate(line[:j]) if x==y]


def first_pass(seq,line):
    size=len(seq)-len(line)+1
    if size<=0:
        return []
    starts=np.arange(size,dtype='i4')
    for i,j in demanded(line):
        starts=starts[seq[starts+i]==seq[starts+j]]
    return starts.tolist()


def maxdemand(freq,doubles,values):
    # Map observed single word to all compatible clear words jointly.
    # No lookup of word meaning is performed here.
    counts=Counter(values)
    adj=Counter(x for x,y in itertools.pairwise(values) if x==y)
    total=sum(freq[x] for x in doubles)
    can=sum(counts[x] for x in adj)
    return counts,adj,total,can


def check(core,g,seq,loc,base):
    pivot=core[loc].words
    freq,doubles=base
    starts=first_pass(seq,pivot)
    hits=[]
    if not starts:
        return (0,'shape',[],None)
    plain=seq.tolist()
    raw,adj,total,can=maxdemand(freq,doubles,plain)
    four=Counter(x for x,y in zip(plain,plain[4:]) if x==y)
    for t in starts:
        proposed=dict(zip(pivot,plain[t:t+len(pivot)]))
        objection=None
        for w,i in proposed.items():
            if raw[i]<freq[w]:
                objection=[w,'count',freq[w],raw[i]]
                break
            if adj[i]<doubles[w]:
                objection=[w,'pair',doubles[w],adj[i]]
                break
        if not objection and g=='A' and not four[proposed['or']]:
            objection=['or','distance4',1,0]
        hits.append((t,objection))
    if all(x for t,x in hits):
        return (len(starts),'line',hits,None)
    if can<total:
        return (len(starts),'capacity',hits,(total,can))
    return len(starts),'open',hits,None


def run(work):
    bank=Bank(Path(work))
    core=agreements()
    assert core['f96r.7'].words[1]==core['f96r.7'].words[5]=='or'
    rows=[]
    witnesses=[]
    summary={}
    for g,pivot in [('A','f88r.27'),('B','f108v.52')]:
        base=amounts(core,g)
        reasons=Counter()
        for doc in range(len(bank.register)):
            for r,seq in enumerate(bank.get(doc)[1:3],1):
                if not len(seq):
                    continue
                n,why,where,cost=check(core,g,seq,pivot,base)
                if why=='open' and g=='B' and not first_pass(seq,core['f75r.38'].words):
                    why='other'
                row=dict(cls=g,doc=doc,layout=r,locus=pivot)
                reasons[why]+=1
                rows.append(dict(**row,raw=n,state=why,required=cost[0] if cost else '',
                                 available=cost[1] if cost else ''))
                if n:
                    for t,fail in where:
                        x,k,a,b=fail or ('','','','')
                        witnesses.append(dict(**row,start=t,word=x,rule=k,minimum=a,found=b))
        summary[g]=dict(decisions=reasons,
            open=sorted({r['doc'] for r in rows if r['cls']==g and r['state']=='open'}))
    dump(TH/'summary.json',summary)
    save(TH/'layout.csv',rows,' '.join(rows[0]))
    save(TH/'hits.csv',witnesses,' '.join(witnesses[0]))
    print(summary)


if __name__=='__main__':
    run(sys.argv[1])
