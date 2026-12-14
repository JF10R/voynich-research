"""Recompute training boundaries without observing either neighbour in the omitted quarter."""
from angle100 import *

def training(centres,hidden,centre,radius):
    c=centres.copy()
    mask=np.arange(17*hidden,17*(hidden+1))
    c[mask]=np.nan
    i=(mask[0]-1)%68
    k=(mask[-1]+1)%68
    left=c[i]
    right=c[k]
    # Irrelevant placeholders for unused rows. Unwrap onto the original lift.
    c[mask]=np.linspace(left,right+360*(i>k),19)[1:-1]-360*(hidden==0)
    lim=limits(c)
    lim[i,2]=c[i]+(c[i]-c[i-1])/2
    lim[k,0]=c[k]-(c[k+1]-c[k])/2
    return lim,point(lim,centre,radius)

def score(c,centre=CENTER,radius=925,origin=CENTER,span=150,detail=True):
    real,pic=geometry(c,centre,radius)
    records=[]
    for h in range(4):
        seen=tuple(i for i in range(4) if i!=h)
        x,v=training(c,h,centre,radius)
        if detail:
            y=c.copy()
            y[17*h:17*(h+1)]=np.arange(17)*-1e6
            assert np.array_equal(x,training(y,h,centre,radius)[0])
            assert np.sum(abs(x.reshape(4,17,3)[list(seen)]-
                          real.reshape(4,17,3)[list(seen)])>TOL)<=2
        sol=optimize(x,v,origin,span,seen,"margin",.08)
        pivot=[sol["x"],sol["y"]]
        a=readings(v,pivot,x,seen)
        lo=a[...,0].max(0)
        hi=a[...,2].min(0)
        pred=(lo+hi)/2
        target=readings(pic,pivot,real,[h])[0]
        for j,(l,m,r) in enumerate(target):
            ok=l-TOL<=pred[j]<=r+TOL
            possible=lo[j]<=hi[j]+TOL
            records.append(dict(held=h+1,station=j+1,x=pivot[0],y=pivot[1],fit_lower=sol["lower"],
                      fit_upper=sol["upper"],fit_slack=hi[j]-lo[j],aim=pred[j],left=l,centre=m,right=r,
                      trainable=int(possible),forced=int(ok),hit=int(ok and possible),inner=int(j not in (0,16))))
    return records

def metrics(rows):
    return dict(trainable=sum(r["trainable"] for r in rows),hits=sum(r["hit"] for r in rows),
                forced=sum(r["forced"] for r in rows),inner=sum(r["hit"]*r["inner"] for r in rows))

def run(folder):
    folder.mkdir()
    # Matched to the known-ground-truth conditions of the original positive controls.
    rng=np.random.default_rng(100924)
    synthetic=[]
    for i in range(100):
        ref=rng.uniform(0,360)+np.arange(68)*360/68
        jitter=rng.uniform(-.24,.24,68)*360/68
        true=np.array(CENTER)+rng.uniform(-110,110,2)
        rows=score(ref+jitter,true,detail=False)
        synthetic.append(dict(index=i,**metrics(rows)))
    save_csv(folder/"controls.csv",synthetic)
    print(np.percentile([r["hits"] for r in synthetic],[0,10,50,90,100]))
    rows=score(positions().mean(1))
    save_csv(folder/"sights.csv",rows)
    summary=dict(total=metrics(rows),detail=[metrics(rows[17*i:17*i+17]) for i in range(4)])
    save(folder/"holdout.json",summary)
    print(summary)

if __name__=="__main__":
    run(Path(sys.argv[1]))
