"""Independently parse IT and check integer dual certificates without compiling a solver."""
from pathlib import Path
import re,hashlib,json,csv
from collections import defaultdict,Counter
from itertools import pairwise

D=Path(__file__).resolve().parent
ROOT=D.parents[1]
SRC=ROOT/"voynich_20261028/data/IT2a-n.txt"
SPLIT=D.parent/"2026-12-12-initiales-masquees/resultats/01-inventaire/split.json"
B=D/"resultats/02-bornes"
C=D/"resultats/01-calibration"

def csvrows(path):
    with path.open() as f:
        return list(csv.DictReader(f))

def pinned(p,expected):
    raw=p.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==expected
    return raw

def corpus():
    data=pinned(SRC,"7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5")
    sets=json.loads(pinned(SPLIT,"95ca26b3da049277cfca7414cc985ad8c755b6e26a99fd1f0bf9ec4b5c9b5f12"))
    records=defaultdict(lambda:defaultdict(list))
    alphabet="TKPFCSJIRE"
    seqs="cth ckh cph cfh ch sh iii ii eee ee".split()
    def encode(w):
        out=""
        while w:
            for code,v in zip(alphabet,seqs,strict=True):
                if w.startswith(v):
                    out+=code
                    w=w[len(v):]
                    break
            else:
                out+=w[0];w=w[1:]
        return out
    for raw in data.decode("latin1").splitlines():
        if raw.startswith("<f") and "." not in raw.split(">")[0]:
            page=raw[1:raw.index(">")]
            meta=dict(re.findall(r"\$(\w)=(.)",raw))
            continue
        if not raw.startswith("<f") or ">" not in raw:
            continue
        ident,text=raw.split(">",1)
        if "<@H=" in text:
            meta["H"]=text[text.index("<@H=")+4]
        if not ident.endswith("P0") or page=="f49v" or meta.get("L") not in ["A","B"] or meta.get("H")!="1":
            continue
        loc=ident[1:].split(",")[0]
        t=re.sub(r"<![^>]*>|<@H=.>","",text).strip().removesuffix("<$>")
        if not re.fullmatch("[a-z]+([.][a-z]+){3,}",t):
            continue
        parts=list(map(encode,t.split(".")))
        mark=parts[0][0]
        if mark not in "dy":
            continue
        sheet=meta["Q"]+meta["B"]
        phase,=[i for i,k in enumerate(("fit","test")) if sheet in sets[k]]
        s="".join(parts[2:])
        records[phase,page,sheet][mark].append((-len(s),loc,s))
    samples=[]
    for (phase,page,sheet),v in sorted(records.items()):
        for a,b in zip(sorted(v["d"]), sorted(v["y"])):
            n=min(-a[0],-b[0])
            samples.append((str(phase),page,sheet,a[1],b[1],a[2][:n],b[2][:n],str(n)))
    compare=[tuple(row[k]for k in ("part","page","sheet","loc_a","loc_b","left","right","n"))
             for row in csvrows(B/"sites.csv") if row["plan"]=="IT-1-dy-units"]
    assert samples==compare
    return samples

def verify_dual(x,f,g,cost):
    # No finite penalty in this verification. Forbidden assignments are absent.
    p,u,v=x
    assert sorted(p)==list(range(len(g))) and len(u)==len(v)==len(f)==len(g)
    assert all(isinstance(z,int)for z in u+v)
    for i,a in enumerate(f):
        assert a!=g[p[i]] and u[i]+v[p[i]]==cost(a,g[p[i]])
        for j,b in enumerate(g):
            if a!=b:
                assert u[i]+v[j]>=cost(a,b)
    return sum(u)+sum(v)

def validate(t,subset):
    alpha=t["alphabet"]
    n=len(alpha)
    assert alpha=="".join(sorted(set("".join(x[5]+x[6] for x in subset))))+"!?"
    def counts(index):
        c=Counter(u for x in subset for u in pairwise(x[index]))
        return [[c[a,b]for b in alpha]for a in alpha]
    a,b=counts(5),counts(6)
    assert a==t["a"] and b==t["b"]
    identity=sum(x*y for s,r in zip(a,b)for x,y in zip(s,r))
    assert identity==t["identity"]
    domain=list(range(n))
    w={}
    values=iter(t["local"])
    for i in domain:
        for j in domain:
            if i==j: continue
            def cost(g,h):
                return a[i][g]*b[j][h]+a[g][i]*b[h][j]
            w[i,j]=cost(i,j)+verify_dual(next(values),[x for x in domain if x!=i],
                                         [x for x in domain if x!=j],cost)
    assert next(values,None) is None
    upper=verify_dual(t["outer"],domain,domain,lambda i,j:w[i,j])//2
    assert upper==t["upper"]<identity
    row,=[r for r in csvrows(B/"bounds.csv") if r["plan"]=="IT-1-dy-units" and r["block"]==t["block"]]
    assert list(map(int,[row[k]for k in ("sheets","pairs","length","identity","upper","lead","proved")]))==[
           len({t[2]for t in subset}),len(subset),sum(int(t[7])for t in subset),identity,upper,identity-upper,1]
    return dict(block=t["block"],pairs=len(subset),assignments=len(w)+1,identity=identity,upper=upper)

def main():
    if not __debug__:
        raise RuntimeError("Do not use -O")
    packets=corpus()
    result=[]
    for t in json.loads((B/"witness.json").read_text()):
        key={"fit":"0","test":"1","all":"01"}[t["block"]]
        result.append(validate(t,[v for v in packets if v[0] in key]))
    assert len(result)==3
    trials=csvrows(C/"trials.csv")
    for line in csvrows(C/"control.csv"):
        rows=[r for r in trials if (r["language"],r["kind"])==(line["language"],line["case"])]
        assert len(rows)==int(line["n"])
        assert sum(int(q["raw"])>int(q["ceiling"]) for q in rows)==int(line["strict"])
        for flag in ("free","moved"):
            wins=[int(q[flag+"_score"])>int(q["eval_id"]) for q in rows]
            actual=[5*int(q[flag+"_count"])>=4*int(q["n_test"]) for q in rows]
            assert sum(wins)==int(line[flag+"_advantage"])
            assert sum(x and y for x,y in zip(wins,actual))==int(line[flag+"_recovered"])
    assert json.loads((C/"gates.json").read_text())==dict(moved=False,free=False,strict=False)
    print(json.dumps(dict(primary=result,trials=len(trials)),indent=2))

if __name__=="__main__":
    main()
