"""Compare against exhaustive toy layouts. Recover hidden rulers with many and few constraints."""
from layout import *
DEST=OUT/'02-controles'


def independent(nodes,n):
    # Directly interleave all blocks at all 30 offsets. Cyclic shifts
    # and flipped lists change the locus order, not the assigned degrees.
    nslots=sum(map(len,nodes))
    assert nslots==n
    all_orders=[]
    for line in nodes:
        v=[]
        for seq in (line,line[::-1]):
            for i in range(len(seq)):
                v.append(seq[i:]+seq[:i])
        all_orders.append(v)
    for chosen in itertools.product(*all_orders):
        for p in itertools.permutations(range(len(chosen))):
            flat=sum((chosen[i] for i in p),[])
            for i in range(n):
                yield flat[i:]+flat[:i]


def toy():
    rand=random.Random(110011)
    cases=0
    answers=0
    details=[]
    for widths in [(2,3),(3,3),(2,2,3),(4,1,3),(5,2),(4,4)]:
        n=sum(widths)
        seq=list(range(n))
        arms=[]
        start=0
        for w in widths:
            arms.append(seq[start:start+w])
            start+=w
        for slide in [False,True]:
            pattern=''.join(rand.choice('SJMV') for _ in seq)
            labels=[a.copy() for a in arms]
            labels[0][1]=GAP
            board=Board({0:labels},{0:pattern},slide)
            possible=set()
            variants=[labels]
            if slide:
                x=[z for z in labels[0] if z!=GAP]
                variants=[[x[:i]+[GAP]+x[i:]]+labels[1:] for i in range(len(x))]
            for v in variants:
                for order in independent(v,n):
                    d=dict(zip(order,pattern))
                    possible.add(tuple(d[k] for k in seq if k!=1))
            for j in range(90):
                code=keep({z:rand.randrange(1,6) for z in seq if z!=1})
                obj=Constraints(board,code)
                good=0
                truth={c:set() for c in code.values()}
                for values in possible:
                    candidate=dict(zip([z for z in seq if z!=1],values))
                    target={c:candidate[q] for q,c in code.items()}
                    if all(candidate[q]==target[c] for q,c in code.items()):
                        good+=1
                        for k,val in target.items():
                            truth[k].add(val)
                assert (obj.find(witness=True) is not None)==bool(good)
                assert {k:set(v) for k,v in obj.domains().items()}==truth
                cases+=1
                answers+=bool(good)
            details.append(dict(widths=widths,labels=pattern,slide=slide,unique=len(possible)))
    return dict(cases=cases,compatible=answers,details=details)


def make(board,rng,kind,pattern):
    degrees={}
    values={}
    for s,nodes in board.groups.items():
        order=list(range(len(nodes)))
        rng.shuffle(order)
        off=rng.randrange(30)
        for i in order:
            locs=nodes[i].copy()
            if rng.getrandbits(1):
                locs.reverse()
            first=rng.randrange(len(locs))
            for x in locs[first:]+locs[:first]:
                degrees[x]=off
                values[x]=board.rules[s][off]
                off=(off+1)%30
    assert len(degrees)==300
    codes={}
    truth={}
    if kind=='dense':
        parts=[f'u{i:02d}' for i in range(56)]
        rng.shuffle(parts)
        books={p:parts[i*8:i*8+8] for i,p in enumerate(ASTRA)}
        codes=keep({q:rng.choice(books[p]) for q,p in values.items() if q!=GAP})
        truth={k:values[q] for q,k in codes.items()}
    else:
        free=defaultdict(list)
        for q,v in values.items():
            if q!=GAP:
                free[v].append(q)
        for i,times in enumerate(pattern):
            k=f'k{i:02d}'
            v=rng.choice([x for x,j in free.items() if len(j)>=times])
            for j in range(times):
                q=free[v].pop(rng.randrange(len(free[v])))
                codes[q]=k
            truth[k]=v
        assert Counter(Counter(codes.values()).values())==Counter(pattern)
    assert board.legal(degrees,codes,truth)
    return codes,truth


def sparse(codes,truth,bank,source,rng):
    keys=list(codes.values())
    shuffled=dict(zip(rng.sample([q for q in bank[source].index if q!=GAP],len(keys)),keys))
    x={}
    for tag,item in [('implanted',codes),('shuffled',shuffled)]:
        for test,board in bank.items():
            obj=Constraints(board,item)
            fit=obj.find()
            x[tag+'_'+test]=int(fit is not None)
    return x


def controls(n=100):
    groups,cls,_=read_blocks()
    patterns={ed:sorted(Counter(chosen(cls,ed).values()).values(),reverse=True) for ed in ['two','three']}
    models={k:Board(groups,rules) for k,rules in active().items()}
    rows=[]
    comparisons=[]
    for i,(k,b) in enumerate(models.items()):
        for h,kind in enumerate(['three','two','dense']):
            for j in range(n):
                seed=1101000+10000*i+h*1000+j
                rng=random.Random(seed)
                codes,truth=make(b,rng,kind,patterns.get(kind))
                obj=Constraints(b,codes)
                assert obj.find(witness=True) is not None
                assert obj.find(require=truth)==truth
                forced=obj.forced(truth)
                assert all(truth[g]==v for g,v in forced.items())
                # A forced output is checked against the hidden values.
                if kind!='dense':
                    assert {c:a[0] for c,a in obj.domains().items() if len(a)==1}==forced
                # A class of 1 + the most numerous planet in a random sign.
                s=rng.choice(list(groups))
                m=max(Counter(b.rules[s]).values())
                pos=rng.sample([q for arm in groups[s] for q in arm if q!=GAP],m+1)
                conflict=Constraints(b,{x:'impossible' for x in pos})
                assert conflict.find() is None
                line=dict(model=k,kind=kind,seed=seed)
                rows.append(dict(**line,codes=len(truth),cases=len(codes),forced=len(forced),
                                 incorrect=sum(truth[g]!=v for g,v in forced.items()),conflict_size=m+1,
                                 rejected=1,accepted=1))
                if kind!='dense':
                    comparisons.append(dict(**line,**sparse(codes,truth,models,k,rng)))
            print(k,kind,n,sum(x['forced'] for x in rows[-n:]),sum(x['codes'] for x in rows[-n:]),flush=True)
    if n!=100:
        return
    save(DEST/'trials.csv',rows)
    save(DEST/'rivals.csv',comparisons)
    totals=[]
    for k in models:
        for kind in ['three','two','dense']:
            r=[x for x in rows if x['model']==k and x['kind']==kind]
            v=[x for x in comparisons if x['model']==k and x['kind']==kind]
            assert len(r)==100
            totals.append(dict(model=k,kind=kind,experiments=len(r),
                         codes=sum(t['codes'] for t in r),forced=sum(t['forced'] for t in r),
                         errors=sum(t['incorrect'] for t in r),known_ok=sum(t['accepted'] for t in r),
                         conflicts=sum(t['rejected'] for t in r),
                         shuffled=sum(t['shuffled_'+k] for t in v) if v else '',
                         unique=sum(sum(t['implanted_'+name] for name in models)==1 for t in v) if v else ''))
    save(DEST/'summary.csv',totals)
    dump(DEST/'ready.json',dict(trials=len(rows),checks=1500,errors=0,eligible=True))


if __name__=='__main__':
    info=toy()
    dump(DEST/'toy.json',info)
    print(info['cases'],info['compatible'],flush=True)
    controls()
