"""Require independent folio numbers for a second attestation, not independent witnesses."""
from cases import *
from optimize106 import *
ALT=OUT/'03-feuillets'


def repeat():
    data={}
    for ed in ('ZL','IT'):
        *lines,info=parse(ed)
        data[ed]={l.loc:l for l in lines if l.clean}
    exact={k:l for k,l in data['ZL'].items() if k in data['IT'] and l.words==data['IT'][k].words}
    assert len(exact)==917
    at={}
    for tag,group in [('both',exact),*data.items()]:
        fol=defaultdict(set)
        for l in group.values():
            for w in l.words:
                fol[w].add(l.folio)
        at[tag]=fol
    b=Counter(w for l in exact.values() for w in l.words)
    proven=[{'word':w,'count':b[w],**{t:' '.join(sorted(f[w])) for t,f in at.items()}} for w in sorted(b)]
    save(ALT/'provenance.csv',proven,'word count both ZL IT')
    groups={}
    for label,sets in [('two-strict',['both']),('two-editions',['ZL','IT'])]:
        groups[label]=Counter({w:n for w,n in b.items() if min(len(at[t][w]) for t in sets)>1})
    assert groups['two-strict']<=groups['two-editions']<=b
    return groups


def run():
    import cases
    cases.DST=ALT
    b=repeat()
    save(ALT/'sets.csv',(dict(sample=t,word=w,count=n) for t,z in b.items() for w,n in sorted(z.items())),
         'sample word count')
    r=[]
    full=[]
    for tag,bank in b.items():
        row,extra=cases.solve(tag,bank)
        r.append(row)
        full.extend(extra)
    save(ALT/'summary.csv',r,' '.join(r[0]))
    save(ALT/'proofs.csv',full,' '.join(full[0]))
    verify(ALT)


if __name__=='__main__':
    run()
