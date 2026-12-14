"""Supplementary calibration, including within-line boundaries only."""
from recover import *
from bench106 import generator
import random


def direct(w,words):
    d=[0]+[999]*(len(w))
    for j in range(1,len(w)+1):
        d[j]=min([d[i]+int(i>0) for i in range(j) if w[i:j] in words]+[999])
    return d[-1]


def controls():
    rng=random.Random(106120)
    choices=list(itertools.product(['a','b','aa','ab','ba','bb'],repeat=3))
    pools=list(itertools.combinations([s+w for s in 'UPS' for w in ['a','b','aa','ab','ba','bb']],3))
    tested=verified=0
    for i in range(21):
        bank={'a':1}
        for j in range(5):
            w=''.join(rng.choices('ab',k=rng.randrange(2,8)))
            bank[w]=rng.randrange(1,5)
        if i==0:
            bank={'aaaaaaaa':1}
        for mode,keys in [('fixed',choices),('free',pools)]:
            optimum=999
            for key in keys:
                t=dict(zip('UPS',[[x] for x in key])) if mode=='fixed' else {
                   k:[x[1:] for x in key if x[0]==k] for k in 'UPS'}
                words=set(t['U'])|{p+s for p in t['P'] for s in t['S']}
                result=0
                for w,n in bank.items():
                    real=direct(w,words)
                    d=cheapest(w,n,t)[0]
                    assert d==(real*n if real<999 else None)
                    verified+=1
                    result+=real*n
                optimum=min(optimum,result)
            # Exhaustive only on dictionaries with strings DOWN TO
            # length 1 and UP TO length 2. Dropping that cap is more
            # permissive, hence the toll bound must be <= optimum here too.
            cert,meas=search(bank,mode,1)
            assert 0<=meas[mode] and (optimum>=999 or meas[mode]<=optimum)
            if i==0 and mode=='fixed':
                assert optimum==1
            tested+=1
    assert cheapest('abcdef',1,{'U':set('abcdef'),'P':set(),'S':set()})[0]==5
    # All substrings of words of length <= 2 are covered by the enumeration.
    # Include empty roles by monotonicity. At budget 1 adding unused entries
    # can never hurt. Budget 0 has no feasible nonempty reading.
    exact=0
    for i in range(20):
        candidates=['a','b','aa','ab','ba','bb']
        bank={w:rng.randint(1,5) for w in rng.sample(candidates,1+i%6)}
        for mode,keys in [('fixed',choices),('free',pools)]:
            optimum=999
            for key in keys:
                t=dict(zip('UPS',[[x] for x in key])) if mode=='fixed' else {
                    k:[x[1:] for x in key if x[0]==k] for k in 'UPS'}
                words=set(t['U'])|{p+s for p in t['P'] for s in t['S']}
                result=sum(n*direct(w,words) for w,n in bank.items())
                optimum=min(optimum,result)
            cert,meas=search(bank,mode,1)
            assert 0<=meas[mode] and (optimum>=999 or meas[mode]<=optimum)
            exact+=int(optimum<999)
    ci,key=generator()
    table=dict(zip('UPS',key))
    import bench106 as b
    records=[]
    for name,mode in [('latVUC_vpl','random'),('ita1885_vpl','cv')]:
        ci.RESPACING_MODE=mode
        plain=b.secrets(name,ci)[0]
        seed=106730+len(records)
        random.seed(seed)
        rnd=random.Random(seed+555)
        lines=[]
        for j in range(26):
            row=plain[5000+90*j:5090+90*j]
            lines.append(ci.encrypt_naibbe(row,ci.naibbe_tables,ci.placeholder_to_glyph,use_78=False))
        assert len(lines)==26
        full=sum(lines,[])
        assert describe(Counter(full),table,'fixed')[0]['blanks']==0
        for rate in [0.,.03,.25]:
            given=[]
            removed=0
            for line in lines:
                a=[line[0]]
                for x in line[1:]:
                    if rnd.random()<rate:
                        a[-1]+=x
                        removed+=1
                    else:
                        a.append(x)
                given.extend(a)
            bank=Counter(given)
            actual=describe(bank,table,'fixed')[0]['blanks']
            assert actual<=removed
            obs=dict(name=name,mode=mode,seed=seed,original=len(full),rate=rate,
                     removed=removed,known_optimum=actual,sha256=sha(' '.join(given).encode()))
            for regime in ['fixed','free']:
                cert,meas=search(bank,regime)
                assert meas[regime]<=actual
                obs[regime]=meas[regime]
            records.append(obs)
            print(name,rate,removed,actual,obs['fixed'],obs['free'],flush=True)
    dump(SPL/'controls.json',dict(qualified=True,restrictions=tested,shortest_checks=verified,
                                  exhaustive=40,feasible=exact,trials=records))


if __name__=='__main__':
    controls()
