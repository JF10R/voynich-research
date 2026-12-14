"""Grade first choices on within-ring and cross-page controls, preserve alternatives."""
from anneau98 import HERE, table, write, column, norm, wheel
from pathlib import Path
import sys
import json
import csv
from hashlib import sha256

XFER=[1,2,5,6,7,10,12,14,17,18,19,24,25,26,30,31,34]
MARKS={9:10,23:17,27:17}

def main(dest,deck):
    dest.mkdir()
    rows=[]
    scores={}
    c=column("ZL")
    w=[norm(t) for t in wheel()[0]]
    for j in [1,2]:
        key=json.loads((deck/f"key{j}.json").read_text())
        write(dest/f"key{j}.json",key)
        names=sorted(deck.glob(f"*{j}[123].png"))
        assert len(names)==6
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in names}
        rr=list(csv.DictReader((HERE/f"lectures/avis{j}.csv").read_text().splitlines()))
        assert [r["id"] for r in rr]==["%02d"%i for i in range(1,52)]
        for r in rr:
            t=key[r["id"]]
            n=int(t[-2:])
            fit=int(r["fit"])
            assert fit in [0,1,2] and r["note"] and None not in r
            first=key[r["first"]]
            second=key[r["second"]] if r["second"]!="-" else ""
            if t.startswith("R"):
                kind="wheel"
                exp=n
            elif n in XFER:
                kind="column"
                exp=w.index(c[n-1])+1
            else:
                kind="query" if n in MARKS else "other"
                exp=MARKS.get(n,"")
            rows.append(dict(reader=j,target=t,id=r["id"],task=kind,expected=exp,first=first,second=second,fit=fit,
                             correct=int(first==exp) if exp!="" else ""))
        rowsj=[p for p in rows if p["reader"]==j]
        controls={k:[p for p in rowsj if p["task"]==k] for k in ["wheel","column"]}
        assert all(len(r)==17 for r in controls.values())
        hits={k:sum(t["correct"] for t in z) for k,z in controls.items()}
        usable=hits["wheel"]>=13 and hits["column"]>=12
        queries={}
        for n,v in MARKS.items():
            r,=[p for p in rowsj if p["target"]=="C%02d"%n]
            w1,=[p for p in controls["wheel"] if p["expected"]==v]
            queries[n]=dict(test_ok=bool(usable and w1["correct"] and r["correct"] and r["fit"]),
                            wheel_first=w1["first"],first=r["first"],second=r["second"],fit=r["fit"],
                            elsewhere=[p["target"] for p in rowsj if p["target"].startswith("C") and
                                       p!=r and p["first"]==v])
        scores[j]=dict(n=hits,usable=usable,queries=queries)
        print(j,scores[j])
        scores[j]["image_sha256"]=hashes
    table(dest/"positions.csv",sorted(rows,key=lambda p:(p["target"],p["reader"])))
    write(dest/"scores.json",scores)

if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
