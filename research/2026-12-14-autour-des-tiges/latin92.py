"""Pair two prospective readings by position, never by outcome or letter."""
from pathlib import Path
from collections import Counter
import re
import sys
from border92 import (load,save,dump,HERE,referent_latin,norm,Border,
                      contrast,weighted_bootstrap,partners)


def readings(book,side):
    rows=load(HERE/"lectures"/(book+"-"+side+".csv"))
    for i,x in enumerate(rows,2):
        x.update(line=i,scan=int(x["scan"]),y=int(x["y"]),left=norm(x["left"]),right=norm(x["right"]))
        assert x["kind"] in {"I","S","X"} and x["y"]>0
        if x["kind"]!="X":
            assert all(re.fullmatch("[a-z]+",x[k]) for k in ("left","right")),x
    return rows


def bijection(book,rows,other):
    def candidates(a,b):
        return [[j for j,y in enumerate(b) if x["scan"]==y["scan"] and abs(x["y"]-y["y"])<=8]
                for x in a]
    f=candidates(rows,other)
    g=candidates(other,rows)
    selected={}
    for i,u in enumerate(f):
        if len(u)==1 and g[u[0]]==[i]:
            selected[i]=u[0]
    done=set(selected.values())
    assert len(done)==len(selected)
    for i,j in list(selected.items())+[(i,None) for i in range(len(f)) if i not in selected]+[
        (None,j) for j in range(len(g)) if j not in done]:
        r,s=(rows[i] if i is not None else {}),(other[j] if j is not None else {})
        if not r or not s:
            match="ambiguous" if (r and f[i]) or (s and g[j]) else "unpaired"
        elif "X" in (r["kind"],s["kind"]):
            match="X"
        elif r["kind"]!=s["kind"]:
            match="disagree"
        elif (r["left"],r["right"])==(s["left"],s["right"]):
            match="complete"
        elif (r["left"][-1],r["right"][0])==(s["left"][-1],s["right"][0]):
            match="edges"
        else:
            match="class_only"
        scan=(r or s)["scan"]
        record=dict(book=book,scan=scan,match=match)
        for side,x in zip("ab",(r,s)):
            for key in ("line","y","left","right","kind"):
                record[side+"_"+key]=x.get(key,"")
        yield record


def classify(model,data,scope):
    for r in data:
        if r["kind"]=="X":
            continue
        l,h=r["left"],r["right"]
        yield dict(scope=scope,line=r["line"],scan=r["scan"],y=r["y"],left=l,right=h,kind=r["kind"],
                   a=l[-1],b=h[0],word_match=model.has_word(l,h),T=model.score(l[-1],h[0]))


def inspect(model,book):
    a,b=[readings(book,c) for c in "ab"]
    pairs=list(bijection(book,a,b))
    assert sum(bool(x["a_line"]) for x in pairs)==len(a)
    assert sum(bool(x["b_line"]) for x in pairs)==len(b)
    choices={"a":a,"b":b}
    for key,m in (("complete",{"complete"}),("edges",{"complete","edges"})):
        choices[key]=[a[r["a_line"]-2] for r in pairs if r["match"] in m]
    meta={k:dict(votes=Counter(t["kind"] for t in data),views=len({t["scan"] for t in data}))
          for k,data in choices.items()}
    counts=Counter(x["match"] for x in pairs)
    stats=dict(by_scope=meta,matching=counts,paired=sum(bool(x["a_line"] and x["b_line"]) for x in pairs))
    scored=[]
    for k,d in choices.items():
        q=list(classify(model,d,k))
        scored.extend(q)
        for only_unknown in (False,True):
            use=[r for r in q if not only_unknown or not r["word_match"]]
            i,s=([x["T"] for x in use if x["kind"]==c] for c in "IS")
            meta[k]["no_whole_in_training" if only_unknown else "all"]=contrast(i,s)
    primary=[x for x in scored if x["scope"]=="complete"]
    ci=weighted_bootstrap(primary,9999,92033)
    stats["bootstrap"]=ci
    positive=[x for x in primary if x["kind"]=="I"]
    p=partners(model,positive,[book]*len(positive),9999,92034)
    stats["partners"]=p
    m=meta["complete"]["all"]
    stats["edge_pass"]=bool(m["nI"]>=15 and m["nS"]>=25 and ci["views"]>=10 and m["auc"]>=.70
                           and ci["lower"]>.5 and all(meta[x]["all"]["auc"]>.5 for x in "ab"))
    stats["partner_pass"]=bool(p["n"] and p["gain"]>0 and p["p"]<=.05)
    return pairs,scored,stats


def run(folder):
    folder.mkdir(parents=True,exist_ok=False)
    model=Border(referent_latin())
    save(folder/"reference.csv",model.table())
    catalogue=load(HERE.parent/"2026-12-14-manuscrits-apparentes/catalogues/external.csv")
    report=dict(training=model.meta)
    for book,prefix in (("oxford","apul"),("londres","bl")):
        ids={int(r["catalogue"]):r for r in catalogue if r["book"]==prefix}
        matched,classified,stats=inspect(model,book)
        for r in matched:
            item=ids[r["scan"]]
            r.update(folio=item["label"],url=item["url"])
        save(folder/(book+"-pairs.csv"),matched)
        save(folder/(book+"-judgements.csv"),classified)
        report[book]=stats
        print(book,stats["matching"],stats["by_scope"]["complete"],stats["bootstrap"],stats["partners"])
    report["edge_pass"]=all(report[b]["edge_pass"] for b in ("oxford","londres"))
    report["partner_pass"]=all(report[b]["partner_pass"] for b in ("oxford","londres"))
    dump(folder/"report.json",report)


if __name__=="__main__":
    run(Path(sys.argv[1]))
