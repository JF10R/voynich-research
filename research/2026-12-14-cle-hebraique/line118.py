"""All substitutions and all length-compatible word orders for the two witnesses."""
from columns118 import *
BASE=OUT/'03-ligne'


def orders(plain):
    bylen=defaultdict(list)
    for k,w in enumerate(plain):
        bylen[len(w)].append(k)
    for v in itertools.product(*(itertools.permutations(bucket) for bucket in bylen.values())):
        row=[None]*len(plain)
        for old,new in zip(bylen.values(),v):
            for a,b in zip(old,new):
                row[a]=b
        yield row


def line():
    assert load(DST/'checks.json')['gate']
    details=[]; saved=[]; conflict=[]; summary=[]; perms=[]
    for ref,n,c,p in versions():
        tags=dict(witness=ref,forms=n)
        assert list(map(len,c))==list(map(len,p))
        g=classes(c,p)
        strict=list(keys(g))
        assert set(map(as_tuple,strict))==set(map(as_tuple,backtrack(c,p,True)))
        broad=list(backtrack(c,p,False))
        for j,k in enumerate(strict,1):
            assert exact_fit(k,c,p)
            for x,y in sorted(k.items()):
                saved.append(dict(**tags,solution=j,code=x,value=y,points=f'U+{ord(y):04X}'))
        a,b=signatures(c),signatures(p)
        for sig in sorted(set(a)|set(b)):
            details.append(dict(**tags,vector=' '.join(map(str,sig)),
                        from_code=' '.join(a.get(sig,[])),to_hebrew=' '.join(b.get(sig,[])),
                        same=len(a.get(sig,[]))==len(b.get(sig,[]))))
        for i,j in itertools.combinations(range(10),2):
            xs=c[i],c[j]
            ys=p[i],p[j]
            conflict.append(dict(**tags,i=i+1,j=j+1,
               shared_cipher=sum((Counter(c[i])&Counter(c[j])).values()),
               shared_plain=sum((Counter(p[i])&Counter(p[j])).values()),
               strict=bool(classes(xs,ys)),broad=next(backtrack(xs,ys,False),None) is not None))
        cnt=good=loose=0
        for order in orders(p):
            cnt+=1
            plain=[p[j] for j in order]
            strictp=bool(classes(c,plain))
            loosep=next(backtrack(c,plain,False),None) is not None
            assert not strictp or loosep
            good+=strictp
            loose+=loosep
            if strictp or loosep:
                perms.append(dict(**tags,order=' '.join(str(j+1) for j in order),strict=strictp,broad=loosep))
        summary.append(dict(**tags,signs=len(set(''.join(c))),letters=len(set(''.join(p))),exact=len(strict),
            many_to_one=len(broad),pairs_in_conflict=sum(not d['strict'] for d in conflict[-45:]),
            permutations=cnt,feasible_orders=good,feasible_broad=loose))
    for title,items in [('summary',summary),('keys',saved),('counts',details),('pairs',conflict),('orders',perms)]:
        if items:
            write(BASE/(title+'.csv'),items)
    print(*summary,sep='\n')


if __name__=='__main__':
    line()
