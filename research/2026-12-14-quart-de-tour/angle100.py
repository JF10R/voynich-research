"""Intersection of open sight cones, with a continuous upper bound on the allowed centres."""
from pendule100 import *

def limits(centres):
    c=unwrap(centres)
    assert len(c)==68 and np.min(np.diff(c))>0 and np.ptp(c)<360
    left=(np.r_[c[-1]-360,c[:-1]]+c)/2
    return np.column_stack((left, c, np.r_[left[1:],left[0]+360]))

def readings(points,origin,angles,quarters=(0,1,2,3)):
    # Lift each direction about its original unwrapped angle before comparing.
    a=angles+delta(theta(points,origin)-angles)
    return (a.reshape(4,17,3)-np.arange(4)[:,None,None]*90)[list(quarters)]

def margin(a):
    return np.min(a[...,2],axis=-2)-np.max(a[...,0],axis=-2)

def compare(a):
    low,center,high=[a[:,:,i] for i in range(3)]
    sep=center[:,None,:]-low[None,:,:]
    step=high-low
    inside=(sep>=-TOL)&(sep<=step[None,:,:]+TOL)
    return inside

def uniform(a,n):
    # Free phase. For n=18 test every doubled site without scoring it.
    x=a[:,:,0].max(0)
    y=a[:,:,2].min(0)
    out=[]
    for j in ([None] if n==17 else range(17)):
        ranks=np.array([i+(0 if j is None or i<j else 1) for i in range(17) if i!=j])
        ix=[i for i in range(17) if i!=j]
        target=90*ranks/n
        left=x[ix]-target
        right=y[ix]-target
        phase=np.r_[left,right]
        scores=((left[None,:]<=phase[:,None]+TOL)&(right[None,:]+TOL>=phase[:,None])).sum(1)
        k=np.argmax(scores)
        out.append(dict(doubled=0 if j is None else j+1,score=int(scores[k]),phase=phase[k],
                        gap=float(left.max()-right.min())))
    return out

def shape(a):
    return dict(teeth=int((margin(a)>=-TOL).sum()),
                through_centroids=int(compare(a).sum())-17*len(a),
                comparisons=17*len(a)*(len(a)-1),
                least_slack=margin(a).min(),tightest=int(np.argmin(margin(a)))+1)

def extrema(vertices,angles,origin,h,q):
    # Angle lies between the smallest and largest corner rays from a box
    # that does not contain the ink point. Also valid for affine dewarp.
    probes=[readings(vertices,origin+h*np.array(z),angles,q) for z in
             [(-1,1),(-1,-1),(1,1),(1,-1)]]
    lo=np.min([t[...,0] for t in probes],axis=0)
    hi=np.max([t[...,2] for t in probes],axis=0)
    return hi.min(0)-lo.max(0)

def optimize(angles,vertices,origin,span,quarters=(0,1,2,3),objective="count",resolution=.02):
    # Exact count if upper==lower. For worst-margin objective, return a bracket.
    assert np.min(np.linalg.norm(vertices-origin,axis=-1))>span*1.42
    assert np.max(np.abs(delta(theta(vertices,origin)-angles)))<60
    def value(v):
        return int((v>=-TOL).sum()) if objective=="count" else float(v.min())
    def here(x):
        return value(margin(readings(vertices,x,angles,quarters)))
    origin=np.array(origin,dtype=float)
    point0=origin.copy()
    best=here(origin)
    pending=[(origin,span)]
    processed=0
    depth=0
    fringe=-1e9
    while pending:
        xy,h=pending.pop()
        processed+=1
        actual=here(xy)
        if actual>best:
            best,point0=actual,xy
        upper=value(extrema(vertices,angles,xy,h,quarters))
        assert actual<=upper+TOL
        if upper<=best:
            continue
        if h<resolution:
            fringe=max(fringe,upper)
            continue
        children=[(xy+h/2*np.array(z),h/2) for z in [(-1,-1),(-1,1),(1,-1),(1,1)]]
        children.sort(key=lambda c:here(c[0]))
        pending.extend(children)
        depth=max(depth,len(pending))
    a=readings(vertices,point0,angles,quarters)
    return dict(lower=best,upper=max(best,fringe),x=point0[0],y=point0[1],
                cells=processed,resolution=resolution,objective=objective,desc=shape(a))

def fit_sight(angles,vertices,origin,span):
    m=optimize(angles,vertices,origin,span,objective="margin")
    mc=optimize(angles,vertices,origin,span) if m["lower"]<0 else dict(m,objective="count",lower=17,upper=17)
    return m,mc

def transfer(angles,vertices,origin,span):
    rows=[]
    for j in range(4):
        q=tuple(i for i in range(4) if i!=j)
        sol=optimize(angles,vertices,origin,span,q,"margin",.08)
        a=readings(vertices,[sol["x"],sol["y"]],angles)
        lo=a[list(q),:,0].max(0)
        hi=a[list(q),:,2].min(0)
        # Also compute the failures from the middle of a negative intersection.
        angle=(lo+hi)/2
        passed=(a[j,:,0]<=angle+TOL)&(angle<=a[j,:,2]+TOL)
        rows.append(dict(held=j+1,pivot=[sol["x"],sol["y"]],score_lower=sol["lower"],
                         score_upper=sol["upper"],hits=int(passed.sum()),trainable=int((hi>=lo).sum()),
                         failures=(1+np.flatnonzero(~passed)).tolist(),
                         trained_hits=int((passed&(hi>=lo)).sum())))
    return rows

def geometry(data,center=CENTER,radius=925,extra=0.):
    lim=limits(data)
    lim[:,0]-=extra
    lim[:,2]+=extra
    return lim,point(lim,center,radius)

def synthetic(root):
    root.mkdir()
    ticks=lambeth()
    save_csv(root/"LPL.csv",[dict(tick=k,x=a,y=b) for k,(a,b)in ticks.items()])
    checks=real_control(ticks)
    save_csv(root/"sights.csv",checks)
    rates={}
    for k in ["hour","half"]:
        z=[p["ok"] for p in checks if p["scale"]==k]
        rates[k]=[sum(z),len(z)]
    assert rates["hour"][0]>=.90*rates["hour"][1]
    rng=np.random.default_rng(100924)
    rows=[]
    # Distortion with two opposed broad quarters and two short ones.
    for j in range(100):
        phi=rng.uniform(0,360)
        ref=phi+np.arange(68)*360/68
        jitter=rng.uniform(-.24,.24,68)*360/68
        true=np.array(CENTER)+rng.uniform(-110,110,2)
        ang=ref+jitter
        lim,vertices=geometry(ang,true)
        assert (margin(readings(vertices,true,lim))>0).all()
        pos=optimize(lim,vertices,CENTER,150,resolution=.07)
        assert pos["lower"]==17
        diff=float(np.linalg.norm([true[0]-pos["x"],true[1]-pos["y"]]))
        bad=ref+7*np.cos(np.radians(2*ref))+jitter/4
        l,p=geometry(bad,CENTER)
        neg=optimize(l,p,CENTER,150,resolution=.2)
        assert neg["upper"]<17
        rows.append(dict(index=j,offset_x=true[0]-CENTER[0],offset_y=true[1]-CENTER[1],
                         verified=pos["lower"],distance_to_a_solution=diff,
                         distorted_lower=neg["lower"],distorted_upper=neg["upper"]))
    save_csv(root/"synthetic.csv",rows)
    save(root/"controls.json",dict(real=rates,positive_all=sum(r["verified"]==17 for r in rows),
         rejected_all=sum(r["distorted_upper"]<17 for r in rows)))
    print(rates,len(rows))

if __name__=="__main__":
    synthetic(Path(sys.argv[1]))
