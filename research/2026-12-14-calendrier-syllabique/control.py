"""Positive and negative calendars with unknown keys and arbitrary order."""
from calendar105 import *
from capacity import decide,brute,by_label,valid,solve_z3


def toy():
    tally=Counter()
    for n in (1,2,3):
        for s in itertools.product(range(2),repeat=4):
            bank={1:s[:2],2:s[2:]}
            for t in itertools.product(range(3),repeat=n+2):
                rows={1:t[:n],2:t[n:]}
                state,domain,_=decide(rows,bank)
                assert (state=='ok')==brute(rows,bank)
                if domain and all(domain.values()) and n==2 and s in [(0,1,1,0),(0,0,1,1),(0,0,0,1)]:
                    needs={w:c for w,c in by_label(rows).items() if w in domain}
                    mapping=solve_z3(domain,needs,by_label(bank))
                    assert (mapping is not None)==(state=='ok')
                    if mapping is not None:
                        assert valid(mapping,needs,bank)
                    tally['fd_'+state]+=1
                tally[state]+=1
    # Deliberate use of a non-injective but functional map and a case
    # where the only possible values for two forms compete for one place.
    for bank in [{1:[1,1,2],2:[1,1,3]},{1:[1,2,2],2:[1,3,3]}]:
        rows={1:['a','b'],2:['b','a']}
        state,dom,_=decide(rows,bank)
        smt=solve_z3(dom,by_label(rows),by_label(bank))
        assert (state=='ok')==brute(rows,bank)==(smt is not None)
        tally['fd_'+state]+=1
        tally[state]+=1
    assert all(tally[t] for t in ('ok','joint','single','length'))
    return dict(tally)


def problem(source,count,seed):
    rng=random.Random(seed)
    c={k:source[k] for k in range(3,13)}
    units=sorted(set(itertools.chain(*c.values())))
    labels=list(range(len(units)*count))
    rng.shuffle(labels)
    code={x:[labels.pop() for _ in range(count)] for x in units}
    rows={}
    for m,days in c.items():
        n=29 if m==6 else 30
        rows[m]=[rng.choice(code[v]) for v in rng.sample(days,n)]
    fake={m:a[:] for m,a in rows.items()}
    k=rng.choice(list(rows))
    maximum=max(Counter(c[k]).values())
    for p in rng.sample(range(len(rows[k])),maximum+1):
        fake[k][p]=-1
    flat=list(itertools.chain(*rows.values()))
    rng.shuffle(flat)
    other={m:[flat.pop() for _ in v] for m,v in rows.items()}
    for name,r in [('planted',rows),('excess',fake),('between',other)]:
        state,domain,mapping=decide(r,c)
        if name=='planted':
            assert state=='ok'
        if name=='excess':
            assert state=='single'
        shuffled={j:rng.sample(x,len(x)) for j,x in r.items()}
        twice={j:rng.sample(x,len(x)) for j,x in c.items()}
        assert decide(shuffled,twice)[0]==state
        true={q:x for x,lst in code.items() for q in lst}
        fixed=sum(len(lst)==1 for lst in domain.values())
        # A full assignment is a feasibility witness only. Count forced
        # singleton domains separately and check those against the actual key.
        if name=='planted':
            assert all(lst[0]==true[q] for q,lst in domain.items() if len(lst)==1)
        yield dict(keys=count,seed=seed,kind=name,repeat_types=len(domain),
                   individually_unique=fixed,verdict=state)


def main():
    out=OUT/'02-controles'
    summary=dict(toy=toy())
    details=[]
    for name,data in read_ids().items():
        for n in (1,2):
            totals=defaultdict(Counter)
            for i in range(100):
                seed=1051214+n*100+i
                for row in problem(data,n,seed):
                    details.append(dict(book=name,**row))
                    totals[row['kind']][row['verdict']]+=1
            summary[name+str(n)]=totals
            print(name,n,dict(totals),flush=True)
    summary['qualified']=all(r['verdict']=={'planted':'ok','excess':'single'}[r['kind']]
                             for r in details if r['kind']!='between')
    save(out/'trials.csv',details,'book keys seed kind repeat_types individually_unique verdict')
    dump(out/'summary.json',summary)
    print(summary['toy'],summary['qualified'])


if __name__=='__main__':
    main()
