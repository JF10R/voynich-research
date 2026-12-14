"""Positive tables for the missing-space problem, with complete segmentations."""
from spaces import *


def fill(bank,basis,seeds):
    t={k:set(v) for k,v in basis.items()}
    limit=len(t['U'])
    t['U']=set(seeds)
    costs={w:cheapest(w,n,t)[0] for w,n in bank.items()}
    # First take words with no decomposition. Then prefer restoring all
    # of the most expensive groups. Newly admitted units may help elsewhere.
    rank=sorted((w for w,z in costs.items() if z!=0),key=lambda w:(costs[w] is None,costs[w] or 0,w),
                reverse=True)
    t['U'].update(rank[:limit-len(seeds)])
    return {k:sorted(v) for k,v in t.items()}


def run():
    bank=cases()[0]['all-lines']
    for mode,name in [('fixed','outside_tokens'),('free','free_tokens')]:
        base=load(RES/'solutions'/('all-lines-'+name+'.json'))['table']
        seeds={w for w in bank if len(w)==1}
        best=10**4
        current=None
        # Try short U entries as stepping stones if the initial rule does
        # not already meet the certified limit for this set of P,S entries.
        floor=inspect(bank,base,name)[0]['tokens_lost']
        pool=[None]+sorted({w[i:i+n] for w in bank for i in range(len(w)) for n in (1,2,3)
                           if i+n<=len(w) and w[i:i+n] not in seeds},key=lambda v:(len(v),v))
        for v in pool:
            table=fill(bank,base,seeds|({v} if v else set()))
            report,rows=describe(bank,table,mode)
            if report['blanks']<best:
                best=report['blanks']
                print(mode,v,best,flush=True)
                current=(report,rows,table)
            if best<=floor:
                break
        report,rows,table=current
        dump(SPL/(mode+'-table.json'),dict(report=report,table=table))
        save(SPL/(mode+'-restored.csv'),rows,' '.join(rows[0]))
    validate()


if __name__=='__main__':
    run()
