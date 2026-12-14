"""Check complete or partial table solutions. Standard library only."""
from proof import *
BASE=(OUT/'02-lectures',OUT/'03-feuillets')
RES=OUT/'04-constructions'


def cases():
    banks=defaultdict(dict)
    stats={}
    for src in BASE:
        for r in read(src/'sets.csv'):
            banks[r['sample']][r['word']]=int(r['count'])
        for r in read(src/'summary.csv'):
            stats[r['sample']]={k:int(x) for k,x in r.items() if k!='sample'}
    return banks,stats


def inspect(bank,table,goal):
    assert list(sorted(table))==['P','S','U']
    u,p,s=[set(table[k]) for k in 'UPS']
    assert all(x.isalpha() and x.isascii() and x.islower() for r in (u,p,s) for x in r)
    assert all(len(table[k])==len(set(table[k])) for k in table)
    left=[]
    many=[]
    for w,n in sorted(bank.items()):
        options=(1 if w in u else 0)+sum(w[:t] in p and w[t:] in s for t in range(1,len(w)))
        if not options:
            left.append(w)
        if options>1:
            many.append(w)
    peak=max(map(len,(u,p,s)))
    size=len(u)+len(p)+len(s)
    missing=len(left)
    loss=sum(bank[w] for w in left)
    if goal in ('size','sum_min'):
        assert not left
    elif goal.startswith('free_'):
        assert size<=414
    else:
        assert goal.startswith('outside_') and peak<=138
    costs=dict(size=peak,sum_min=size,outside_types=missing,outside_tokens=loss,free_types=missing,free_tokens=loss)
    return (dict(U=len(u),P=len(p),S=len(s),types_lost=missing,tokens_lost=loss,ambiguous=len(many),
                 achieved=costs[goal]),left)


def checks():
    bank={'a':1,'ax':2,'ba':1,'bc':3,'abc':2}
    all_table={'U':['a','ax'],'P':['b','a','ab'],'S':['a','bc','c','x']}
    counts,left=inspect(bank,all_table,'size')
    assert counts['achieved']==4 and counts['ambiguous']==2 and not left
    damaged=dict(all_table,S=['a','bc','x'])
    counts,left=inspect(bank,damaged,'outside_tokens')
    assert counts['achieved']==3 and left==['bc']
    bad=[(damaged,'size'),(dict(all_table,U=['a','a','ax']),'size'),
         (dict(all_table,P=['','a','ab']),'size'),(dict(all_table,S=['a','bc','c','x',' ']),'sum_min')]
    for tbl,goal in bad:
        try:
            inspect(bank,tbl,goal)
        except AssertionError:
            continue
        raise RuntimeError('invalid table accepted')


def confirm(report=True):
    checks()
    banks,stats=cases()
    results=[]
    for path in sorted((RES/'solutions').glob('*.json')):
        d=load(path)
        tag,goal=d['sample'],d['goal']
        measured,lost=inspect(banks[tag],d['table'],goal)
        assert lost==d['absent'] and measured==d['observed']
        lo=stats[tag][goal]
        assert measured['achieved']>=lo
        results.append(dict(sample=tag,goal=goal,lower=lo,**measured,
                            gap=measured['achieved']-lo,file=path.relative_to(RES).as_posix()))
    assert results
    if report:
        assert read(RES/'summary.csv')==[{k:str(v) for k,v in r.items()} for r in results]
    else:
        save(RES/'summary.csv',results,' '.join(results[0]))
    print(len(results),'verified table sets,',sum(r['gap']==0 for r in results),'certified optima')


if __name__=='__main__':
    confirm()
