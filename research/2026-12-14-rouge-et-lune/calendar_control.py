"""History, conditional enumeration and held-out recovery. Run before report.py."""
from inputs import *
from itertools import combinations
LOC=OUT/'04-temoins'
N=19
ALL=(1<<N)-1


def encode(x):
    return sum(1<<(i-1) for i in x)


def decode(m):
    return tuple(i+1 for i in range(N) if (m>>i)&1)


def leap(d,t):
    return encode(i+1 for i in range(N) if 1+(d*i+t)%N in LUNAR)


def fair(r):
    # Add seven tokens per position and mark when reaching nineteen.
    return encode(i+1 for i in range(N) if ((i+1)*7+r)//N>(i*7+r)//N)


def gaps(x):
    return tuple(b-a for a,b in zip(x,x[1:]+(x[0]+N,)))


def least(a,family):
    return min((a^b).bit_count() for b in family)


def show(a):
    return ' '.join(map(str,decode(a)))


def history():
    rows=read(HERE/'denys.csv')
    assert [int(r['ce']) for r in rows]==list(range(532,571))
    runs=[]
    for y in range(532,570):
        i=y-532
        s,t=rows[i:i+2]
        e,h=int(s['epact']),int(t['epact'])
        assert e==y%N*11%30
        assert int(s['lunar_cycle'])==(y-3)%N+1
        def idx(r):
            m,d=map(int,r['paschal_xiv'].split('-'))
            assert m==3 and d>=21 or m==4 and d<=18
            return 31*(m-3)+d
        delta=365+int((y+1)%4==0)+idx(t)-idx(s)
        assert 353<=delta<=355 or 383<=delta<=385
        runs.append(dict(ce=y,rank=y%N+1,traditional_cycle=int(s['lunar_cycle']),epact=e,
                         lunar_xiv=s['paschal_xiv'],days=delta,epact_wrap=int(h<e),
                         long_departure=int(delta>370),arrival=(y+1)%N+1))
    save(LOC/'denys.csv',runs)
    for u,v in zip(runs[:N],runs[N:]):
        assert all(u[k]==v[k] for k in ('epact','lunar_xiv','rank','traditional_cycle','long_departure'))
    assert int(rows[-1]['epact'])==0 and rows[-1]['paschal_xiv']==rows[0]['paschal_xiv']
    group=runs[:N]
    ref=[('USNO',encode(LUNAR)),
         ('XIV_departure',encode(x['rank'] for x in group if x['long_departure'])),
         ('XIV_arrival',encode(x['arrival'] for x in group if x['long_departure'])),
         ('epact_wrap_departure',encode(x['rank'] for x in group if x['epact_wrap'])),
         ('XIV_departure_traditional_cycle',encode(x['traditional_cycle'] for x in group if x['long_departure']))]
    assert ref[2][1]==ref[0][1]
    return ref


def holdouts(m,experiment,choices):
    # Exact completions consistent with every retained position, no best-fit fallback.
    neighbours=sorted(set(m^b for b in choices))
    out=[]
    for k in (1,2,3,5,9,18):
        count=Counter()
        for hold in combinations(range(1,N+1),k):
            h=encode(hold)
            count['sets']+=1
            cand=[d for d in neighbours if not(d&~h)]
            if not cand:
                count['conflict']+=1
                continue
            count['unique']+=len(cand)==1
            count['unique_correct']+=cand==[0]
            count['ambiguous']+=len(cand)>1
            always=ALL
            possible=0
            for d in cand:
                always&=d
                possible|=d
            count['marks_correct']+=k-possible.bit_count()
            count['marks_incorrect']+=always.bit_count()
        row={k_:count[k_] for k_ in ('sets','unique','unique_correct','conflict',
                                  'ambiguous','marks_correct','marks_incorrect')}
        assert row['unique']+row['conflict']+row['ambiguous']==row['sets']
        out.append(dict(model=experiment,hidden=k,marks=k*count['sets'],**row))
    return out


def run():
    observed=encode(CLAIM)
    origins=[(d,t,leap(d,t)) for d in [1,-1] for t in range(N)]
    family={b for d,t,b in origins}
    balancing={fair(r):r for r in range(N)}
    assert len(family)==N==len(balancing) and family==set(balancing)
    assert Counter(b for d,t,b in origins)==Counter({b:2 for b in family})
    ideal=tuple(1+(19*j+2)//7 for j in range(7))
    assert ideal==CLAIM and observed in family
    top,bottom=leap(1,0),leap(-1,18)
    save(LOC/'orientations.csv',[dict(direction=d,year_at_top=t+1,year_at_foot=(t+18*d)%19+1,
        red=show(b),hits=(b&observed).bit_count(),errors=(b^observed).bit_count(),
        balancing_initial=balancing[b]) for d,t,b in origins])
    checks=[]
    for name,m in history()+[('balanced',fair(0)),('published_f103r',observed)]:
        checks.append(dict(source=name,red=show(m),errors_top=least(m,[top]),errors_bottom=least(m,[bottom]),
             errors_any=least(m,family),balanced=int(m in balancing),exact_origins=sum(b==m for d,t,b in origins)))
    save(LOC/'reference.csv',checks)
    assert all(q['errors_any']==0 for q in checks)
    removed=Counter()
    for b in family:
        for i in range(N):
            c=b^(1<<i)
            removed['single_bit']+=1
            removed['single_bit_exact']+=c in family
            assert least(c,family)==1
        for i in decode(b):
            for j in decode(ALL^b):
                c=b^encode((i,j))
                removed['swap']+=1
                removed['swap_exact']+=c in family
    scores=defaultdict(Counter)
    for x in combinations(range(1,N+1),7):
        m=encode(x)
        g=gaps(x)
        for test,ok in [
            ('any',True),('no_adjacent_line',min(g[:-1])>=2),('no_adjacent_circle',min(g)>=2),
            ('only_2_or_3_circle',set(g)=={2,3}),
            ('same_gaps_multiset',sorted(g)==sorted(gaps(CLAIM))),
            ('same_end_colours',x[0]==1 and x[-1]<19),
            ('same_first_last_red',x[0]==1 and x[-1]==17),
            ('same_end_no_adjacent_line',x[0]==1 and x[-1]<19 and min(g[:-1])>=2),
            ('same_end_gaps23',x[0]==1 and x[-1]<19 and set(g)=={2,3}),
            ('same_extrema_gaps23',x[0]==1 and x[-1]==17 and set(g)=={2,3}),
            ('even_spacing',m in balancing)]:
            if ok:
                scores[test].update(dict(total=1,top_equal=m==top,bottom_equal=m==bottom,
                     bottom_ge6=(m&bottom).bit_count()>=6,either_ge6=max((m&top).bit_count(),
                     (m&bottom).bit_count())>=6,free_exact=m in family,free_ge6=least(m,family)<=2))
    assert scores['any']['total']==math.comb(19,7) and scores['any']['bottom_ge6']==1+7*12
    assert scores['only_2_or_3_circle']['total']==19*math.comb(7,2)//7
    save(LOC/'nulls.csv',[dict(model=k,**v) for k,v in scores.items()])
    summary=dict(gaps=gaps(CLAIM),top=show(top),bottom=show(bottom),bottom_missing=show(bottom&~observed),
                 bottom_extra=show(observed&~bottom),origins=[(d,t+1) for d,t,b in origins if b==observed],
                 remainder=balancing[observed],changes=removed)
    dump(LOC/'summary.json',summary)
    print(summary,flush=True)
    out=[]
    for experiment,choices in [('top',[top]),('bottom',[bottom]),('fitted_origin',[observed]),
                                ('all_origins',family),('all_remainders',balancing)]:
        out+=holdouts(observed,experiment,choices)
    save(LOC/'masking.csv',out)
    assert [r['unique_correct'] for r in out[-6:]]==[r['unique_correct'] for r in out[-12:-6]]


if __name__=='__main__':
    run()
