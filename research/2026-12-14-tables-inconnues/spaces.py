"""Exact integer checker for missing-space certificates. Standard library only."""
from tables import *
SPL=OUT/'05-espaces'


def lattice(w):
    """Node 2*i for reset, 2*i+1 for a pending prefix. The list is topologically sorted."""
    n=len(w)
    for i in range(n):
        for j in range(i+1,n+1):
            x=w[i:j]
            yield 2*i,2*j,'U'+x,int(i>0)
            if j<n:
                yield 2*i,2*j+1,'P'+x,int(i>0)
            if i:
                yield 2*i+1,2*j,'S'+x,0


def cheapest(w,cost,table=None,tolls=None):
    """A proof without an optimizer. Graph determined by the word only."""
    assert w and cost>0
    d=[None]*(2*len(w)+1)
    d[0]=0
    via={}
    edges=list(lattice(w))
    if tolls is None:
        tolls=[0]*len(edges)
    assert len(edges)==len(tolls)
    for (a,b,r,f),z in zip(edges,tolls):
        assert isinstance(z,int) and z>=0
        if d[a] is None or (table is not None and r[1:] not in table[r[0]]):
            continue
        v=d[a]+cost*f+z
        if d[b] is None or v<d[b]:
            d[b]=v
            via[b]=(a,r)
    if d[-1] is None:
        return None,[]
    v=len(d)-1
    path=[]
    while v:
        v,r=via[v]
        path.append(r)
    return d[-1],path[::-1]


def charge(bank,cert,cap=138,scale=UNIT):
    assert all(w in bank for w in cert)
    pay=Counter()
    total=0
    for w,n in bank.items():
        arr=cert.get(w)
        cost,path=cheapest(w,n*scale,tolls=arr)
        assert cost>=0
        total+=cost
        if arr is not None:
            for (_,_,r,_),x in zip(lattice(w),arr):
                pay[r]+=x
    def largest(role,k):
        return sum(sorted((n for x,n in pay.items() if x[0] in role),reverse=True)[:k])
    u,p,s=[largest(r,cap) for r in 'UPS']
    combined=largest('UPS',3*cap)
    assert u+p+s<=combined
    return dict(tolled=total,U=u,P=p,S=s,pool=combined,scale=scale,
                fixed=max(0,ceiling(total-u-p-s,scale)),free=max(0,ceiling(total-combined,scale)))


def decode_tolls(path):
    cert={}
    for row in read(path):
        w=row['word']
        assert w not in cert
        arr=[0]*len(list(lattice(w)))
        for part in row['charges'].split():
            a,b=map(int,part.split(':'))
            assert 0<=a<len(arr) and b>0 and arr[a]==0
            arr[a]=b
        cert[w]=arr
    return cert


def save_tolls(path,cert):
    save(path,({'word':w,'charges':' '.join(f'{a}:{b}' for a,b in enumerate(seq) if b)}
               for w,seq in sorted(cert.items()) if sum(seq)),'word charges')


def describe(bank,table,regime,budget=138):
    limit=max(map(len,table.values())) if regime=='fixed' else sum(map(len,table.values()))
    assert limit<=(budget if regime=='fixed' else budget*3)
    assert set(table)==set('UPS') and all(s and s.isalpha() and s.islower() for r in table.values() for s in r)
    t={k:set(v) for k,v in table.items()}
    rows=[]
    totals=Counter()
    for w,n in sorted(bank.items()):
        best,path=cheapest(w,n,t)
        assert best is not None,(w,n)
        assert ''.join(x[1:] for x in path)==w
        groups=[]
        status=False
        for x in path:
            assert len(x)>1 and x[1:] in t[x[0]]
            if status:
                assert x[0]=='S'
                groups[-1]+=x[1:]
            else:
                assert x[0] in 'UP'
                groups.append(x[1:])
            status=x[0]=='P'
        assert not status
        k=len(groups)-1
        assert k*n==best
        totals[k]+=n
        rows.append(dict(word=w,count=n,restored=' '.join(groups),steps=' '.join(path),inserted=best))
    summary=dict(totals={str(k):v for k,v in sorted(totals.items())},blanks=sum(k*v for k,v in totals.items()),
                 groups=sum(totals.values()),U=len(t['U']),P=len(t['P']),S=len(t['S']))
    return summary,rows


def validate():
    bank=cases()[0]['all-lines']
    for r in read(SPL/'bounds.csv'):
        p=SPL/r['file']
        assert sha(p.read_bytes())==r['sha256']
        recomputed=charge(bank,decode_tolls(p))
        assert all(r[k]==str(v) for k,v in recomputed.items())
        print(r['regime'],'lower',recomputed[r['regime']])
    for g in ['fixed','free']:
        d=load(SPL/(g+'-table.json'))
        report,rows=describe(bank,d['table'],g)
        assert report==d['report']
        assert read(SPL/(g+'-restored.csv'))==[{k:str(v) for k,v in r.items()} for r in rows]
        print(g,'upper',report['blanks'])


if __name__=='__main__':
    validate()
