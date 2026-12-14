"""Observable consequences of a fixed walk around seventeen positions."""
from pathlib import Path
import sys
import csv
import random
import itertools as it
from collections import Counter,defaultdict
import re
import json

HERE=Path(__file__).resolve().parent
DATA=HERE.parents[1]/"voynich_20261028"/"data"
N=17
VIEWS={"ZL":"ZL3b-n.txt","IT":"IT2a-n.txt"}

def write(dest,obj):
    with dest.open("x") as f:
        json.dump(obj,f,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)
        f.write("\n")

def table(dest,rows):
    with dest.open("x",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

def book(ed):
    raw={}
    for s in (DATA/VIEWS[ed]).read_text().splitlines():
        m=re.fullmatch(r"<(f66r\.\d+|f57v\.3),\S+>\s+(.*)",s)
        if m:
            raw[m.group(1)]=re.sub(r"<![^>]+>","",m.group(2)).strip()
    return raw

def column(ed):
    d=book(ed)
    return [d["f66r."+str(i)] for i in range(16,50)]

def wheel():
    a=book("ZL")["f57v.3"].split(".")
    assert len(a)==68
    return [a[i:i+N] for i in range(0,len(a),N)]

def norm(x,extra=False):
    if extra and x=="@195;":
        return "@172;"
    return {"I":"c","e":"c","p":"f","@169;v":"@169;","[d:j]":"d"}.get(x,x)

def perms():
    for a,b in it.product(range(N),range(1,N)):
        yield a,b,[(a+b*i)%N for i in range(N)]

def pinned():
    return [(a,b,f) for a,b,f in perms() if f[4]==9 and f[11]==16]

def overlap(goal,column):
    # Longest common subsequence, with a witness of indices.
    cells=[[] for _ in range(len(column)+1)]
    for i,t in enumerate(goal):
        prev=cells
        cells=[[]]
        for j,x in enumerate(column):
            opt=[prev[j+1],cells[-1]]
            if t==x:
                opt.append(prev[j]+[[i+1,j+1]])
            cells.append(max(opt,key=len))
    return cells[-1]

def report(w,c):
    rows=[]
    counts=[Counter() for _ in range(5)]
    winners=[{} for _ in counts]
    for a,b,f in perms():
        g=[w[i] for i in f]
        lcs=overlap(g,c)
        yes=[[j+1 for j in [2*i,2*i+1] if c[j]==x] for i,x in enumerate(g)]
        results=[[i+1 for i,x in enumerate(z) if x==g[i]]
                 for z in (c[::2],c[1::2],c[:N],c[N:])]
        results.append([i+1 for i,u in enumerate(yes) if u])
        if not rows:
            counts.append(Counter())
            winners.append({})
        for j,r in enumerate(results+[lcs]):
            counts[j][len(r)]+=1
            if len(r)>winners[j].get("score",-1):
                winners[j]=dict(start=a+1,step=b,score=len(r),witness=r,order=g)
        rows.append((a,b,f,results))
    for h,best in zip(counts,winners):
        best["ties"]=h[best["score"]]
        assert sum(h.values())==272
    fixed,=[x for x in rows if x[2][4]==9 and x[2][11]==16]
    values=Counter(w)&Counter(c)
    return dict(unordered_ceiling=sum(values.values()),missing=dict(Counter(w)-values),
                fixed=dict(stations=[i+1 for i in fixed[2]],even=fixed[3][1],odd=fixed[3][0],
                           either=fixed[3][-1],odd_except_pins=sorted(set(fixed[3][0])-{5,12})),
                maximum=dict(zip(["odd","even","first","last","either","subsequence"],winners)))

def layout(c,k):
    if k==2:
        return [(i,i+N) for i in range(N)]
    return [((2*i+k)%34,(2*i+k+1)%34) for i in range(N)]

def repeats(a):
    return [[i+1,j+1] for i,j in it.combinations(range(len(a)),2) if a[i]==a[j]]

def cipher(w,c,anchors=(8,22)):
    out=[]
    for k in range(3):
        ij=layout(c,k)
        u=[tuple(c[i] for i in pair) for pair in ij]
        aa,bb=[next(i for i,p in enumerate(ij) if j in p) for j in anchors]
        strict=[]
        loose=[]
        pinned=[]
        deficits=Counter()
        for a,b,f in perms():
            test=[w[i] for i in f]
            errors=[(i+1,j+1) for i,j in it.combinations(range(N),2) if (test[i]==test[j])!=(u[i]==u[j])]
            record={"first_station":a+1,"step":b,"pins_sent_to":[f[aa]+1,f[bb]+1]}
            if not errors:
                loose.append(record)
                if f[aa]==9 and f[bb]==16:
                    strict.append(record)
            if f[aa]==9 and f[bb]==16:
                pinned.append(dict(record,equality_errors=errors))
            deficits[len(errors)]+=1
        out.append(dict(type=["pairs","rotated_pairs","halves"][k],pair_repeats=repeats(u),
                        wheel_repeats=repeats(w),n_valid_maps=len(loose),n_distinct_pairs=len(set(u)),
                        first_maps=loose[:3],n_maps_with_pins=len(strict),pinned=pinned,
                        error_histogram=dict(deficits)))
    return out

def controls(w,quarters):
    rows=[]
    for i,q in enumerate(quarters):
        for j,r in enumerate(quarters):
            if i==j:
                continue
            x=sum(a==b for a,b in zip(q,r))
            y=sum(norm(a)==norm(b) for a,b in zip(q,r))
            rows.append(dict(source=i+1,target=j+1,literal=x,pooled=y))
            assert x>=13 and y==17
    rng=random.Random(980139)
    truth=pinned()[0][2]
    injected=[v for idx in truth for v in (w[idx],rng.choice(w))]
    v=report(w,injected)
    assert len(v["fixed"]["odd_except_pins"])==15
    assert v["maximum"]["subsequence"]["score"]==17
    x=list(injected)
    for j in [0,8,13,14]:
        x[2*j],x[2*j+1]=x[2*j+1],x[2*j]
    assert report(w,x)["maximum"]["either"]["score"]==17
    k=list(range(len(set(w))))
    rng.shuffle(k)
    code={t:divmod(n,4) for t,n in zip(sorted(set(w)),k)}
    z=[v for ix in truth for v in code[w[ix]]]
    y=cipher(w,z)[0]
    distinct=cipher(list(range(N)),list(range(34)))[0]
    assert y["n_maps_with_pins"]==1 and distinct["n_valid_maps"]==272
    # A twofold collision anywhere can always be put on another one,
    # by solving two linear equations in a field.
    outcomes=Counter()
    for i,j in it.combinations(range(N),2):
        partial=[x for x in range(N) if w[x]=="r"]
        outcomes[sum(sorted([p[i],p[j]])==partial for a,b,p in perms())]+=1
    assert outcomes=={2:136}
    return dict(real_quarters=rows,positive_pairs=y,no_collisions=distinct,
                injected_unseen_positions=v["fixed"]["odd_except_pins"],
                reversed_inside_four_pairs=17,one_collision_maps=dict(outcomes))

def main(dest):
    dest.mkdir()
    quarters=wheel()
    col=column("ZL")
    c=[norm(x) for x in col]
    w=[norm(x) for x in quarters[0]]
    write(dest/"controls.json",controls(w,quarters))
    trials={f"literal_Q{i+1}":(q,col) for i,q in enumerate(quarters)}
    s=w.copy()
    s[11]="s"
    trials.update(pooled=(w,c),s_in_12=(s,c),more_permissive=(s,[norm(x,True) for x in col]))
    results={k:report(q,z) for k,(q,z) in trials.items()}
    write(dest/"transfer.json",results)
    rows=[]
    tr=results["pooled"]["fixed"]
    for i,j in enumerate(tr["stations"]):
        rows.append(dict(pair=i+1,station=j,wheel=w[j-1],odd_locus=f"f66r.{16+2*i}",
                         odd=col[2*i],even=col[2*i+1],pin=int(i in [4,11]),
                         hit_odd=int(i+1 in tr["odd"]),hit_either=int(i+1 in tr["either"])))
    table(dest/"positions.csv",rows)
    keys={"ZL_r":cipher(w,col),"ZL_s":cipher(s,col),"IT_column_literal_uncertainties_distinct":
          cipher(w,["unknown"+str(i) if t=="?" else t for i,t in enumerate(column("IT"))]),
          "alternative_second_mark":cipher(w,col,(8,26))}
    write(dest/"pairs.json",keys)
    print("Pinned",tr)
    for k,res in results.items():
        print(k,res["unordered_ceiling"],[q["score"] for q in res["maximum"].values()])
    for k,res in keys.items():
        print(k,[(q["pair_repeats"],q["n_valid_maps"],q["n_maps_with_pins"]) for q in res])

if __name__=="__main__":
    main(Path(sys.argv[1]))
