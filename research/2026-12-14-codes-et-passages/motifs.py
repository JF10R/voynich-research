"""Necessary constraints holding simultaneously for one clear word, and per line."""
from engine import *
HERE102=HERE.parent/'2026-12-14-rotation-des-signes'
sys.path.insert(0,str(HERE102))
from manuscript import parse
HERE9=OUT/'09-lignes'


def need(lines):
    """A tuple (d1,d2,...) demands this word at i, i+d1, i+d2, ... ."""
    costs=defaultdict(Counter)
    for line in lines:
        pos=defaultdict(list)
        for j,x in enumerate(line):
            pos[x].append(j)
        for x,at in pos.items():
            for k in range(1,len(at)+1):
                for v in itertools.combinations(at,k):
                    costs[x][tuple(d-v[0] for d in v[1:])]+=1
    return costs


def where(seq,dist):
    n=len(seq)-(dist[-1] if dist else 0)
    if n<1:
        return np.array([],dtype='i4')
    v=seq[:n]
    if not dist:
        return np.arange(n,dtype='i4')
    mask=(v==seq[dist[0]:dist[0]+n])
    for d in dist[1:]:
        mask&=v==seq[d:d+n]
    return np.flatnonzero(mask)


def layout(line):
    first={}
    pairs=[]
    for j,x in enumerate(line):
        if x in first:
            pairs.append((first[x],j))
        first.setdefault(x,j)
    return (len(line),tuple(pairs))


def occurs(seq,pattern):
    length,pairs=pattern
    m=len(seq)-length+1
    if m<1:
        return 0
    if not pairs:
        return m
    i,j=pairs[0]
    mask=seq[i:i+m]==seq[j:j+m]
    for i,j in pairs[1:]:
        mask&=seq[i:i+m]==seq[j:j+m]
    return int(mask.sum())


def prove(seq,costs,shape):
    """All word counts pass or return a short certificate. Also check line shapes."""
    slopes={d for c in costs.values() for d in c}
    total=Counter(seq.tolist())
    stats={():total}
    for d in sorted(slopes-{()}):
        stats[d]=Counter(seq[where(seq,d)].tolist())
    def pick(c):
        # Return the most easily checked insufficient condition, or a joint conflict.
        # A short prefix of the constraints can be enough.
        order=sorted(c,key=lambda d:(-len(d),-c[d],d))
        candidates=None
        for z,d in enumerate(order):
            need=c[d]
            g=stats[d]
            good=[x for x in (g if candidates is None else candidates) if g[x]>=need]
            if not good:
                m=max((g[x] for x in (g if candidates is None else candidates)),default=0)
                return order[:z+1],need,m
            candidates=good
        return (),0,0
    conflicts=[]
    # Singleton graphies cannot supply additional constraints when a frequent
    # word is available. All other unconstrained graphies impose <= max.
    def show(x):
        ds,required,available=pick(costs[x])
        if ds:
            conflicts.append((len(ds),sum(map(len,ds)),x,ds,required,available))
    simplest=[x for x,c in costs.items() if len(c)==1]
    if simplest:
        show(max(simplest,key=lambda x:(costs[x][()],x)))
    for x,c in costs.items():
        if len(c)>1:
            show(x)
    fails=[]
    for p,k in shape.items():
        n=occurs(seq,p)
        if n<k:
            fails.append((len(p[1]),p,k,n))
    return sorted(conflicts),sorted(fails)


def calibrate():
    def brute_counts(seq,pat):
        n,pairs=pat
        return sum(all(seq[i+j]==seq[i+k] for j,k in pairs) for i in range(len(seq)+1-n))
    def direct(seq,d):
        return [i for i in range(len(seq)) if all(i+j<len(seq) and seq[i]==seq[i+j] for j in d)]
    toy=walk=0
    patterns={layout(p) for n in range(1,6) for p in itertools.product([0,1,2],repeat=n)}
    motifs=[d for z in range(6) for d in itertools.combinations(range(1,6),z)]
    for n in range(1,9):
        for words in itertools.product([0,1],repeat=n):
            seq=np.asarray(words)
            for p in sorted(patterns):
                assert occurs(seq,p)==brute_counts(words,p)
                toy+=1
            for d in motifs:
                assert list(where(seq,d))==direct(words,d)
                walk+=1
    # 11 and 2-2 occur, but never for the same clear word. No length
    # mismatch, and max frequency does not obstruct the recurrent type.
    fake=np.asarray([1,1,3,4,2,9,2,3,4,2,3,4,1,6,1+4,2])
    lines=[('x','x'),('x','y','x')]
    needed=need(lines)
    shapes=Counter(map(layout,lines))
    conflict,fail=prove(fake,needed,shapes)
    assert not fail and len(conflict)==1 and conflict[0][0]==2
    trials=0
    rng=random.Random(1040912)
    types=0
    for rep in range(2000):
        n=rng.randint(14,501)
        vocab=rng.randint(1,13)
        plain=[rng.randrange(vocab) for i in range(n)]
        key=rng.choice([1,2,4,10])
        code=[x*key+rng.randrange(key) for x in plain]
        lines=[]
        i=rng.randint(0,2)
        while i<n:
            k=rng.randint(1,10)
            lines.append(code[i:i+k])
            i+=k+rng.randint(0,5)
        rng.shuffle(lines)
        nd=need(lines)
        seq=np.asarray(plain)
        for x,c in nd.items():
            for d,t in c.items():
                assert (seq[where(seq,d)]==x//key).sum()>=t
                types+=1
        assert prove(seq,nd,Counter(map(layout,lines)))==([],[])
        trials+=1
    result=dict(qualified=True,injected=trials,known_constraints=types,shape_tests=toy,distance_tests=walk,
                negative=dict(sequence=fake.tolist(),lines=lines_to_str([('x','x'),('x','y','x')]),
                              conflict=conflict))
    dump(HERE9/'checks.json',result)
    print(result)


def lines_to_str(lines):
    return [' '.join(z) for z in lines]


if __name__=='__main__':
    calibrate()
