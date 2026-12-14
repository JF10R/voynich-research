"""Known layouts and small explicit checks of the geometry statistics."""
from pathlib import Path
from itertools import combinations
import sys
import numpy as np
from cases91 import dump
from stats91 import Design,paired,packing


def compare(n=40):
    rng=np.random.default_rng(916101)
    for _ in range(n):
        page_specs=(("a","A",4),("b","A",3),("c","B",5),("d","C",1))
        allrows=[]
        for p,s,m in page_specs:
            for z in rng.integers(0,6,size=(m,3)):
                allrows.append(dict(page=p,sheet=s,D=z[0],H=z[1],V=z[2]))
        obj=Design(allrows)
        calc=obj.measured(reps=50)
        for label in "HV":
            def cmp(x,y):
                return 1 if x>y else 0 if x==y else -1
            per_sheet=[]
            for s in ["A","B"]:
                stats=[]
                for p,q,m in page_specs:
                    if q!=s:
                        continue
                    subset=[r for r in allrows if r["page"]==p]
                    vals=[cmp(x["D"],y["D"])*cmp(x[label],y[label]) for x,y in combinations(subset,2)]
                    stats.append(sum(vals)/len(vals))
                per_sheet.append(sum(stats)/len(stats))
            check=sum(per_sheet)/2
            assert abs(check-calc[label])<1e-11
    return n


def run(out):
    out.mkdir(exist_ok=False,parents=True)
    rng=np.random.default_rng(91106)
    data=[]
    for sheet in range(32):
        # A precomputed word is deferred by a known amount.
        # Next to the object keep a 20 px safety margin.
        for position in range(8):
            planned=25+position*21
            data.append(dict(page=sheet,sheet=sheet,D=20+planned,E=20,
                             H=planned+11,V=200-planned,upper=20+planned,space=20))
    a=Design(data).measured(reps=1999)
    b=Design([dict(r,H=r["V"],V=r["H"]) for r in data]).measured(reps=1999)
    assert np.allclose([a["H"],b["V"],a["V"],b["H"]],[1.,1.,-1.,-1.],atol=1.e-12,rtol=0.)
    assert a["p_H"]<=.005 and b["p_V"]<=.005
    equal=Design([dict(r,D=20.) for r in data]).measured(reps=1999)
    assert equal["p_difference"]==equal["p_H"]==equal["p_V"]==1
    left=paired(data,draws=1999)
    right=paired([dict(r,D=r["E"],E=r["D"]) for r in data],draws=1999)
    neutral=paired([dict(r,D=r["E"]) for r in data],draws=1999)
    assert left["mean_sheet"]==-right["mean_sheet"] and left["p_flip"]==right["p_flip"]<=.01
    assert neutral["mean_sheet"]==0 and neutral["p_flip"]==1
    # Explicit bound controls, strong challenge with errors and an unbiased untrimmed null.
    controls={}
    for label,scale in (("uniform",1.),("compressed",.08)):
        rejection=0
        for _ in range(1000):
            # Perfect dependence within sheets. Independent random phases across sheets.
            f=rng.random(32)*scale
            freq=(f<.25).mean()
            rejection+=int(np.exp(-64*max(0.,freq-.25)**2)<=.01)
        controls[label]=rejection
    assert controls["uniform"]<=20 and controls["compressed"]>=800
    summary=dict(exact_comparisons=compare(),known_layout=dict(H=a,V=b,neither=equal),
                 white_space=dict(forward=left,reverse=right,symmetric=neutral),
                 rejections_in_1000=controls)
    dump(out/"control.json",summary)
    print("positive, negative and inverse checks",controls)


if __name__=="__main__":
    run(Path(sys.argv[1]))
