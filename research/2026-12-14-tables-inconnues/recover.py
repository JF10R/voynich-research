"""Find tolls via shortest-path potentials. Never pass a floating decision to the checker."""
from spaces import *
import highspy as hp


def search(bank,regime,budget=138):
    fixed=regime=='fixed'
    assert fixed or regime=='free'
    inf=hp.kHighsInf
    obj=[]
    top=[]
    columns=[]
    values=[]
    starts=[]
    rhs=[]
    costs=defaultdict(list)
    def column(c=0,upper=inf):
        j=len(obj)
        obj.append(c)
        top.append(upper)
        return j
    def row(lhs,x):
        starts.append(len(columns))
        for col,val in lhs:
            columns.append(col)
            values.append(val)
        rhs.append(x)
    sum_cost=sum(n*len(w) for w,n in bank.items())+1
    tolls={}
    for w,n in sorted(bank.items()):
        potential=[column(int(i==2*len(w)),0 if i==0 else inf) for i in range(2*len(w)+1)]
        tolls[w]=[]
        # d(b)-d(a) <= number of missing boundaries paid here + toll.
        for a,b,key,blank in lattice(w):
            # An infeasible dictionary budget can give an unbounded dual.
            # An arbitrary finite toll cap cannot invalidate a certificate.
            j=column(0,sum_cost)
            row([(potential[b],1),(potential[a],-1),(j,-1)],n*blank)
            costs[key].append((j,1))
            tolls[w].append(j)
    caps=[column(-budget if fixed else -3*budget) for _ in range(3 if fixed else 1)]
    for r,pay in sorted(costs.items()):
        row(pay+[(caps['UPS'.index(r[0]) if fixed else 0],-1),(column(-1),-1)],0)
    h=hp.Highs()
    ok=hp.HighsStatus.kOk
    for k,v in [('output_flag',False),('threads',1),('parallel','off'),('solver','ipm')]:
        assert h.setOptionValue(k,v)==ok
    h.setMaximize()
    assert h.addCols(len(obj),obj,[0.]*len(obj),top,0,[],[],[])==ok
    assert h.addRows(len(rhs),[-inf]*len(rhs),rhs,len(values),starts,columns,values)==ok
    assert h.run()==ok and h.getModelStatus()==hp.HighsModelStatus.kOptimal
    sol=h.getSolution().col_value
    cert={w:[max(0,round(sol[j]*UNIT)) for j in js] for w,js in tolls.items()}
    return cert,charge(bank,cert,budget)


def real():
    assert load(SPL/'controls.json')['qualified']
    data=cases()[0]['all-lines']
    summary=[]
    for r in ['fixed','free']:
        cert,measures=search(data,r)
        path=SPL/(r+'-tolls.csv')
        save_tolls(path,cert)
        assert charge(data,decode_tolls(path))==measures
        print(r,measures,flush=True)
        summary.append(dict(regime=r,file=path.name,sha256=sha(path.read_bytes()),**measures))
    save(SPL/'bounds.csv',summary,' '.join(summary[0]))


if __name__=='__main__':
    real()
