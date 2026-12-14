"""Recover the boundaries of a known text in independently laid out rows."""
from hebrew118 import *

BASE=OUT/'01-ott'
def distance(a,b):
    v=list(range(len(b)+1))
    for i,(x,y) in enumerate(a):
        u=[i+1]
        for j,(p,q) in enumerate(b):
            u.append(min(v[j]+(x!=p)+(y!=q),v[j+1]+1,u[j]+1))
        v=u
    return v[-1]


def align(reference,rows):
    n=len(reference)
    costs={}
    @functools.cache
    def score(i,j,k):
        part=[pair for verse in reference[j:j+k] for pair in verse]
        return distance(rows[i],part)
    for singles in itertools.combinations(range(len(rows)),2*len(rows)-n):
        units=tuple(1 if i in singles else 2 for i in range(len(rows)))
        assert sum(units)==n
        j=0
        cost=0
        for i,k in enumerate(units):
            cost+=score(i,j,k)
            j+=k
        costs[units]=cost
    return costs


def run():
    meta=read(HOME/'ott113r.csv')
    verses=wlc('Ps')['Ps']
    assert all(verses[f'Ps.119.{i+1}'][0][0]==ALPHA[i//8] for i in range(176))
    ref=[[(s[0],len(s)) for s in verses[f'Ps.119.{j}']] for j in range(1,33)]
    observed=[list(zip(m['initials'],map(int,m['lengths']),strict=True)) for m in meta]
    costs=align(ref,observed)
    best=min(costs.values())
    fits=[k for k,v in costs.items() if v==best]
    truth=tuple(len(s['verses_observed'].split()) for s in meta)
    assert len(observed)==18 and sum(truth)==32 and len(costs)==3060
    assert [int(v) for m in meta for v in m['verses_observed'].split()]==list(range(1,33))
    check=[]
    i=0
    for k,(obs,m,n) in enumerate(zip(observed,meta,truth)):
        target=sum(ref[i:i+n],[])
        check.append(dict(row=k+1,automatic=m['htr_row'],verses=m['verses_observed'],
                predicted_n=' '.join(map(str,sorted({p[k] for p in fits}))),
                given=len(obs),reference=len(target),matches_first=int(obs[0][0]==target[0][0]),
                reference_first=target[0][0],automatic_first=obs[0][0],
                cost=distance(obs,target)))
        i+=n
    out=dict(verses=32,checked_initials=176,rows=len(observed),
             given=sum(len(r) for r in observed),reference=sum(len(r) for r in ref),
             initials=sum(x['matches_first'] for x in check),possibilities=len(costs),
             winners=len(fits),correct=truth in fits,actual=costs[truth],best=best,
             runners=sorted(set(costs.values()))[1],truth=truth)
    assert sum(x['cost'] for x in check)==costs[truth]
    write(BASE/'boundaries.csv',check)
    write(BASE/'costs.csv',[dict(cost=v,count=n) for v,n in sorted(Counter(costs.values()).items())])
    dump(BASE/'summary.json',out)
    print(out)


if __name__=='__main__':
    run()
