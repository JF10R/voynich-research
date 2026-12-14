"""Measure graphic resemblance, not a dictionary or a word-break decision."""
from pathlib import Path
from collections import defaultdict
from statistics import mean
import sys
import numpy as np
from border92 import save,dump,referent_voynich,Border,partners
from calibration92 import inventory,annotate,internal,strata,eligible,references,permute,bound


def describe(rows,style):
    results=[]
    for column in ("category","hand","lang","image"):
        for k in sorted({x[column] for x in rows}):
            v=[r for r in rows if r[column]==k and (column=="category" or r["category"]=="isolated")]
            if not v:
                continue
            results.append(dict(style=style,category=column,level=k,n=len(v),sheets=len({r["sheet"] for r in v}),
                   hits=sum(r["hit"] for r in v),T=mean(r["T"] for r in v),rate=mean(r["hit"] for r in v)))
    return results


def effect(rows,scope,style):
    scores=defaultdict(list)
    total=0
    controls=0
    links=[]
    for sheet,o,d in strata(rows,scope):
        total+=len(d)
        controls+=len(o)
        ref=np.array([[r["T"],r["hit"]] for r in o]).mean(0)
        for r in d:
            scores[sheet].append(np.r_[r["T"],r["hit"],ref])
            if scope=="all":
                links.append(dict(style=style,key=r["key"],sheet=sheet,T=r["T"],hit=r["hit"],
                                  ref_T=ref[0],ref_rate=ref[1],controls=" ".join(t["key"] for t in o)))
    detail=[]
    for sh,v in sorted(scores.items()):
        t,h,ref_t,ref_h=np.mean(v,0)
        detail.append(dict(style=style,scope=scope,sheet=sh,n=len(v),T=t,hit=h,ref_T=ref_t,ref_hit=ref_h,
                           delta=t-ref_t,delta_hit=h-ref_h))
    agg=dict(style=style,scope=scope,n=total,controls=controls,sheets=len(scores))
    for k in ("T","hit","ref_T","ref_hit","delta","delta_hit"):
        agg[k]=float(mean(row[k] for row in detail))
    for k in ("delta","delta_hit"):
        dif=np.array([row[k] for row in detail])
        agg["positive_"+k]=int((dif>1.e-12).sum())
        agg["p_"+k]=float(permute(dif,49999,92044))
    return agg,detail,links


def limit(rows,pool):
    usable=list(eligible(rows,pool))
    by=defaultdict(list)
    for r in usable:
        by[r["sheet"]].append(r)
    sheets=[]
    for k,v in sorted(by.items()):
        sheets.append(dict(sheet=k,n=len(v),hits=sum(r["hit"] for r in v),
                           rate=mean(r["hit"] for r in v),q=mean(r["q"] for r in v)))
    vals=[x["rate"] for x in sheets]
    qs=[x["q"] for x in sheets]
    cap=float(bound(mean(vals),mean(qs),len(sheets)))
    excluded=[r["key"] for r in rows if r["lang"] not in ("A","B") or
              (r["lang"],min(3,r["nl"]),min(3,r["nr"])) not in pool
              or len(pool[r["lang"],min(3,r["nl"]),min(3,r["nr"])])<30]
    assert len(excluded)+len(usable)==len(rows)
    return dict(n=len(usable),sheets=len(sheets),hits=sum(r["hit"] for r in usable),excluded=excluded,
                mean_hit=mean(vals),mean_sensitivity=mean(qs),rate_site=mean(r["hit"] for r in usable),
                empirical_min_cell=min(r["q"] for r in usable),
                conditional_cap=cap,excluded_fractions=[f for f in (.25,.50,1.) if cap<f]),sheets,usable


def run(folder):
    folder.mkdir(parents=True,exist_ok=False)
    base,lines=inventory()
    summary=[]
    results=[]
    blocks=[]
    links=[]
    report={}
    for style in ("group","eva"):
        model=Border(referent_voynich(style)[0])
        rows=[annotate(r,model,style) for r in base]
        save(folder/(style+"-sites.csv"),[r for r in rows if r["category"]!="alone"])
        summary.extend(describe(rows,style))
        for scope in ("all","face","one","photo"):
            a,b,d=effect(rows,scope,style)
            results.append(a)
            blocks.extend(b)
            links.extend(d)
        sel=[r for r in rows if r["category"]=="isolated"]
        one=[r for r in sel if r["n_breaks"]==1]
        params=[(r["sheet"],r["lang"],r["hand"]) for r in one]
        report[style]=dict(single_lines=len(one),partners=partners(model,one,params,49999,92315))
        if style=="group":
            pool=references(internal(lines,model,style))
            cap,items,eligible_sites=limit(sel,pool)
            save(folder/"bound-sheets.csv",items)
            save(folder/"bound-sites.csv",eligible_sites)
            report["bound"]=cap
    save(folder/"counts.csv",summary)
    save(folder/"matched.csv",results)
    save(folder/"pairs.csv",links)
    save(folder/"sheets.csv",blocks)
    dump(folder/"report.json",report)
    print(summary[:3],results[0],report,sep="\n")


if __name__=="__main__":
    run(Path(sys.argv[1]))
