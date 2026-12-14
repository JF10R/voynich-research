"""Evaluate the four readings, with all allowed origins for the unequal-spoke model."""
from angle100 import *

def compare_all(folder,xx,points,axes,middle,span=150,adjust=0,full=True):
    folder.mkdir()
    overall={}
    detail=[]
    transfers=[]
    free,best=fit_sight(xx,points,middle,span)
    ax={**axes,"max_count":(best["x"],best["y"]),"max_margin":(free["x"],free["y"])}
    for label,origin in ax.items():
        a=readings(points,origin,xx)
        rows=compare(a)
        plus=shape(a)
        uniform17,=uniform(a,17)
        uniform18=uniform(a,18)
        overall[label]=dict(pivot=list(origin),quality=plus,uniform17=uniform17,
                            uniform18_best=max(p["score"] for p in uniform18),uniform18=uniform18)
        for j in range(17):
            h=a[:,j]
            detail.append(dict(pivot=label,station=j+1,common_start=h[:,0].max(),common_end=h[:,2].min(),
                               slack=margin(a)[j],overlap=int(margin(a)[j]>=-TOL),n_hits=int(rows[:,:,j].sum())-4,
                               start_limiter=1+np.argmax(h[:,0]),end_limiter=1+np.argmin(h[:,2])))
            for p in range(4):
                for q in range(4):
                    if p==q:
                        continue
                    angle=a[p,j,1]
                    candidate=a[:,:,1]+90*(np.arange(4)[:,None]-q)
                    first=int(np.argmin(abs(delta(candidate-angle))))
                    near=1+first%17
                    transfers.append(dict(pivot=label,station=j+1,origin=p+1,to=q+1,
                                     difference=h[q,1]-angle,nearest=near,nearest_quarter=1+first//17,ok=int(rows[p,q,j])))
    summary=dict(expansion=adjust,maximum=best,margin=free,pivots=overall)
    if full:
        summary["leave_one"]=transfer(xx,points,middle,span)
    save_csv(folder/"intersections.csv",detail)
    save_csv(folder/"sights.csv",transfers)
    save(folder/"geometry.json",summary)
    print(folder.name,[(k,d["quality"]["teeth"],d["quality"]["through_centroids"]) for k,d in overall.items()],
          [round(free[k],2) for k in ("x","y","lower","upper")],best["upper"])
    if full:
        print("leave out",[(r["trainable"],r["trained_hits"],r["hits"]) for r in summary["leave_one"]])
    return summary

def run(root):
    root.mkdir()
    c=positions().mean(1)
    for extra in [0,.5,1.]:
        lim,v=geometry(c,extra=extra)
        compare_all(root/f"degrees-{int(extra*10):02d}",lim,v,AXES,CENTER,adjust=extra,full=not extra)

if __name__=="__main__":
    run(Path(sys.argv[1]))
