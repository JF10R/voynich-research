"""Positive controls, exact-tail calibration and a transcription counterexample."""
from margin import *
from optimize106 import optimize
DST=OUT/'01-temoins'


def exact():
    count=checked=loose=0
    rng=random.Random(4710813)
    for n in range(1,12):
        for h in range(n+1):
            for k in range(n+1):
                seen=Counter()
                for kept in itertools.combinations(range(n),n-k):
                    v=sum(x<h for x in kept)
                    seen[v]+=1
                    checked+=1
                total=sum(seen.values())
                assert total==math.comb(n,k)
                relaxed=[]
                for v,t in seen.items():
                    a=Fraction(sum(f for x,f in seen.items() if x>=v),total)
                    assert a==tail(h,v,n-k,k)
                    # Upper bound H with fictitious internal transitions.
                    # Reduce certainty after seeing the deletions, increase U,
                    # weaken the lower bound. Each change is adverse to rejection.
                    for H in range(h,h+3):
                        for V in {v,max(0,v-1)}:
                            for U in range(n-k,n-k+3):
                                for K in {k,max(0,k-1)}:
                                    b=tail(H,V,U,K)
                                    assert b>=a
                                    assert not not_low(H,V,U,K) or b>THRESHOLD
                                    loose+=1
                    relaxed.append((a,t))
                    count+=1
                for p in [THRESHOLD,Fraction(1,20),Fraction(1,4),Fraction(1,2)]:
                    assert Fraction(sum(t for f,t in relaxed if f<=p),total)<=p
    return dict(removals=checked,tails=count,weakened=loose)


def inputs(seed):
    gen=random.Random(seed)
    z=[]
    for i in range(300):
        a=[]
        for j in range(24):
            if gen.random()<.5:
                a.append(gen.choice('abcdef'))
            else:
                a.append(gen.choice('ghijkl')+gen.choice('mnopqr'))
        z.append((a,[gen.random() for _ in range(len(a)-1)]))
    return z


def encode(lines,kind):
    rows=[]
    drop=0
    for given,draws in lines:
        chars=''.join(given)
        true=set(list(itertools.accumulate(map(len,given)))[:-1])
        if kind=='clean':
            keep=true.copy()
        else:
            keep={i for i,z in zip(sorted(true),draws) if z>=.15 or (kind=='protected' and chars[i]=='a')}
        drop+=len(true-keep)
        if kind=='added':
            assert not any(chars[j]=='m' for j in true)
            keep.update(j for j in range(1,len(chars)) if chars[j]=='m')
        rows.append((chars,keep,keep))
        # unique reading known to the control. Spot all lost boundaries.
        actual=[]
        k=0
        while k<len(chars):
            w=chars[k:k+1] if chars[k] in 'abcdef' else chars[k:k+2]
            actual.append(w)
            k+=len(w)
        assert actual==given
    return rows,drop


def measure(seed,kind,lines):
    rows,drop=encode(lines,kind)
    H,V,U,known=inventory(rows)
    proof,res,_=optimize(known,'outside_tokens',6)
    k=check(known,proof,6)['outside_tokens']
    key='*m' if kind=='added' else '*a'
    t=tail(H[key],V[key],U,k)
    if kind!='added':
        assert k<=drop and U+drop==6900
    return dict(seed=seed,case=kind,sha256=sha('\n'.join(' '.join(a) for a,u in lines).encode()),
                removed=drop,required=k,key=key,H=H[key],V=V[key],U=U,upper=prob(t),reject=int(t<=THRESHOLD))


def main():
    stats=exact()
    print(stats,flush=True)
    rows=[]
    for seed in range(108240,108340):
        supplied=inputs(seed)
        for mode in ['protected','fair']+(['clean','added'] if seed==108240 else []):
            row=measure(seed,mode,supplied)
            rows.append(row)
            if seed==108240:
                print(mode,row['removed'],row['required'],row['upper'],row['reject'],flush=True)
    alerts=Counter(r['case'] for r in rows if r['reject'])
    assert alerts['protected']>=90 and alerts['fair']<=5
    assert not alerts['clean'] and alerts['added']==1
    save(DST/'positive.csv',rows,' '.join(rows[0]))
    dump(DST/'checks.json',dict(qualified=True,threshold=str(THRESHOLD),tests=TESTS,
             exact=stats,rejections={k:alerts[k] for k in ('clean','fair','added','protected')}))
    print(alerts)


if __name__=='__main__':
    main()
