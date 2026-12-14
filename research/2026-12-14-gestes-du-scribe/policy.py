"""Exact tests of the narrow common-writing-policy prediction. See ORDRE.md B."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from math import comb, prod
import sys

from data89 import create, dump, table
from space import discrete
from sample import plans


def matched(partitions, common, order):
    groups=defaultdict(list)
    for part,lines in zip(("fit","test"),partitions):
        for l in lines:
            for i,w in enumerate(l.words):
                if not w or len(w)==1 or sum(w.count(c) for c in 'tkTKfpFP')!=1:
                    continue
                for tall in 'tk':
                    separate=tall+"C" if order=="front" else "C"+tall
                    for overlap,mask in enumerate((separate,tall.upper())):
                        if mask not in w:
                            continue
                        pre,post=w.split(mask)
                        if not pre and not post:
                            continue
                        first=i==0 or i in l.breaks
                        last=i+1==len(l.words) or i+1 in l.breaks
                        pos="start" if first else "end" if last else "body"
                        key=(l.group,l.section,l.hand,l.page,pre,post,pos)
                        groups[key].append(dict(sheet=l.sheet,half=part,word=f"{l.loc}.w{i+1}",
                            units=w,complete=int(l.loc in common),t=int(tall=="t"),crossed=overlap))
    return groups


def count(groups,keep):
    cells=[]
    used=[]
    for key,g in sorted(groups.items()):
        x=[r for r in g if keep(r)]
        if len({r["t"]for r in x})!=2 or len({r["crossed"]for r in x})!=2:
            continue
        assert len({(r["sheet"],r["half"])for r in x})==1
        n,a,e=len(x),sum(r["t"]for r in x),sum(r["crossed"]for r in x)
        y=sum(r["crossed"]*r["t"]for r in x)
        cells.append((n,a,e,y,x[0]["sheet"]))
        group,section,hand,page,pre,post,pos=key
        used.extend(dict(gid=len(cells),group=group,section=section,hand=hand,page=page,
                         pre=pre,post=post,role=pos,**r)for r in x)
    return cells,used


def doubled(c,k):
    below=sum(v for i,v in c.items()if i<=k)
    above=sum(v for i,v in c.items()if i>=k)
    return below,above,min(sum(c.values()),2*min(below,above))


def tails(c,k):
    n=sum(c.values())
    low,high,both=doubled(c,k)
    reject=[i for i in c if 80*doubled(c,i)[2]<=n]
    def mass(w):
        return sum(w[i]for i in reject)/sum(w.values())
    size=mass(c)
    assert size<=.0125
    up=mass({i:t*(4**(i-min(c)))for i,t in c.items()})
    down=mass({i:t*(4**(max(c)-i))for i,t in c.items()})
    return dict(p_low=low/n,p_high=high/n,p=both/n,p4=min(1,4*both/n),
                size=size,power_four=up,power_quarter=down,
                powered=int(min(up,down)>=.8))


def flips(residuals):
    # Exact symmetry check, not a second randomization of the tokens.
    r=Counter({Fraction():1})
    for value in residuals:
        new=Counter()
        for x,m in r.items():
            new[x+value]+=m
            new[x-value]+=m
        r=new
    observed=abs(sum(residuals))
    assert sum(r.values())==2**len(residuals)
    return sum(t for i,t in r.items()if abs(i)>=observed)/sum(r.values())


def describe(cells):
    strata=[c[:3]for c in cells]
    c=discrete(strata)
    y=sum(v[3]for v in cells)
    assert sum(c.values())==prod(comb(n,e)for n,a,e in strata)
    assert y in c
    expected=sum(Fraction(a*e,n)for n,a,e in strata)
    assert expected==Fraction(sum(i*f for i,f in c.items()),sum(c.values()))
    resid=defaultdict(Fraction)
    for n,a,e,v,s in cells:
        resid[s]+=v-Fraction(a*e,n)
    r=list(resid.values())
    report=dict(strata=len(cells),words=sum(n for n,a,e in strata),sheets=len(r),
        t_total=sum(a for n,a,e in strata),crossed=sum(e for n,a,e in strata),
        observed=y,expected=float(expected),minimum=min(c),maximum=max(c),**tails(c,y),
        pos=sum(v>0 for v in r),zero=sum(v==0 for v in r),neg=sum(v<0 for v in r),
        flip_p=flips(r))
    return report,dict(null={str(k):str(v) for k,v in c.items()},
                       sheet_residual={s:str(v)for s,v in resid.items()})


def controls():
    st=[(4,1,1),(5,2,3),(6,4,2),(3,1,2)]
    brute=Counter()
    for sample in product(*(combinations(range(n),e)for n,a,e in st)):
        brute[sum(sum(v<a for v in chosen) for chosen,(_,a,_) in zip(sample,st))]+=1
    assert brute==discrete(st)
    check=discrete([(2,1,1)]*64)
    assert check=={i:comb(64,i)for i in range(65)}
    for k in (0,64):
        x=tails(check,k)
        assert x["p"]==2**-63 and min(x["power_four"],x["power_quarter"])>.99
    assert tails(check,32)["p"]==1 and flips([1]*8)==2**-7
    return dict(enumerated=sum(brute.values()),coefficients=dict(brute),
                extreme_64=x,balanced_p=tails(check,32)["p"])


def run(out):
    parts={e:plans(e) for e in ("ZL","IT")}
    lookup=[{l.loc:(l.words,l.breaks) for lines in p for l in lines}for p in parts.values()]
    common={k for k,(w,b) in lookup[0].items() if all(w) and lookup[1].get(k)==(w,b)}
    rows=[]
    archive={}
    full={}
    for ed,p in parts.items():
        for order in ("front","back"):
            groups=matched(p,common,order)
            for lot,keep in [("all",lambda r:True),("fit",lambda r:r["half"]=="fit"),
                             ("test",lambda r:r["half"]=="test"),("shared",lambda r:r["complete"])]:
                cells,used=count(groups,keep)
                row,detail=describe(cells)
                key=ed+"-"+order+"-"+lot
                if used:
                    table(out/(key+".csv"),used)
                if lot=="all":
                    full[ed,order]=row
                rows.append(dict(edition=ed,order=order,sample=lot,**row))
                archive[key]=detail
    decision={}
    for order in ("front","back"):
        vals=[full[e,order]for e in parts]
        eligible=all(r["powered"] and r["sheets"]>=10 for r in vals)
        aligned=len({r["observed"]>r["expected"]for r in vals})==1
        decision[order]=dict(eligible=eligible,aligned=aligned,
                         reject=eligible and aligned and all(r["p4"]<=.05 for r in vals))
    table(out/"results.csv",rows)
    dump(out/"counts.json",archive)
    dump(out/"decision.json",dict(matching_complete_lines=len(common),orders=decision))


if __name__=="__main__":
    out=create(sys.argv[2])
    if sys.argv[1]=="control":
        dump(out/"reference.json",controls())
    elif sys.argv[1]=="actual":
        controls()
        run(out)
    else:
        raise ValueError(sys.argv[1])
