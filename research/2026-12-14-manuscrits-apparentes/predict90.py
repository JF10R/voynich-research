"""Freeze recto-only decisions, then test the two unused faces without reselection."""
from pathlib import Path
from collections import Counter, defaultdict
from itertools import combinations
import argparse
import csv
import json
from math import factorial, prod
import numpy as np

from controls90 import save
from match90 import PLANTS, predict, galleries, read


def blocks(rows):
    sheets = defaultdict(list)
    for i,r in enumerate(rows):
        sheets[r["match"]].append(i)
    assert len(rows) == 52 and len(sheets) == 26
    assert all(len(pair) == 2 for pair in sheets.values())
    return sheets


def pairs(rows):
    physical = dict.fromkeys(tuple(t) for t in blocks(rows).values())
    for a,b in physical:
        yield a,b,"sheet"
    for i,(r,t) in enumerate(zip(rows,rows[1:])):
        if int(r["label"][:-1])+1 == int(t["label"][:-1]) and r["match"][0] == t["match"][0]:
            yield i,i+1,"bound"


def require_all(data):
    from acquire90 import sources
    for key,g in data.items():
        assert len(g.rows) == sum(t["book"]==key and t["status"]=="available" for t in sources())
    assert len(data)==8


def choose(cache, path):
    rectos, q = read("yale",cache,["search"])
    gs = galleries(q, PLANTS, cache, "cls")
    require_all(gs)
    report = []
    for a,b,order in pairs(rectos):
        book,start = predict(gs,a,b)
        x,y = rectos[a],rectos[b]
        g = gs[book]
        ns = len(g.rows)
        source = g.rows[start:start+4]
        r1,r3 = int(g.ranks[a,start]),int(g.ranks[b,start+2])
        report.append(dict(order=order,a=a,b=b,r1=x["label"],r2=y["label"],sheet1=x["match"],
                           sheet2=y["match"],hand1=x["part"],hand2=y["part"],book=book,start=start,
                           first=source[0]["item"],second=source[1]["item"],third=source[2]["item"],
                           fourth=source[3]["item"],size=ns,rank1=r1,rank3=r3,
                           visible_pass=int(10*max(r1,r3)<=ns)))
    save(path / "locked.csv", report)
    stats = [dict(book=b,items=len(gs[b].rows),windows=len(gs[b].starts)) for b in PLANTS]
    save(path / "libraries.csv", stats)
    print("all windows",sum(t["windows"] for t in stats))
    print(Counter(t["order"] for t in report), Counter(t["book"] for t in report))
    print("visible pass",sum(t["visible_pass"] for t in report))


def randomizations(rows, n=19999, seed=90408):
    rng = np.random.default_rng(seed)
    groups = defaultdict(list)
    for sheet,(left,right) in blocks(rows).items():
        assert rows[left]["part"]==rows[right]["part"]
        groups[(sheet[0], rows[left]["part"])].append((left,right))
    mapping = np.tile(np.arange(len(rows)), (n+1,1))
    description = []
    for (q,h),pairs0 in sorted(groups.items()):
        left,right = np.array(pairs0).T
        # One shared permutation per trial for the two leaves of a physical sheet.
        perm = rng.permuted(np.tile(np.arange(len(left)), (n,1)), axis=1)
        mapping[1:,left] = left[perm]
        mapping[1:,right] = right[perm]
        description.append(dict(quire=q,hand=h,count=len(left),
                                sheets=" ".join(rows[i]["match"] for i in left)))
    assert np.all(np.sort(mapping,axis=1)==np.arange(len(rows)))
    return mapping,description


def disjoint(passed):
    return any({x["r1"], x["r2"]}.isdisjoint({y["r1"], y["r2"]}) and
               {x[k] for k in ("first","second","third","fourth")}.isdisjoint(
                  {y[k] for k in ("first","second","third","fourth")}) for x,y in combinations(passed,2))


def reveal(cache, path):
    with (path/"locked.csv").open(encoding="utf8") as f:
        frozen = list(csv.DictReader(f))
    held, q = read("yale",cache,["held"])
    gs = galleries(q, PLANTS, cache, "cls")
    require_all(gs)
    mapping, strata = randomizations(held)
    save(path/"exchange.csv",strata)
    summaries,results=[],[]
    for order in ("sheet","bound","union"):
        counts = np.zeros(len(mapping),int)
        matches = []
        seen = set()
        for row in frozen:
            if row["order"] != order and order!="union":
                continue
            a,b = int(row["a"]),int(row["b"])
            if (a,b) in seen:
                assert order == "union"
                continue
            seen.add((a,b))
            assert held[a]["label"] == row["r1"][:-1] + "v" and held[b]["label"] == row["r2"][:-1] + "v"
            g,start = gs[row["book"]],int(row["start"])
            assert [row[k] for k in ("first","second","third","fourth")] == [r["item"] for r in g.rows[start:start+4]]
            n = len(g.rows)
            assert n == int(row["size"])
            x = g.ranks[mapping[:,a],start+1]
            y = g.ranks[mapping[:,b],start+3]
            success = (int(row["visible_pass"])==1) & (10*x<=n) & (10*y<=n)
            counts += success
            if success[0]:
                matches.append(row)
            if order != "union":
                results.append(dict(row,v1=held[a]["label"],v2=held[b]["label"],
                                    rank2=int(x[0]),rank4=int(y[0]),pass2=int(10*x[0]<=n),
                                    pass4=int(10*y[0]<=n),both=int(10*max(x[0],y[0])<=n),
                                    all_four=int(success[0])))
        extreme = int((counts[1:]>=counts[0]).sum())
        p = (1 + extreme)/len(counts)
        hist = {int(k):int(v)for k,v in sorted(Counter(counts[1:]).items())}
        summaries.append(dict(order=order,cases=len(seen),all_four=int(counts[0]),disjoint=disjoint(matches),
                              p=p,at_least=extreme,replicates=len(counts)-1,
                              shuffled_mean=round(float(counts[1:].mean()),6),
                              histogram=hist,threshold_met=bool(order!="union" and p<=.025 and disjoint(matches))))
    save(path/"observed.csv",results)
    with (path/"test.json").open("x",encoding="utf8") as f:
        json.dump(dict(possible_permutations=prod(factorial(r["count"]) for r in strata),
                       fixed_sheets=sum(r["count"]==1 for r in strata),summaries=summaries),f,indent=2)
        f.write("\n")
    for s in summaries:
        print(s["order"],s["cases"],s["all_four"],s["p"],s["threshold_met"])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("stage", choices=("choose","reveal"))
    p.add_argument("cache", type=Path)
    p.add_argument("path", type=Path)
    args = p.parse_args()
    args.path.mkdir(exist_ok=True,parents=True)
    (choose if args.stage == "choose" else reveal)(args.cache, args.path)
