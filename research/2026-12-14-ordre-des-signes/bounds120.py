"""Upper bounds on represented ranks, lower bounds on heaviest letters."""
from data120 import *
from fractions import Fraction
from constraints120 import valid
from itertools import permutations
BUDGETS=(0,5,10,20)
BOUNDS=HOME/'resultats'/'03-bornes'


def linear_witness(table,chosen,k,mode):
    # On a local independent set, try to exhibit an actual order.
    # The L case takes a topological order of surviving arcs.
    nexts={x:{y for y in chosen if y!=x and table.pre[x,y]>k}for x in chosen}
    order=''
    while nexts:
        none=sorted(set(nexts)-set.union(*nexts.values()))
        if not none:
            return '',None
        for x in none:
            del nexts[x]
        order+=''.join(none)
    bad=sum(f for w,f in table.freq.items() if not valid(w,order,mode))
    return order,bad


def try_ring(t,chars,mode):
    # Work only on signs with at least one ternary or quaternary requirement.
    # Repetitions violating block structure were already screened.
    mask=set(chars)
    constraints=[(s,tuple(count)[0]) for s,count in t.req[mode].items() if set(s)<=mask]
    for s,seq in constraints:
        assert len(t.req[mode][s])==1
    touched=Counter(''.join(s for s,seq in constraints))
    left=''.join(x for x in chars if x not in touched)
    entangled=sorted(touched,key=lambda x:(-touched[x],x))
    order=[]
    waiting=constraints[:]
    pending=[]
    for x in entangled:
        order.append(x)
        eligible=[(k,s) for k,s in waiting if set(k)<=set(order)]
        pending.append([s for k,s in eligible])
        waiting=[row for row in waiting if row not in eligible]
    assert not waiting
    seen=0
    def search(n,current):
        nonlocal seen
        seen+=1
        if seen>25000:
            return None
        if n==len(entangled):
            return current+left
        for i in range(max(1,len(current))):
            z=current[:i]+entangled[n]+current[i:]
            if all(valid(s,z,mode) for s in pending[n]):
                out=search(n+1,z)
                if out is not None:
                    return out
        return None
    result=search(0,'')
    if result:
        assert sorted(result)==sorted(chars) and all(valid(w,result,mode) for w in t.freq)
    return result or ''


def run():
    rows=[];shares=[];proofs=[];proof_scc=[]
    for tr,scope,g,lines in groups():
        table=Table(w for _,w in sample(lines))
        t=table
        for mode in MODES:
            base=dict(script=tr,scope=scope,group=g,mode=mode)
            if scope=='full' and tr=='CD':
                for e,c in t.cost[mode].items():
                    proofs.append(dict(**base,forbid=e,cost_at_least=c))
            for k in (0,1,table.n//1000,table.n//100):
                best=table.bound(mode,k)
                witness='';bad=None
                if mode=='L':
                    witness,bad=linear_witness(t,best,k,mode)
                    if bad is None or bad>k:
                        witness=''
                elif not k:
                    witness=try_ring(t,best,mode)
                    if witness:
                        bad=0
                if witness:
                    assert len(witness)==len(best)
                    assert set(witness)==set(best)
                    assert sum(f for w,f in t.freq.items() if not valid(w,witness,mode))<=k
                rows.append(dict(**base,n=t.n,discard=k,signs=len(t.chars),constraints=len(t.obstruction(mode,k)),
                                 upper=len(best),local_set=best,attained_order=witness,
                                 bad_in_order=bad if witness else '',
                                 mass_in_representatives=sum(t.weights[x] for x in best)))
                if mode=='D':
                    continue
                bs=[t.total*b//100 for b in BUDGETS]
                cl=t.clumps(mode,k,bs,12)
                all_active=t.clumps(mode,k,[0])[0]
                if scope=='full' and tr=='CD':
                    proof_scc.append(dict(**base,k=k,signs=all_active[2],weight=str(all_active[0])))
                for b,budget in zip(BUDGETS,bs):
                    share,silent,main=cl[budget]
                    star,x=t.star(mode,k,budget)
                    full=all_active[0] if not budget else Fraction(0)
                    res=max(share,star,full)
                    shares.append(dict(**base,n=t.n,k=k,pct_silent=b,allowance=budget,
                      full_scc=str(full) if not budget else '',scc12=str(share),silenced=silent,
                      component=main,cover=str(star),crossing_sign=x,
                      lower=str(res),fraction=round(float(res),7),over20=int(5*res>1)))
        print(tr,scope,g)
    h.write(BOUNDS/'ranks.csv',rows)
    h.write(BOUNDS/'weights.csv',shares)
    h.write(BOUNDS/'CD-obstructions.csv',proofs)
    h.write(BOUNDS/'CD-components.csv',proof_scc)


if __name__=='__main__':
    run()
