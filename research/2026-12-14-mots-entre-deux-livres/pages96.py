"""Descriptive check after seeing f46r. Reconcile existing anchors by panel.
No new ranking or significance test. A French paragraph is not a leaf.
"""
import json
from collections import Counter
from conditions96 import vm,viandier,bridges,ED

def index(pairs,book):
    records=list(pairs.values())
    if book=="Voynich":
        p=lambda row: str(row).split(".")[0]
        seq={w:r for w,r in pairs.items() if r['why'] in ('no following','short','keep')}
    else:
        p=str
        seq=pairs
    def count(sub):
        k=Counter((p(r['H']),p(r['S'])) for r in sub)
        return dict(anchors=len(sub),panel_pairs=len(k),unordered_pairs_together=sum(n*(n-1)//2 for n in k.values()),
            multiplicities={n:list(k.values()).count(n) for n in sorted(set(k.values()))})
    return dict(total_doublets=len(records),in_scope=count(list(seq.values())),
                primary=count([r for r in seq.values()if r["why"]=="keep"]),
                cells=[dict(origin=h,target=s,entries=[dict(anchor=w,first=r['H'],second=r['S'],status=r['why'],common_next=bool(r["x"]==r["y"])if r["why"]=="keep"else None)
                    for w,r in seq.items() if (p(r['H']),p(r['S']))==(h,s)])
                  for (h,s),n in sorted(Counter((p(r['H']),p(r['S']))for r in seq.values()).items()) if n>1])
if __name__=="__main__":
    a={ed:index(bridges(vm(ed,"strict")),"Voynich")for ed in ED}
    # Do not emit published witness text. Their unit is an editorial paragraph.
    for body in [False,True]:
        r=index(bridges(viandier(body)[0],True),"Viandier")
        a["witness_body" if body else "witness_full"]={k:v for k,v in r.items() if k!="cells"}
    print(json.dumps(a,indent=2))
