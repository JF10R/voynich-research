"""Recover independently hidden pair ranks at the observed sheet sizes."""
from pages import *
TARGET=OUT/'04-injections'


def run():
    assert load(OUT/'01-temoins/summary.json')['qualified']
    banks={ed:sub['main'] for ed,sub in collect().items()}
    # Same uniform and same simulated window for a shared locus, nested rates.
    runs=[]
    rates=[10,25,50,100]
    loci=sorted(set.union(*(set(b) for b in banks.values())))
    for seed in range(1090600,1090700):
        rng=random.Random(seed)
        alphabet=['z%02d'%v for v in range(2*LEN)]
        rng.shuffle(alphabet)
        groups=[alphabet[i:i+2] for i in range(0,2*LEN,2)]
        links=[(a,b) for x,y in itertools.combinations(groups,2) for a in x for b in y]
        assert len(links)==480
        injected={locus:(rng.random(),tuple(rng.choice(g) for g in groups)) for locus in loci}
        for ed,bank in banks.items():
            for rate in rates:
                changed={k for k in bank if injected[k][0]<rate/100}
                obs={k:(r,injected[k][1] if k in changed else x,y) for k,(r,x,y) in bank.items()}
                fits=sum(obs[k][0].part=='fit' for k in changed)
                (a,b)=vectors(obs)
                decision,learned,_=test(a,b,seed)
                truth=[learned.get((x,y),-learned.get((y,x),0.)) for x,y in links]
                good=sum(v>TOL for v in truth)
                bad=sum(v < -TOL for v in truth)
                assert not bad
                runs.append(dict(edition=ed,rate=rate,seed=seed,planted_fit=fits,planted_test=len(changed)-fits,
                                 right=good,wrong=bad,abstain=len(links)-good-bad,total=len(links),**decision))
    save(TARGET/'trials.csv',runs)
    result=[]
    for ed in banks:
        for rate in rates:
            r=[w for w in runs if w['edition']==ed and w['rate']==rate]
            assert len(r)==100
            result.append(dict(edition=ed,rate=rate,detected=sum(v['pass_order'] for v in r),
                       complete=sum(v['right']==480 for v in r),
                       right=sum(v['right'] for v in r),wrong=sum(v['wrong'] for v in r),
                       missing=sum(v['abstain'] for v in r),total=sum(v['total'] for v in r),
                       min_fit=min(v['planted_fit'] for v in r),max_fit=max(v['planted_fit'] for v in r),
                       min_test=min(v['planted_test'] for v in r),max_test=max(v['planted_test'] for v in r)))
    save(TARGET/'summary.csv',result)
    print((TARGET/'summary.csv').read_text())


if __name__=='__main__':
    run()
