"""Separate physical space saved from a hypothetical response to an obstacle."""
import csv
import math
import sys
from itertools import combinations, product
from collections import Counter, defaultdict
from fractions import Fraction
from statistics import median

from data89 import create, read, table, digest, dump, register, HOME
from frame import OUT
from evaluate89 import inference
from sample import plans, PAT


def line_data():
    return {l.loc:l for ls in plans("ZL-char")for l in ls}


def role(line,i):
    if i==1 or i-1 in line.breaks:
        return "resume"
    if i in line.breaks:
        return "draw"
    return "end" if i==len(line.words) else "body"


def width(k):
    r=register()[1][k]["ink"]
    return r[2]-r[0]


def centers(k):
    loc,i=k.rsplit(".w",1)
    reg=register()[1]
    left=reg.get(f"{loc}.w{int(i)-1}")
    right=reg.get(f"{loc}.w{int(i)+1}")
    if left and right and left["image"]==right["image"]==reg[k]["image"]:
        a,b=left["ink"][2],right["ink"][0]
        x,_,y,_=reg[k]["ink"]
        if -12<=x-a<=105 and -12<=b-y<=105:
            return ((b+y)-(a+x))/2
    return None


def control(out):
    lines=line_data()
    reg=register()[1]
    pool=defaultdict(list)
    for l in lines.values():
        for i,w in enumerate(l.words,1):
            k=f"{l.loc}.w{i}"
            if (not w or len(w)<3 or role(l,i)!="body" or PAT.search(w)
                    or sum(c in "ktpf" for c in w)!=1 or k not in reg or reg[k]["eva"]!=w):
                continue
            pool[l.sheet,l.page,l.hand,w].append(k)
    opts=defaultdict(list)
    for s,p,h,w in pool:
        if w.startswith("o")and (s,p,h,w[1:])in pool:
            opts[s].append((s,p,h,w))
    rows=[]
    for s,choices in sorted(opts.items()):
        t=min(choices,key=lambda x:digest(("89:"+"|".join(x)).encode()))
        s,p,h,w=t
        long=pool[t]
        short=pool[s,p,h,w[1:]]
        a=median(map(width,long))
        b=median(map(width,short))
        rows.append(dict(sheet=s,page=p,hand=h,word=w,long=" ".join(long),short=" ".join(short),
                         full=a,reduced=b,ratio=b/a))
    x=[r["ratio"]for r in rows]
    good=sum(q<1 for q in x)
    med=median(x)
    summary=dict(options=sum(map(len,opts.values())),sheets=len(x),direction=good,median_ratio=med,
                 reversed_larger=sum(1/q>1 for q in x),
                 self_equal=sum(r["full"]/r["full"]==1 for r in rows),
                 passed=len(x)>=20 and good>=.70*len(x) and med<=1/1.05)
    assert summary["reversed_larger"]==good and summary["self_equal"]==len(x)
    table(out/"controls.csv",rows)
    dump(out/"controls.json",summary)
    print(summary)


def pools(scope,restrict="all"):
    g=defaultdict(list)
    lines=line_data()
    for r in read(OUT/"02-inventaire/eligible.csv"):
        k=r["id"]
        loc=k.rsplit(".w",1)[0]
        place=role(lines[loc],int(r["pos"]))
        if place=="resume" or (restrict in ("inner","centers") and place!="body"):
            continue
        if restrict=="it" and r["it_same_position"]!="1":
            continue
        keys=("section","hand","type","prefix","suffix",scope)
        g[tuple(r[n] for n in keys)].append(dict(**r,place=place))
    return [v for _,v in sorted(g.items()) if len({r["inserted"] for r in v})==2]


def physical(out):
    result={}
    csv_rows=[]
    for idx,tag in enumerate(("all","inner","it","centers")):
        groups=pools("page",tag)
        values=[]
        for group in groups:
            medians={}
            rows=[]
            for label in "10":
                w=[]
                for r in group:
                    if r["inserted"]!=label:
                        continue
                    wid=r["id"]
                    d=centers(wid) if tag=="centers" else width(wid)
                    if d is None:
                        continue
                    rows.append(dict(plan=tag,sheet=r["sheet"],page=r["page"],hand=r["hand"],
                            id=wid,eva=r["eva"],inserted=label,place=r["place"],width=d))
                    w.append(d)
                if w:
                    medians[label]=median(w)
            if len(medians)==2:
                f=medians["1"]/medians["0"]
                values.append((group[0]["sheet"],math.log(f)))
                csv_rows.extend(dict(**r,ratio=round(f,6)) for r in rows)
        estimate=inference(values,89600+idx)
        result[tag]=dict(**estimate,candidates=len(groups),shorter=sum(d<0 for _,d in values),
                         measured=sum(r["plan"]==tag for r in csv_rows))
    table(out/"width.csv",csv_rows)
    dump(out/"width.json",result)
    print("material",result["all"])


def discrete(strata):
    # Integer coefficients. Conditioning on the sum in each cell yields independent
    # Fisher noncentral hypergeometric factors under a common conditional odds ratio.
    count=Counter({0:1})
    for n,a,e in strata:
        ways={k:math.comb(a,k)*math.comb(n-a,e-k)
              for k in range(max(0,a+e-n),min(a,e)+1)}
        assert sum(ways.values())==math.comb(n,e)
        new=Counter()
        for i,v in count.items():
            for k,b in ways.items():
                new[i+k]+=v*b
        count=new
    return count


def assess(strata,observed=None):
    c=discrete(strata)
    total=sum(c.values())
    tilted={k:4**k*n for k,n in c.items()}
    cutoff=next((s for s in sorted(c) if 40*sum(t for k,t in c.items()if k>=s)<=total),None)
    region=[k for k in c if cutoff is not None and k>=cutoff]
    size=sum(c[k]for k in region)/total
    power=sum(tilted[k]for k in region)/sum(tilted.values())
    assert size<=.025
    return dict(min=min(c),max=max(c),minimum_p=c[max(c)]/total,critical=cutoff,
                size=size,power_OR4=power,perfect_upper_pass=max(c)in region,
                null_mean=sum(k*n for k,n in c.items())/total,observed=observed,
                tail=None if observed is None else sum(n for k,n in c.items()if k>=observed)/total,
                coeff={str(k):str(n) for k,n in sorted(c.items())})


def margins(out):
    a=[(4,1,1),(5,2,3),(6,4,2)]
    paths=[list(combinations(range(n),e)) for n,d,e in a]
    brute=Counter(sum(sum(x<d for x in chosen)for chosen,(n,d,e)in zip(one,a)) for one in product(*paths))
    assert discrete(a)==brute
    large=assess([(2,1,1)]*64,64)
    assert large["power_OR4"]>.99 and large["tail"]==2**-64
    results=dict(control=dict(brute=sum(brute.values()),coeff=dict(brute),
                               fair_size=large["size"],planted_power=large["power_OR4"],
                               perfect=large["tail"]))
    cases=[]
    for scope in ("page","sheet","hand"):
        strata=[]
        seen=0
        sheets=set()
        for i,group in enumerate(pools(scope)):
            edge=[r for r in group if r["place"]!="body"]
            if not 0<len(edge)<len(group):
                continue
            case=(len(group),sum(int(r["inserted"])for r in group),len(edge))
            strata.append(case)
            seen+=sum(int(r["inserted"])for r in edge)
            for r in group:
                sheets.add(r["sheet"])
                cases.append(dict(scope=scope,group=i,sheet=r["sheet"],hand=r["hand"],page=r["page"],
                                  id=r["id"],text=r["eva"],position=r["place"],inserted=r["inserted"]))
        z=assess(strata,seen)
        ok=z["power_OR4"]>=.80 and len(sheets)>=10 and scope=="page"
        results[scope]=dict(**z,groups=len(strata),sheets=len(sheets),sites=sum(n for n,a,e in strata),
                            edges=sum(e for n,a,e in strata),usable=ok)
        print(scope,{k:v for k,v in results[scope].items() if k not in ("coeff",)})
    table(out/"positions.csv",cases)
    dump(out/"position.json",results)


if __name__=="__main__":
    mode,folder=sys.argv[1:]
    out=create(folder)
    if mode=="control":
        control(out)
    elif mode=="actual":
        import json
        assert json.loads((out.parent/"10-etalon"/"controls.json").read_text())["passed"]
        physical(out)
        margins(out)
    else:
        raise ValueError(mode)
