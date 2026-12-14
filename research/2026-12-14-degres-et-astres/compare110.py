"""Compare the announced tables on the previously observed equality classes."""
from layout import *
from capacities import allocation,check_capacity
DST=OUT/'03-lectures'
READS=['three','two','ZL','IT','GC']


def reduced(codes,labels):
    return {q:t for q,t in codes.items() if t in labels}


def smallest(codes,feasible):
    """Minimum class conflict when small, irreducible otherwise."""
    names=sorted(set(codes.values()))
    for n in range(1,min(3,len(names))+1):
        for s in itertools.combinations(names,n):
            if not feasible(reduced(codes,s)):
                return list(s),True
    rest=names.copy()
    for v in names:
        trial=[k for k in rest if k!=v]
        if not feasible(reduced(codes,trial)):
            rest=trial
    assert all(feasible(reduced(codes,set(rest)-{k})) for k in rest)
    return rest,len(rest)==4


def check_one(name,b,ed,classes,mode):
    codes=chosen(classes,ed)
    order=mode!='free'
    meta=dict(model=name,reading=ed,layout=mode)
    if order:
        def fit(d):
            return Constraints(b,d).find() is not None
        res=Constraints(b,codes)
        witness=res.find(witness=True)
        solution,degrees=witness if witness is not None else (None,{})
    else:
        def fit(d):
            return allocation(b,d) is not None
        solution=allocation(b,codes)
        degrees={}
    domains=[]
    examples=[]
    conflict=[]
    edits=[]
    core=[]
    certain=False
    fixed=None
    if solution is not None:
        if order:
            assert allocation(b,codes) is not None
            opts=res.domains()
            fixed=sum(len(v)==1 for v in opts.values())
            assert all(solution[c] in opts[c] for c in solution)
            for code in sorted(opts):
                domains.append(dict(**meta,code=code,locations=' '.join(q for q,v in codes.items() if v==code),
                             possible=''.join(opts[code]),unique=len(opts[code])==1))
            for s,blocks in b.groups.items():
                for seq in blocks:
                    for q in seq:
                        deg=degrees[q]
                        examples.append(dict(**meta,sign=SIGNS[s],locus=q,code=codes.get(q,''),
                                 degree=deg+1,planet=b.rules[s][deg]))
        else:
            for k in sorted(solution):
                domains.append(dict(**meta,code=k,locations=' '.join(q for q,v in codes.items() if v==k),
                            possible=solution[k],unique='example only'))
    else:
        core,certain=smallest(codes,fit)
        for k in core:
            same=[q for q,v in codes.items() if v==k]
            conflict.append(dict(**meta,code=k,locations=' '.join(same),minimum=int(certain)))
        for q,c in codes.items():
            # Outside one unsatisfiable core a single deletion cannot help.
            change=keep({r:x for r,x in codes.items() if q!=r})
            repaired=c in core and fit(change)
            edits.append(dict(**meta,code=c,freed=q,in_conflict=int(c in core),ok=int(repaired)))
    out=dict(**meta,recurring=len(set(codes.values())),links=len(codes),ok=int(solution is not None),
             core=len(core),minimum=int(certain) if core else '',forced='' if fixed is None else fixed,
             repaired=sum(x['ok'] for x in edits) if edits else '',witness=' '.join(core))
    return out,domains,examples,conflict,edits


def run():
    assert json.loads((OUT/'02-controles/ready.json').read_text())['eligible']
    info=check_capacity()
    dump(OUT/'02-controles/unordered.json',info)
    g,classes,_=read_blocks()
    summary,domains,examples,conflict,removal=[],[],[],[],[]
    for name,rules in active().items():
        normal=Board(g,rules)
        wide=Board(g,rules,True)
        for ed in READS:
            successes=[]
            for mode,b in [('free',normal),('sliding',wide),('marked',normal)]:
                outcome,data,examples_,errors,edits=check_one(name,b,ed,classes,mode)
                successes.append(outcome['ok'])
                if ed in READS[:2]:
                    print(name,ed,mode,outcome['ok'],outcome['forced'],outcome['witness'],outcome['repaired'],flush=True)
                summary.append(outcome)
                domains+=data
                examples+=examples_
                conflict+=errors
                removal+=edits
            assert successes==sorted(successes,reverse=True)
    save(DST/'summary.csv',summary)
    if domains:
        save(DST/'values.csv',domains)
    if examples:
        save(DST/'layouts.csv',examples)
    if conflict:
        save(DST/'conflicts.csv',conflict)
        save(DST/'repairs.csv',removal)


if __name__=='__main__':
    run()
