"""Conditional counterexamples. Generate no angles by aiming at other quadrants."""
from zones100 import *

def feasible(lim,v,span=150):
    nodes=np.array([CENTER],float)
    assert np.min(np.linalg.norm(v-CENTER,axis=-1))>1.42*span
    h=span
    total=0
    while len(nodes):
        total+=len(nodes)
        left,right=endpoints(v,nodes,h,lim)
        keep=((right-left)>=-TOL).all(1)
        if not keep.any():
            return dict(status="no",x="",y="",slack="",visited=total)
        nodes=nodes[keep]
        m=margin(directed(v,nodes,lim)).min(1)
        best=int(m.argmax())
        if m[best]>TOL:
            x=nodes[best]
            assert np.min(margin(readings(v,x,lim)))>0
            return dict(status="yes",x=x[0],y=x[1],slack=m[best],visited=total)
        if h<.0002:
            return dict(status="unresolved",x="",y="",slack="",visited=total)
        h/=2
        nodes=(nodes[:,None,:]+h*BOX).reshape(-1,2)
    raise AssertionError

def run(dest):
    dest.mkdir()
    rng=np.random.default_rng(100924)
    for i in range(100):
        ref=rng.uniform(0,360)+np.arange(68)*360/68
        jitter=rng.uniform(-.24,.24,68)*360/68
        true=np.array(CENTER)+rng.uniform(-110,110,2)
        assert feasible(*geometry(ref+jitter,true))["status"]=="yes"
        bad=ref+7*np.cos(np.radians(2*ref))+jitter/4
        assert feasible(*geometry(bad))["status"]=="no"
    rng=np.random.default_rng(100625)
    p=positions()
    widths=p[:,1]-p[:,0]
    gaps=np.r_[p[1:,0],p[0,0]+360]-p[:,1]
    assert min(gaps)>-1e-10
    examples=[]
    rows=[]
    report={}
    for model in ("paired","separate","continuous"):
        counts=dict(yes=0,no=0,unresolved=0)
        for trial in range(250):
            index=np.arange(68)
            if model=="continuous":
                index[:-1]=rng.permutation(67)
            else:
                seq=rng.permutation(16)
                for j in range(4):
                    if model=="separate":
                        seq=rng.permutation(16)
                    index[j*17:j*17+16]=17*j+seq
            spaces=gaps[index]
            origin=p[0,0]+np.r_[0,np.cumsum(widths+spaces)[:-1]]
            c=origin+widths/2
            assert abs(origin[-1]-p[-1,0])<1e-7
            if model!="continuous":
                assert np.allclose(c[::17],p[::17].mean(1))
            check=feasible(*geometry(c))
            if check["status"]=="yes" and not counts["yes"]:
                lim,v=geometry(c)
                a=readings(v,(check["x"],check["y"]),lim)
                for j in range(68):
                    examples.append(dict(model=model,index=j+1,original_gap_no=1+index[j],width=widths[j],
                        gap=spaces[j],centre=c[j],aim=a[:,j%17,0].max()+margin(a)[j%17]/2+90*(j//17)))
            rows.append(dict(model=model,trial=trial,**check))
            counts[check["status"]]+=1
        report[model]=counts
        print(model,counts)
    save(dest/"status.json",report)
    save_csv(dest/"trials.csv",rows)
    if examples:
        save_csv(dest/"examples.csv",examples)

if __name__=="__main__":
    run(Path(sys.argv[1]))
