"""Only the search step depends on HiGHS. The final certificates are integer sums."""
import highspy as hp
import numpy as np
from proof import *

GOALS=('size','sum_min','outside_types','outside_tokens','free_types','free_tokens')


def optimize(bank,goal,budget=138):
    assert bank and goal in GOALS
    labels=sorted(bank)
    equal=goal in ('size','outside_types','outside_tokens')
    density=goal in ('size','sum_min')
    ncap=3 if equal else 1
    names={}
    lower=[]
    upper=[]
    obj=[]
    rhs=[]
    cols=[]
    vals=[]
    rows=[]
    inf=hp.kHighsInf
    def var(cost=0,limit=inf):
        a=len(obj)
        obj.append(cost)
        lower.append(0.)
        upper.append(limit)
        return a
    def constraint(index,value=0):
        rows.append(len(cols))
        for c,x in index:
            cols.append(c)
            vals.append(x)
        rhs.append(value)
    # In the exception objective, min_t B*t + sum(max(load_i-t,0))
    # is the sum of the B largest entries, with t>=0.
    caps=[var(0 if density else (-budget*3/ncap),1 if density else inf) for _ in range(ncap)]
    if density:
        constraint([(v,1) for v in caps],1)
    def load_row(role,lhs):
        lhs.append((caps[role if equal else 0],-1))
        if not density:
            lhs.append((var(-1),-1))
        constraint(lhs)
    pref=defaultdict(list)
    suff=defaultdict(list)
    for w in labels:
        wmax=bank[w] if goal.endswith('tokens') else 1
        c=var(1,wmax)
        names[w]=[c]
        load_row(0,[(c,1)])
        for k in range(1,len(w)):
            x=var(0,wmax)
            names[w].append(x)
            constraint([(x,1),(c,-1)])
            pref[w[:k]].append((x,1))
            suff[w[k:]].extend([(c,1),(x,-1)])
    for role,accum in enumerate((pref,suff),1):
        for v in sorted(accum):
            load_row(role,accum[v])
    h=hp.Highs()
    ok=hp.HighsStatus.kOk
    for k,v in [('output_flag',False),('threads',1),('parallel','off'),('solver','ipm')]:
        assert h.setOptionValue(k,v)==ok
    h.setMaximize()
    assert h.addCols(len(obj),obj,lower,upper,0,[],[],[])==ok
    assert h.addRows(len(rhs),[-inf]*len(rhs),rhs,len(vals),rows,cols,vals)==ok
    assert h.run()==ok and h.getModelStatus()==hp.HighsModelStatus.kOptimal
    value=h.getObjectiveValue()
    sol=h.getSolution().col_value
    raw=lambda p: max(0,round(sol[p]*UNIT))
    witness={}
    for w,ids in names.items():
        cap=raw(ids[0])
        if cap:
            witness[w]=[cap]+[min(raw(j),cap) for j in ids[1:]]
    out=check(bank,witness,budget)
    assert out[goal]<=max(0,int(np.ceil(value+1e-6)))+1
    return witness,out,round(value,6)


def compute(bank,goals=GOALS,budget=138):
    return {goal:optimize(bank,goal,budget) for goal in goals}
