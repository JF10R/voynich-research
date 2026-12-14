"""Find explicit dictionaries. The verifier does not consume node or objective logs."""
import highspy as hp
import numpy as np
from tables import *


def layers(bank):
    return [sorted({w[:k] for w in bank for k in range(1,len(w))}),
            sorted({w[k:] for w in bank for k in range(1,len(w))})]


def propose(bank,goal,lo,node_limit,cutoff=None):
    equal=goal in ('size','outside_tokens','outside_types')
    complete=goal in ('size','sum_min')
    rhs=[]
    obj=[]
    lower=[]
    upper=[]
    rows=[]
    cols=[]
    vals=[]
    binary=[]
    inf=hp.kHighsInf
    def var(cost=0,low=0,up=1,integer=False):
        j=len(obj)
        obj.append(cost)
        lower.append(low)
        upper.append(up)
        if integer:
            binary.append(j)
        return j
    def row(lhs,b):
        rows.append(len(cols))
        for j,v in lhs:
            cols.append(j)
            vals.append(v)
        rhs.append(b)
    # For integral P,S, every cut can be taken in full or discarded.
    # For partial coverage the best integral U contains the heaviest
    # types among those NOT already available via a cut.
    if goal=='size':
        limit=var(1,lo,inf,True)
    roles=[]
    for idx,labels in enumerate([sorted(bank)]+layers(bank)):
        roles.append({w:var(int(goal=='sum_min'),integer=idx>0) for w in labels})
    u,p,s=roles
    if equal:
        for r in roles:
            lhs=[(j,1) for j in r.values()]
            if complete:
                row(lhs+[(limit,-1)],0)
            else:
                row(lhs,138)
    elif not complete:
        row([(j,1) for r in roles for j in r.values()],414)
    for w in sorted(bank):
        cover=[(u[w],-1)]
        if not complete:
            cover.append((var(bank[w] if goal.endswith('tokens') else 1),-1))
        for k in range(1,len(w)):
            j=var()
            row([(j,1),(p[w[:k]],-1)],0)
            row([(j,1),(s[w[k:]],-1)],0)
            cover.append((j,-1))
        row(cover,-1)
    h=hp.Highs()
    ok=hp.HighsStatus.kOk
    for k,v in [('output_flag',False),('threads',1),('parallel','off'),('random_seed',106),
                ('mip_max_nodes',node_limit),('mip_rel_gap',0.),('mip_abs_gap',0.),
                ('objective_target',float(lo)+1.e-5)]:
        assert h.setOptionValue(k,v)==ok,k
    if cutoff is not None:
        h.setOptionValue('time_limit',float(cutoff))
    assert h.addCols(len(obj),obj,lower,upper,0,[],[],[])==ok
    assert h.addRows(len(rhs),[-inf]*len(rhs),rhs,len(vals),rows,cols,vals)==ok
    assert h.changeColsIntegrality(len(binary),binary,[1]*len(binary))==ok
    h.run()
    sol=h.getSolution()
    if not sol.value_valid:
        return None
    a=sol.col_value
    P={x for x,j in p.items() if a[j]>=.5}
    S={x for x,j in s.items() if a[j]>=.5}
    missing=sorted((w for w in bank if not any(w[:i] in P and w[i:] in S for i in range(1,len(w)))),
                   key=lambda w:(-bank[w],w))
    n=len(missing) if complete else 138 if equal else 414-len(P)-len(S)
    return dict(P=sorted(P),S=sorted(S),U=sorted(missing[:n]))


def record(banks,stats,tag,goal,nodes=128,cutoff=None):
    path=RES/'solutions'/(tag+'-'+goal+'.json')
    bank=banks[tag]
    lo=stats[tag][goal]
    old=load(path) if path.exists() else None
    if old and old['observed']['achieved']==lo:
        return
    solution=propose(bank,goal,lo,nodes,cutoff)
    if solution is None:
        print(tag,goal,'no incumbent',flush=True)
        return
    obs,left=inspect(bank,solution,goal)
    assert obs['achieved']>=lo
    print(tag,goal,lo,obs['achieved'],len(left),flush=True)
    if not old or old['observed']['achieved']>obs['achieved']:
        dump(path,dict(sample=tag,goal=goal,table=solution,observed=obs,absent=left))


def main():
    checks()
    banks,stats=cases()
    for tag in ['all-lines-twice','two-strict','two-editions','all-shared-twice','all-ZL-twice',
                'all-IT-twice','A-lines','B-lines','hand1-lines','hand2-lines','hand3-lines',
                'zodiac-whole','zodiac-split']:
        record(banks,stats,tag,'size')
    for goal in ['sum_min','size','free_tokens','outside_tokens']:
        record(banks,stats,'all-lines',goal)
    for tag in sorted(banks):
        if stats[tag]['size']<=138:
            record(banks,stats,tag,'size')
    confirm(False)
    confirm()


if __name__=='__main__':
    main()
