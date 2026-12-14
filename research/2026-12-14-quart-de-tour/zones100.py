"""Continuous enclosures for a set of equally spaced rays and closest admissible origins."""
from angle100 import *

BOX=np.array([[-1,-1],[1,-1],[-1,1],[1,1]],dtype=float)

def directed(points,origin,angles):
    u=theta(points[None],origin[:,None,None])
    return (angles+delta(u-angles)).reshape(-1,4,17,3)-90*np.arange(4)[None,:,None,None]

def endpoints(points,origin,h,angles):
    cs=origin[:,None,:]+h*BOX
    rr=directed(points,cs.reshape(-1,2),angles).reshape(-1,4,4,17,3)
    left=rr[...,0].min(axis=1).max(axis=1)
    right=rr[...,2].max(axis=1).min(axis=1)
    return left,right

def displacement(angles,points,origin,mark,witness,span=150,tol=.025):
    # Reject a box if too far to improve or if even the most generous
    # endpoint ranges disallow the intersection of one of the 17 cones.
    mark=np.array(mark,float)
    if witness["lower"]<0:
        return dict(reason="no witness",margin_ub=witness["upper"])
    x=np.array([witness["x"],witness["y"]])
    ds=np.linalg.norm(mark-x)
    assert np.min(margin(readings(points,x,angles)))>=-TOL
    nodes=np.array([origin],float)
    h=span
    lower=0.
    processed=0
    while len(nodes):
        processed+=len(nodes)
        left,right=endpoints(points,nodes,h,angles)
        nodes=nodes[((right-left)>=-TOL).all(1)]
        if not len(nodes):
            lower=ds
            break
        r=directed(points,nodes,angles)
        legal=(margin(r).min(axis=1)>=-TOL)
        visited=np.linalg.norm(mark-nodes,axis=1)
        if legal.any() and np.min(visited[legal])<ds:
            x=nodes[legal][np.argmin(visited[legal])]
            ds=np.min(visited[legal])
        distance=np.linalg.norm(np.maximum(abs(mark-nodes)-h,0.),axis=1)
        lower=min(ds,distance.min())
        if ds-lower<tol:
            break
        h/=2
        nodes=(nodes[distance<ds,None,:]+h*BOX).reshape(-1,2)
    return dict(lower=lower,upper=ds,verified_x=x[0],verified_y=x[1],cells=processed)

def regular(angles,points,origin=CENTER,span=150,tol=.009):
    # gap = greatest required phase minus smallest allowed phase.
    # Control all double placements simultaneously. A negative gap succeeds.
    rank=np.arange(17)[None,:]
    skip=np.arange(-1,17)[:,None]
    offset=np.where(skip==-1,90/17*rank,5*(rank+(rank>skip)))
    def gaps(left,right):
        l=np.where(rank==skip,-np.inf,left[:,None,:]-offset)
        r=np.where(rank==skip,np.inf,right[:,None,:]-offset)
        return l.max(2)-r.min(2)
    assert np.min(np.linalg.norm(points-origin,axis=-1))>span*1.42
    assert np.max(np.abs(delta(theta(points,origin)-angles)))<60
    nodes=np.array([origin],float)
    h=span
    best=np.full(18,np.inf)
    coord=np.zeros((18,2))
    active=np.ones((1,18),bool)
    processed=0
    while len(nodes):
        processed+=len(nodes)
        a=directed(points,nodes,angles)
        cur=gaps(a[...,0].max(1),a[...,2].min(1))
        idx=cur.argmin(axis=0)
        better=cur.min(0)<best
        best[better]=cur.min(0)[better]
        coord[better]=nodes[idx[better]]
        optimistic=gaps(*endpoints(points,nodes,h,angles))
        assert (cur+TOL>=optimistic).all()
        active&=optimistic<best-tol
        keep=active.any(1)
        h/=2
        nodes=(nodes[keep,None,:]+h*BOX).reshape(-1,2)
        active=active[keep].repeat(4,axis=0)
    rows=[]
    for i,(w,d) in enumerate(zip(coord,best)):
        a=readings(points,w,angles)
        z=uniform(a,18 if i else 17)[max(0,i-1)]
        assert abs(d-z["gap"])<TOL
        rows.append(dict(doubled=i,lower=d-tol,upper=d,x=w[0],y=w[1],
                         maximum_at_witness=z["score"],cells=processed))
    return rows

def controls():
    # Plant a regular circle and, separately, 17 regular circles with one
    # adjacent pair treated as a group at a known, concealed position.
    rng=np.random.default_rng(100325)
    results=[]
    for hole in range(18):
        pivot=CENTER+rng.uniform(-70,70,2)
        truth=np.arange(17)*90/17
        if hole:
            truth=np.delete(5.*np.arange(18),hole)
            truth[hole-1]+=2.5
        a=np.tile(truth,4)+np.repeat(90*np.arange(4),17)+rng.uniform(0,90)
        a+=rng.uniform(-.4,.4,68)
        lim,v=geometry(a,pivot)
        out=regular(lim,v)
        lookup=out[hole]
        assert lookup["upper"]<0 and lookup["maximum_at_witness"]==17-int(hole>0)
        results.append(dict(raw_x=pivot[0],raw_y=pivot[1],**lookup))
    return results

def run(folder):
    folder.mkdir()
    save_csv(folder/"controls.csv",controls())
    rows=[]
    ds=[]
    for extra in [0,.5,1.]:
        lim,v=geometry(positions().mean(1),extra=extra)
        out=regular(lim,v)
        rows.extend(dict(extra=extra,**r) for r in out)
        sol=optimize(lim,v,CENTER,150,objective="margin")
        saved=displacement(lim,v,CENTER,AXES["flower"],sol)
        ds.append(dict(extra=extra,**saved))
        fav=min(out[1:],key=lambda q:q["upper"])
        print(extra,out[0]["lower"],fav["lower"],fav["doubled"],saved)
    save_csv(folder/"regular.csv",rows)
    save_csv(folder/"distances.csv",ds)

if __name__=="__main__":
    run(Path(sys.argv[1]))
