"""All necessary prefix clauses, with tight and checkable disjoint packing."""
from budget95 import *


def rank(row):
    return len(row),tuple(sorted(row))


def distribute(rows):
    witnesses={}
    for ident,r in sorted(rows.items()):
        # OR of ANDs. Every possible choice of one unmet requirement per branch
        # gives a clause, satisfied by the presence of at least one listed word.
        for picked in product(*(sorted(d.items()) for d in r.values())):
            union=frozenset().union(*(x for _,x in picked))
            assert union
            detail=" ".join(f"{w}={p}" for w,(p,_) in zip(r,picked))
            witnesses.setdefault(union,(ident,detail))
    return witnesses


def reduce_clauses(clauses):
    result=set()
    queues=defaultdict(list)
    for row in sorted(clauses,key=rank):
        assert row
        if not any(w<=row for token in row for w in queues[token]):
            result.add(row)
            queues[min(row)].append(row)
    return result


def example(family):
    pool=set(family)
    chosen=set()
    rounds=[]
    while pool:
        pool=reduce_clauses(pool)
        unit={min(w) for w in pool if len(w)==1}
        chosen.update(unit)
        rows=sorted((w for w in pool if len(w)>1),key=rank)
        rights=defaultdict(set)
        for j,w in enumerate(rows):
            for token in w:
                rights[token].add(j)
        best={frozenset(v):k for k,v in sorted(rights.items())}
        keep=set()
        for w in sorted(best,key=lambda w:(-len(w),tuple(sorted(w)))):
            if not any(w<=a for a in keep):
                keep.add(w)
        use={best[v] for v in keep}
        rounds.append(dict(step=len(rounds)+1,forced=len(unit),total=len(chosen),
                           other_requirements=len(rows),words=len(rights),remaining=len(use)))
        assert not rows or len(use)<len(rights)
        pool={row&use for row in rows}
    assert all(not row.isdisjoint(chosen) for row in family)
    return chosen,rounds


def packing(family):
    left=reduce_clauses(family)
    proof=[]
    while left:
        def key(row):
            return sum(not row.isdisjoint(d) for d in left),rank(row)
        best=min(left,key=key)
        proof.append(best)
        left={u for u in left if best.isdisjoint(u)}
    assert len(set().union(*proof))==sum(map(len,proof))
    return proof


def run(dest):
    base,vocab,rows,info=common()
    clauses=distribute(rows)
    chosen,rounds=example(clauses)
    low=packing(clauses)
    assert len(low)==len(chosen)
    assert all(meets(row,chosen) for row in rows.values())
    out=[]
    for i,clause in enumerate(low,1):
        k,rule=clauses[clause]
        present=chosen&clause
        assert len(present)==1
        out.append(dict(number=i,**info[k],branch=rule,alternatives=len(clause),
                        supply=min(present),donors=" ".join(sorted(clause))))
    dest.mkdir(exist_ok=False,parents=True)
    save(dest/"certificate.csv",out)
    save(dest/"steps.csv",rounds)
    fixed,pool=bank(base|chosen,set())
    locked=[]
    for k,r in rows.items():
        w=info[k]["word"]
        win=next(a for a,d in r.items() if all(chosen&s for s in d.values()))
        use=" ".join(sorted(set(min(s&chosen) for s in r[win].values())))
        locked.append(dict(id=k,precursor=win,used=use,added_word=int(w in chosen)))
    save(dest/"unlocked.csv",locked)
    assert not base&chosen and chosen<=vocab
    fields=dict(base=len(base),added=len(chosen),total=len(base)+len(chosen),pool=len(vocab-base),
        sites=len(rows),types=len(set(x["word"] for x in info.values())),unique_clauses=len(clauses),
        minimal=len(reduce_clauses(clauses)),lower_sites=len(set(t["id"] for t in out)),
        affected_pages=len(set(t["page"] for t in out)),  # pages of the lower-bound witness only
        single_clause_count=sum(len(u)==1 for u in clauses),
        printed_targets=sum(w in {x["word"] for x in info.values()} for w in chosen),
        covered_by_direct=sum(x["added_word"] for x in locked))
    dump(dest/"summary.json",fields)
    print(fields)


if __name__=="__main__":
    run(Path(sys.argv[1]))
