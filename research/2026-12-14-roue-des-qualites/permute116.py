"""Condition on all word identities, lengths in groups and sectors. Shuffle positions."""
from sectors import *
OUTPUT3=OUT/'03-ordre'
N=999


def outcomes(blocks):
    # Distance is evaluated on the sector, with a boundary costing no extra position.
    p=[dyads(w) for w in blocks]
    totals=[]
    for model in MODES:
        idx=[index(q,model) for q in p]
        totals.append(len(finish(idx,model)))
    return totals


def run():
    gate()
    rng=random.Random(SEED+8)
    rows=[]
    hist=[]
    for ed,pg in product(PINS,BLOCKS):
        for bit,policy in [('0','join'),('1','split')]:
            if bit=='1' and not any(degree(r) for r in panels(ed,pg)):
                continue
            data=materialize(join4(ed,pg,bit))
            target=outcomes(data)
            null=[Counter() for mode in MODES]
            for _ in range(N):
                fake=[rng.sample(block,len(block)) for block in data]
                for result,tab in zip(outcomes(fake),null,strict=True):
                    tab[result]+=1
            for mode,obs,counts in zip(MODES,target,null,strict=True):
                n=sum(num for val,num in counts.items() if val>=obs)
                base=dict(edition=ed,page=pg,boundary=policy,model=mode)
                rows.append(dict(**base,observed=obs,mixed=N,at_least=n,
                    nonempty=N-counts[0],p_plus_one=(1+n)/(N+1),family20=min(1,(1+n)*20/(N+1))))
                hist.extend(dict(**base,cycles=val,count=num) for val,num in sorted(counts.items()))
    assert len(rows)==20
    write(OUTPUT3/'summary.csv',rows)
    write(OUTPUT3/'distribution.csv',hist)
    print([r for r in rows if r['observed']])


if __name__=='__main__':
    run()
