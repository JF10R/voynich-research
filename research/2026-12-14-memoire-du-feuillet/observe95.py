"""Read the historical scores only after saving and inspecting both calibrations."""
from memory95 import *


def scores(plan,mode,raw=False):
    points=[]
    for a in plan:
        q=a["slots"]
        if not q:
            continue
        if raw and any(a["raw"][q[j+1]]!=a["raw"][q[j]]+1 for j in (0,1,3,4)):
            continue
        seq=extract(a,a["data"],mode)
        u,v=score(seq)
        assert (v,u)==score(seq[::-1])
        points.append(dict(page=a["page"],sheet=a["sheet"],hand=a["hand"],section=a["section"],
                           line_indexes=" ".join(str(a["raw"][i]) for i in q),
                           sizes=" ".join(str(len(x)) for x in seq),top=u,bottom=v,diff=u-v))
    return points


def measure(plan,lang,ver,mode,cg,raw=False):
    rows=scores(plan,mode,raw)
    by=defaultdict(list)
    for point in rows:
        by[point["sheet"]].append([point["top"],point["bottom"]])
    values={s:np.mean(v,axis=0) for s,v in sorted(by.items())}
    result=np.array(list(values.values()))
    z=result[:,0]-result[:,1]
    seed=950402
    index=np.random.default_rng(seed).integers(0,len(z),(49999,len(z)))
    lo,hi=np.quantile(z[index].mean(1),[.005,.995])
    a,b=result.mean(0)
    out=dict(group=lang,transcription=ver,mode=mode,adjacent=int(raw),pages=len(rows),
         sheets=len(z),positive=int((z>1.e-12).sum()),first=a,last=b,delta=z.mean(),
         lo=lo,hi=hi,p_greater=pvalue(z,seed+1,49999),p_smaller=pvalue(-z,seed+1,49999),
         p_model="",side="",calibrated="")
    if mode=="head" and not raw:
        dist,gates=cg
        lower=(np.sum(dist<=z.mean())+1)/(N+1)
        upper=(np.sum(dist>=z.mean())+1)/(N+1)
        out.update(p_model=min(1.,2*min(lower,upper)),side="above" if lower>upper else "below",
                   calibrated=int(all(gates.values())))
    return out,rows


def run(dest,source):
    dest.mkdir(parents=True,exist_ok=False)
    main=[]
    for lang in SPECS:
        d=source/("01-"+lang)
        checks=json.loads((d/"checks.json").read_text())
        val=np.array([float(q["mean"]) for q in load(d/"sims.csv") if q["kind"]=="model"])
        assert len(val)==N
        cg=val,checks["controls"]
        for ver in ("ZL","IT"):
            plan=design(lang,ver)
            for mode,raw in [("head",False),("head",True),("tail",False),("whole",False)]:
                out,rows=measure(plan,lang,ver,mode,cg,raw)
                main.append(out)
                if not raw and mode=="head":
                    print(out)
                    save(dest/(lang+"-"+ver+".csv"),rows)
    save(dest/"results.csv",main)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
