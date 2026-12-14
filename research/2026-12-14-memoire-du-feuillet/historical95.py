"""Collect full traces and clean, cross-edition counterexamples."""
from possible95 import *
from cases91 import tokens


def mapping(group,version):
    # Iterate the same prose field family as the original loader.
    locs=defaultdict(list)
    for loc,q in raw_data()[0][version].items():
        if q["kind"].startswith("P"):
            locs[q["page"]].append(loc)
    table={}
    for r in design(group,version):
        names=locs[r["page"]]
        for j,k in enumerate(r["raw"]):
            loc=names[k-1]
            table[r["page"],j]=loc
    return table


def metadata(group,version,reader):
    plan=design(group,version)
    sources=mapping(group,version)
    raw=raw_data()[0][version]
    records={}
    for meta in plan:
        name=meta["page"]
        for i,j,w,a,b,cache,options,ok in events(meta["data"],reader):
            loc=sources[name,i]
            src=raw[loc]
            txt=src["raw"]
            t,interrupt=tokens(txt,"strict")
            whole=all(t) and t==meta["data"][i] and "<!" not in txt
            # The common stratum is deliberately much stricter than the primary target.
            item=dict(group=group,edition=version,sheet=meta["sheet"],hand=meta["hand"],
                      section=meta["section"],page=name,loc=loc,line=src["line"],index=j+1,
                      previous=a,word=w,following=b,clean=int(whole),pass_main=int(ok),
                      requirements=" ".join(f"{v}:{p}" for v,p in options),
                      pass_free=int(any(p in cache for _,p in reader.reasons(w,a,b,True))),
                      usual=int(all(c in reader.signs for c in F.SIGNES.findall(w))))
            records[loc,j]=item
    return records


def allwords(group,v):
    out=defaultdict(Counter)
    for page in design(group,v):
        for l in page["data"]:
            out[page["page"]].update(l)
    return out


def select(group,records,reader,broad,raw):
    ca,cb=[allwords(group,x) for x in ("ZL","IT")]
    boxes=register()[1]
    images=register()[0]
    locs=set()
    for (loc,j),a in records["ZL"].items():
        b=records["IT"].get((loc,j))
        if not (b and b["clean"] and a["clean"] and len(a["word"])>=4):
            continue
        u,v=[tokens(raw[k][loc]["raw"],"strict") for k in ("ZL","IT")]
        if u!=v:
            continue
        assert all(a[k]==b[k] for k in ("word","previous","following","page"))
        p=a["page"]
        w=a["word"]
        options=ca[p]+cb[p]
        options[w]-=2
        assert options[w]>=0
        other={pr for source,n in options.items() if n for pr in prefixes(source)}
        result={}
        for name,r in (("both",reader),("all",broad)):
            opts=r.reasons(w,a["previous"],a["following"],True)
            valid=any(pr in r.known or pr in other for _,pr in opts)
            result.update({name:int(valid),name+"_requires":" ".join(f"{s}:{pr}" for s,pr in opts),
                name+"_usual":int(all(t in r.signs for t in F.SIGNES.findall(w)))})
        key=loc+".w"+str(j+1)
        scan=dict(trust="",image="",region="",url="")
        if key in boxes and boxes[key]["eva"]==w:
            x=boxes[key]
            pic=images[x["image"]]
            l,t,q,h=x["ink"]
            l=max(0,l-145)
            t=max(0,t-62)
            rect=",".join(map(str,[l,t,min(pic["width"],q+145)-l,min(pic["height"],h+62)-t]))
            scan.update(trust=x["trust"],image=pic["url"].split("/")[-5],region=rect,
                        url=pic["url"].replace("/full/full/",f"/{rect}/full/"))
        yield dict(group=group,sheet=a["sheet"],hand=a["hand"],section=a["section"],page=p,
                 loc=loc,ZL=a["line"],IT=b["line"],index=j+1,previous=a["previous"],word=w,
                 following=a["following"],pass_ZL=a["pass_main"],pass_IT=b["pass_main"],**result,**scan)


def histories(dest):
    dest.mkdir(exist_ok=False,parents=True)
    raw=raw_data()[0]
    every=Permissive([w for g in "AB" for k in ("ZL","IT") for w in stock(g,k)])
    rows=[]
    ranks=[]
    cases=[]
    for g in SPECS:
        rec={}
        exact=Permissive(stock(g))
        joint=Permissive(stock(g)+stock(g,"IT"))
        for v in ("ZL","IT"):
            rec[v]=metadata(g,v,exact)
            for mode in ("pass_main","pass_free"):
                seq=list(rec[v].values())
                missing=[r for r in seq if not r[mode]]
                ranks.append(dict(group=g,reading=v,mode=mode,n=len(seq),impossible=len(missing),
                    types=len(set(x["word"] for x in missing)),sheets=len(set(x["sheet"] for x in missing)),
                    repeats=sum(i>1 for i in Counter(x["word"] for x in missing).values()),
                    usual=sum(r["usual"] for r in missing)))
            rows.extend(seq)
        test=list(select(g,rec,joint,every,raw))
        for entry in test:
            assert entry["all"]>=entry["both"]>=max(entry["pass_ZL"],entry["pass_IT"])
        for mode in ("both","all"):
            missing=[x for x in test if not x[mode]]
            ranks.append(dict(group=g,reading="strict",mode=mode,n=len(test),impossible=len(missing),
                types=len(set(x["word"] for x in missing)),sheets=len(set(x["sheet"] for x in missing)),
                repeats=sum(i>1 for i in Counter(x["word"] for x in missing).values()),
                usual=sum(x[mode+"_usual"] for x in missing)))
        cases.extend(test)
    save(dest/"population.csv",rows)
    save(dest/"strict.csv",cases)
    save(dest/"limits.csv",ranks)
    for row in ranks:
        print(row)


if __name__=="__main__":
    histories(Path(sys.argv[1]))
