"""Retrospective denominators for positive series. No ranks, pixels or guesses."""
from pathlib import Path
from collections import Counter
import csv,sys
from controls90 import apply_readings
from match90 import sources,keys,series,documented,Gallery
HERE=Path(__file__).resolve().parent

def rows(book,reference):
    src="supplement.csv" if book=="fi" else "external.csv"
    checked={v["item"] for v in sources("hash-"+src)}
    data=[r for r in sources(src) if r["book"]==book and r["status"]=="available" and r["item"] in checked]
    if reference=="fi":
        apply_readings(data,book)
    return data

def audit(run,book,targets):
    data=rows(book,book)
    gs={}
    for b in targets:
        target=rows(b,book)
        gs[b]=Gallery(target,series(target),None)
    known={g.keys(i) for g in gs.values() for i in g.starts if all(g.keys(i))}
    status=Counter()
    for i in series(data):
        key=keys(data,i)
        if not all(key):
            status["missing"]+=1
        elif book=="fi" and any(int(x)<=4 or 70<=int(x)<=74 for x in key):
            status["prior"]+=1
        elif key not in known:
            status["no_documented_sequence"]+=1
        else:
            status["positive"]+=1
    if book=="fi":
        for r in data:
            if r["match"] and (int(r["match"])<=4 or 70<=int(r["match"])<=74):
                r["match"]=""
    cases=documented(data,gs)
    with (HERE/"resultats-complets"/(run+".csv")).open() as f:
        stored=[v["query"] for v in csv.DictReader(f) if v["method"]=="cls"]
    assert [data[i]["item"]for i,_ in cases]==stored
    return dict(query=book,witnesses="+".join(targets),images=len(data),windows=sum(status.values()),
                incomplete=status["missing"],prior=status["prior"],
                no_documented_sequence=status["no_documented_sequence"],
                positive_overlapping=status["positive"],retained_disjoint=len(cases))
if __name__=="__main__":
    reports=[audit("pilot","jac",["m652"]),audit("reserved","nap",["m652","jac"]),audit("transfer","fi",["ox"])]
    f=csv.DictWriter(sys.stdout,list(reports[0]),lineterminator="\n")
    f.writeheader()
    f.writerows(reports)
