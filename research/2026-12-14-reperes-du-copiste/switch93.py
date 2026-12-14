"""Condition on a line's advance, including the sum of two exchangeable blanks."""
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
from statistics import mean
import sys
import numpy as np
from layout93 import data,raw_data,words,idword,save,dump,register,load
from pressure93 import place


@lru_cache(None)
def collect(eps):
    boxes,lines=data()
    raw=raw_data()[0]
    matches=defaultdict(list)
    for loc,k in lines.items():
        if not k["full"] or any("<!" in raw[q][loc]["raw"] for q in ("ZL","IT")):
            continue
        inside=[]
        items=k["items"]
        if any(x["sheet"]=="G4" for x in items):
            continue
        for b,c in zip(items,items[1:]):
            if c["after"]:
                inside=[]
                continue
            if not b["word"] or c["length"]<2 or not 1<=c["x"]-b["right"]<=77:
                continue
            key=words(b["word"])[-1],words(c["word"])[0]
            feasible=[(y,z) for edge,y,z in inside if edge==key and abs(z["width"]-c["width"])<=eps]
            if feasible:
                y,z=feasible[-1]
                role=place(c,lines)
                assert role in ("before","end","paragraph","ordinary")
                left=z["x"]-y["right"]
                right=c["x"]-b["right"]
                # Translate the intervening ink only. The last group keeps its position.
                mid=items[z["j"]-1:b["j"]]
                shift=right-left
                assert mid[0]==z and mid[-1]==b
                assert y["right"]+right==z["x"]+shift and b["right"]+shift+left==c["x"]
                old=items[-1]["right"]
                moved=items[:z["j"]-1]+[dict(t,x=t["x"]+shift,right=t["right"]+shift)
                                          for t in mid]+items[b["j"]:]
                assert old==moved[-1]["right"]
                for w in (1,50,192):
                    assert old+w>old+w//2 and moved[-1]["right"]+w>old+w//2
                entry=dict(sheet=c["sheet"],loc=loc,role=role,page=c["page"],section=c["section"],
                         hand=c["hand"],language=c["lang"],edge=" ".join(key),
                         left_id=z["id"],right_id=c["id"],left_word=z["word"],right_word=c["word"],
                         left_width=z["width"],right_width=c["width"],step=c["j"]-z["j"],
                         high=int(all(v["trust"]!="auto-placed" for v in (b,c,y,z))),
                         x1=y["right"],x2=c["x"],a=left,b=right)
                matches[role].append(entry)
            inside.append((key,b,c))
    taken={r["loc"] for r in matches["end"]}
    control={}
    for a in matches["ordinary"]:
        if a["loc"] not in taken and not lines[a["loc"]]["end"]:
            control[a["loc"]]=a
    matches["control"]=list(control.values())
    for kind in ("end","control","paragraph"):
        assert len(matches[kind])==len(set(t["loc"] for t in matches[kind]))
    return matches


def block(a):
    return tuple(a[k] for k in ("sheet","hand","section","language","step"))


def design(eps):
    q=collect(eps)
    target=q["end"]
    inner=q["control"]
    rows=target+inner
    assert len({r["loc"] for r in rows})==len(rows)
    codes=sorted(set(a["sheet"] for a in rows))
    where=np.array([codes.index(a["sheet"]) for a in rows])
    bins=defaultdict(list)
    for j,x in enumerate(inner,len(target)):
        bins[block(x)].append(j)
    wt=np.zeros((len(codes),len(rows)))
    dr=wt.copy()
    chosen=[]
    for i,r in enumerate(target):
        wt[where[i],i]=1
        opts=bins[block(r)]
        if opts:
            dr[where[i],i]=1
            dr[where[i],opts]-=1/len(opts)
            chosen.append(dict(id=r["right_id"],sheet=r["sheet"],lag=r["step"],
                       controls=" ".join(rows[k]["right_id"] for k in opts)))
    ret={}
    for name,w in (("end",wt),("additional",dr)):
        count=w[:,:len(target)].sum(1)
        mat=w[count>0]/count[count>0,None]
        assert np.allclose(mat.sum(1),1. if name=="end" else 0.)
        ret[name]=dict(mat=mat,n=int(count.sum()),labels=[c for i,c in enumerate(codes) if count[i]])
    return rows,codes,where,ret,chosen


def pvals(z,seed,draws):
    rng=np.random.default_rng(seed)
    flips=rng.choice([-1.,1.],size=(z.shape[-1],draws))
    null=z@flips
    truth=z.sum(-1)[...,None]
    plus=(1+(null>=truth-1.e-11).sum(-1))/(draws+1)
    minus=(1+(null<=truth+1.e-11).sum(-1))/(draws+1)
    return plus,minus


def controls(folder):
    folder.mkdir(exist_ok=False,parents=True)
    rows,codes,where,ret,_=design(25)
    assert len(collect(25)["end"])==77 and len(ret["end"]["labels"])==26
    assert len(collect(25)["before"])==2 and len(collect(50)["before"])==8
    rng=np.random.default_rng(930081)
    trials=2000
    varying=np.array([x["a"]!=x["b"] for x in rows])
    terminal=np.array([x["role"]=="end" for x in rows])
    draws=2999
    sim=[]
    decisions={}
    for many in (0,1):
        bias=many*rng.choice([-.1,.1],size=(trials,len(codes)))[:,where]
        for p in (.5,.9,.1,.7):
            prob=np.where(terminal,p,.5)[None,:]+bias
            z=((rng.random(prob.shape)<prob)-.5)*varying[None,:]
            for name,x in ret.items():
                vals=z@x["mat"].T
                g,l=pvals(vals,930374,draws)
                sim.append(dict(name=name,adverse=many,lines=x["n"],sheets=vals.shape[1],
                    trials=trials,flips=draws,prob=p,shorter=int((g<=.01).sum()),longer=int((l<=.01).sum())))
        for name,x in ret.items():
            d={r["prob"]:r for r in sim if r["name"]==name and r["adverse"]==many}
            decisions[name+str(many)]=dict(counts=x["n"]>=(60 if name=="end" else 40) and
                     len(x["labels"])>=(20 if name=="end" else 15),
                     calibration=max(d[.5]["shorter"],d[.5]["longer"])<=40 and
                         min(d[.9]["shorter"],d[.1]["longer"])>=1600)
    save(folder/"calibration.csv",sim)
    dump(folder/"gates.json",decisions)
    print(decisions)


def summary(items,eps,label):
    by=defaultdict(list)
    for r in items:
        by[r["sheet"]].append(r["a"]-r["b"])
    if not items:
        return dict(eps=eps,kind=label,n=0,sheets=0,raw="",ties="",share="",saving="")
    return dict(eps=eps,kind=label,n=len(items),sheets=len(by),
           raw=sum(r["a"]>r["b"] for r in items),ties=sum(r["a"]==r["b"] for r in items),
           share=mean(float(np.sign(x).mean()) for x in by.values())/2+.5,
           saving=mean(mean(x) for x in by.values()))


def sources(rows):
    boxes,_=data()
    pics,_=register()
    for ix,row in enumerate(rows):
        b=boxes[row["right_id"]]
        a=boxes[row["left_id"]]
        y=boxes[idword(a["loc"],a["j"]-1)]
        p=pics[b["image"]]
        x=max(y["x"]-20,0)
        t=max(a["y"]-60,0)
        w=min(b["right"]+40,p["width"])-x
        h=min(b["bottom"]+60,p["height"])-t
        reg=f"{x},{t},{w},{h}"
        yield dict(no=ix+1,loc=row["loc"],a=row["a"],b=row["b"],region=reg,oid=p["url"].split("/")[-5],
                   url=p["url"].replace("/full/full/",f"/{reg}/full/"),sha256=p["sha256"])


def observe(folder):
    folder.mkdir(parents=True,exist_ok=False)
    checks=[]
    main=[]
    details=[]
    for eps in (25,50):
        q=collect(eps)
        rows,_,_,ret,chosen=design(eps)
        save(folder/f"pairs-{eps}.csv",rows+q["paragraph"]+q["before"])
        save(folder/f"matches-{eps}.csv",chosen)
        filt=dict(end=q["end"],control=q["control"],paragraph=q["paragraph"],
                  exact=[u for u in q["end"] if u["left_word"]==u["right_word"]],
                  no_autoplaced=[u for u in q["end"] if u["high"]],
                  T=[u for u in q["end"] if u["sheet"].startswith("T")],
                  rest=[u for u in q["end"] if not u["sheet"].startswith("T")])
        for k,v in filt.items():
            checks.append(summary(v,eps,k))
        diff=np.array([r["a"]-r["b"] for r in rows])
        for name,m in ret.items():
            scores=m["mat"]@np.sign(diff)/2
            px=m["mat"]@diff
            for s,d,b in zip(m["labels"],scores,px):
                details.append(dict(eps=eps,kind=name,sheet=s,centered=d,saving=b))
            vals=pvals(scores,930719,49999)[0]
            rng=np.random.default_rng(930519)
            idx=rng.integers(len(scores),size=(49999,len(scores)))
            lo,hi=np.quantile(scores[idx].mean(1),[.005,.995])
            o=.5 if name=="end" else 0
            main.append(dict(eps=eps,kind=name,n=m["n"],sheets=len(scores),positive=int((scores>1e-10).sum()),
                       share_or_change=scores.mean()+o,lo=lo+o,hi=hi+o,saving=px.mean(),flip=vals))
    by=sorted(collect(25)["end"],key=lambda r:r["a"]-r["b"])
    save(folder/"views.csv",list(sources(by[:2]+by[-2:])))
    save(folder/"groups.csv",checks)
    save(folder/"main.csv",main)
    save(folder/"sheets.csv",details)


if __name__=="__main__":
    {"control":controls,"observe":observe}[sys.argv[1]](Path(sys.argv[2]))
