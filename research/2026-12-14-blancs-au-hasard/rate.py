"""A bound for the 3% mechanism. No sign gets special treatment here."""
from margin import *
from functools import lru_cache
LOC=OUT/'06-taux'


@lru_cache(maxsize=1000)
def chernoff(u,k):
    n=u+k
    assert min(u,k)>=0
    if 100*k<=3*n:
        return 1,1
    a,b=3*n,100*k
    c,d=97*n,100*u
    g,h=math.gcd(a,b),math.gcd(c,d)
    # convention 0**0 == 1 covers u=0.
    return (a//g)**k*(c//h)**u,(b//g)**k*(d//h)**u


def test(u,k):
    a,b=chernoff(u,k)
    return a*THRESHOLD.denominator<=b*THRESHOLD.numerator


def displayed(u,k):
    a,b=chernoff(u,k)
    # Do not underflow on the smallest bounds.
    return f'{(math.log(a)-math.log(b))/math.log(10):.7f}'


def exhaustive():
    draws=checks=0
    for n in range(1,13):
        freq=Counter()
        for v in itertools.product(range(2),repeat=n):
            k=sum(v)
            freq[k]+=3**k*97**(n-k)
            draws+=1
        den=100**n
        assert sum(freq.values())==den
        for d in range(n+1):
            p=sum(f for x,f in freq.items() if x>=d)
            for k in range(d+1):
                for u in range(n-d,n+2):
                    a,b=chernoff(u,k)
                    assert den*a>=p*b
                    checks+=1
        for x in [THRESHOLD,Fraction(1,20),Fraction(1,4)]:
            upper=sum(freq[d] for d in freq if Fraction(*chernoff(n-d,d))<=x)
            assert upper<=x*den
    return dict(outcomes=draws,bounds=checks)


def training():
    from bench108 import inputs
    from optimize106 import optimize
    checks=exhaustive()
    records=[]
    print(checks,flush=True)
    for seed in range(108910,109010):
        lines=inputs(seed)
        digest=sha('\n'.join(' '.join(ws) for ws,z in lines).encode())
        for case in ['3pct','mixed','15pct']:
            counts=Counter()
            lost=kept=0
            for ws,z in lines:
                assert all(w in 'abcdef' if len(w)==1 else
                           len(w)==2 and w[0] in 'ghijkl' and w[1] in 'mnopqr' for w in ws)
                out=[ws[0]]
                for j,(nextw,t) in enumerate(zip(ws[1:],z)):
                    rate=(.15 if case=='15pct' else .01 if case=='mixed' and j%2 else .03)
                    if t<rate:
                        lost+=1
                        out[-1]+=nextw
                    else:
                        out.append(nextw)
                        kept+=1
                assert ''.join(out)==''.join(ws)
                counts.update(out)
            cert,_,_=optimize(counts,'outside_tokens',6)
            k=check(counts,cert,6)['outside_tokens']
            assert kept+lost==6900 and k<=lost
            records.append(dict(seed=seed,sha256=digest,case=case,removed=lost,U=kept,K=k,
                                log10_bound=displayed(kept,k),reject=int(test(kept,k))))
    alerts={label:sum(r['reject'] for r in records if r['case']==label) for label in ('3pct','mixed','15pct')}
    print(alerts,flush=True)
    assert alerts['15pct']>=90 and alerts['3pct']<=5 and alerts['mixed']<=5
    save(LOC/'trials.csv',records,' '.join(records[0]))
    dump(LOC/'positive.json',dict(checks=checks,alerts=alerts,qualified=True))


def first_relaxed(u,k,delta):
    if not test(u,k):
        return 0
    def approximate(d):
        a=u+d
        b=max(k-d*delta,0)
        n=a+b
        if b*100<=3*n:
            return False
        return b*math.log(.03*n/b)+a*math.log(.97*n/a)<=math.log(float(THRESHOLD))
    left=0
    right=1
    while approximate(right):
        left,right=right,2*right
    while right-left>1:
        mid=(left+right)//2
        if approximate(mid):
            left=mid
        else:
            right=mid
    assert test(u+left,max(k-delta*left,0))
    assert not test(u+right,max(k-delta*right,0))
    return right


def main():
    from difficult import all_rows,EXT
    assert load(LOC/'positive.json')['qualified']
    specs,_,banks=all_rows()
    results=[]
    for r in read(EXT/'certificates.csv'):
        tag=r['tag']
        m=next(s for s in specs if s['tag']==tag)
        f=EXT/r['proof']
        assert sha(f.read_bytes())==r['sha256']
        k=check(banks[tag],decode(f))[r['goal']]
        assert k==int(r['K'])
        for per in [9,101]:
            u=m['possible']+per*m['gaps']
            results.append(dict(tag=tag,goal=r['goal'],lines=m['lines'],per_gap=per,U=u,K=k,
                          min_percent=f'{100*k/(u+k):.5f}',log10_bound=displayed(u,k),
                          reject=int(test(u,k)),relaxation=first_relaxed(u,k,2),
                          hidden=first_relaxed(u,k,0)))
    assert len(results)==24
    save(LOC/'rates.csv',results,' '.join(results[0]))
    print(Counter(r['reject'] for r in results))


if __name__=='__main__':
    if sys.argv[1:]==['trials']:
        training()
    else:
        assert len(sys.argv)==1
        main()
