"""Protocol 103. Model A B T / B A T. Fit without seeing the missing quadrant."""
from collections import Counter
from itertools import permutations,product
from pathlib import Path
import csv,hashlib,json,random,re
if not __debug__:
    raise RuntimeError("Run without -O")
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
RESULT=HERE/'resultats'


def save(path,rows,names):
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('w',encoding='utf8',newline='') as fh:
        w=csv.DictWriter(fh,names.split(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def dump(path,obj):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(obj,indent=2,sort_keys=True,ensure_ascii=False)+'\n',encoding='utf8')


def assignments(pair):
    """All (start, end, suffix) triples. Order of the pair is given."""
    x,y=pair
    if len(x)!=len(y) or sorted(x)!=sorted(y):
        return
    for n in range(2,len(x)+1):
        t=x[n:]
        for k in range(1,n):
            a,b=x[:k],x[k:n]
            if a!=b and b+a+t==y:
                yield a,b,t


def local(pair):
    x,y=pair
    dif=max((Counter(x)-Counter(y)).total(),(Counter(y)-Counter(x)).total())
    return dict(size_a=len(x),size_b=len(y),bag_gap=dif,swaps=len(list(assignments(pair))))


def fit(visible,flip):
    """visible has 3 or 4 consecutive pairs, in cyclic order."""
    need=len(visible)
    assert need in (3,4)
    triples=[list(assignments(pair[::-1] if flip else pair)) for pair in visible]
    for a,b,t in triples[0]:
        for b1,c,u in triples[1]:
            if b!=b1 or c==a or t!=u:
                continue
            for c1,d,v in triples[2]:
                if c!=c1 or d in (a,b) or t!=v:
                    continue
                if need==4 and (d,a,t) not in triples[3]:
                    continue
                yield a,b,c,d,t


def predict(visible,flips=(False,)):
    """Only 3 adjacent quadrants supplied. No lookup of target properties."""
    assert len(visible)==3
    predictions=set()
    for flip in flips:
        for a,b,c,d,t in fit(visible,flip):
            answer=(d+a+t,a+d+t)
            predictions.add(answer[::-1] if flip else answer)
    return predictions


def score(blocks,flips=(False,)):
    assert len(blocks)==4
    exact=sum(1 for f in flips for _ in fit(blocks,f))
    decisions=[]
    for i in range(4):
        guesses=predict(blocks[i+1:]+blocks[:i],flips)
        decisions.append(dict(omit=i+1,guesses=len(guesses),
                              forecast=' | '.join('/'.join(x) for x in sorted(guesses)),
                              hit=int(guesses=={blocks[i]})))
    return dict(complete=exact,three=sum(d['guesses']>0 for d in decisions),
                unique=sum(d['guesses']==1 for d in decisions),
                hits=sum(d['hit'] for d in decisions)),decisions


def shuffled(blocks,flips=(False,)):
    h=Counter()
    for order in permutations(blocks):
        for switch in product((False,True),repeat=4):
            p=tuple(x[::-1] if rev else x for x,rev in zip(order,switch))
            result,_=score(p,flips)
            h[result['hits']]+=1
    return [h[n] for n in range(5)]


def artificial(model,seed):
    rng=random.Random(seed)
    def random_piece():
        return ''.join(rng.choice('abcdefghijklmnoprstuv') for _ in range(rng.randrange(2,8)))
    pool=[]
    while len(pool)<8:
        x=random_piece()
        if x not in pool:
            pool.append(x)
    t=random_piece() if model=='suffix' else ''
    return tuple((pool[i]+pool[j]+t,pool[j]+pool[i]+t)
                 for i,j in ([(0,1),(2,3),(4,5),(6,7)] if model=='decoy'
                              else [(0,1),(1,2),(2,3),(3,0)]))
