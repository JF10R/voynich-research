"""A second enumeration with a different parse and circular transition counts.
No quadruple index or class-cover search code used by joint120.
Binary circular transition counts are cached as bitsets, including all
omitted signs in the denominator. Recheck each improvement word by word.
"""
from collections import Counter,defaultdict
from pathlib import Path
from itertools import combinations,product
from functools import lru_cache
from fractions import Fraction
import csv,hashlib,json,os,random,re,sys

HOME=Path(__file__).resolve().parent
BASE=HOME/'resultats'
DEST=BASE/'05-verification'
PATH=Path(os.environ['PLACE_91'])/'CD2a-n.txt'


def read_cd():
    assert hashlib.sha256(PATH.read_bytes()).hexdigest()=='edc18e6de699c50d575925d4f469685ccbbe22c9755b9b8a3b002f83253cbde5'
    rows=defaultdict(list)
    group=None
    for s in PATH.read_text('latin1').splitlines():
        if '$L=' in s:
            group=s.split('$L=')[1][0]
        if 'P0>' not in s:
            continue
        assert group in 'AB'
        tag,txt=s.split('>',1)
        loc=tag[1:].split(',')[0]
        txt=txt.replace('<%>','').replace('<$>','').strip()
        parts=txt.replace('<->','.').replace('<~>','.').split('.')
        for j,x in enumerate(parts,1):
            assert re.fullmatch('[A-Z0-9?]+',x)
            if '?' not in x:
                rows[group].append((f'{loc}.w{j}',x))
    return rows


def must_fail(word,assignment):
    seq=[assignment[s]for s in word if assignment[s]]
    # If there is more than one value, the number of changes around
    # the circle must equal the number of values (one run per value).
    return sum(a!=b for a,b in zip(seq,seq[1:]+seq[:1]))>len(set(seq))


def lower(active,assigned,impossible,n,removed):
    """Compute additional independent deletions from the actual survivors.
    Here active lists (length after projected silences, projection, count)
    for each word pattern. An unassigned/outside sign counts in length.
    """
    den=0
    parts=[Counter() for _ in range(max(assigned,default=0)+1)]
    for length,w,f in active:
        if w in impossible:
            continue
        den+=length*f
        for i,count in Counter(assigned[x] for x in w).items():
            if i:
                parts[i][count,length]+=f
    extra=0
    for hist in parts[1:]:
        m=sum(c*k for (c,l),k in hist.items())
        over=5*m-den
        if over<=0:
            continue
        used=0
        for gain,count in sorted(((5*c-l,k)for (c,l),k in hist.items() if 5*c>l),reverse=True):
            add=min(count,(over+gain-1)//gain)
            used+=add
            over-=add*gain
            if over<=0:
                break
        if over>0:
            return n+1
        extra=max(extra,used)
    return removed+extra


def projection(words,limit=12):
    weights=Counter(''.join(words))
    signs=''.join(sorted(weights,key=lambda x:(-weights[x],x))[:limit])
    index={s:i for i,s in enumerate(signs)}
    hist=Counter((len(w),tuple(index[x]for x in w if x in signs))for w in words)
    return signs,[weights[x]for x in signs],sum(weights.values()),hist


def solve(words,budget,limit=12,cut=None):
    """Search canonical restricted growth strings. 0 is silent.
    Resolve cyclic violations at every prefix of the assigned sign list.
    """
    signs,weights,T,hist=projection(words,limit)
    dim=len(signs)
    groups=Counter()
    n=len(words)
    masks=[0]*(dim+1)
    scale=[1<<i for i in range(dim)]
    for (l,w),f in hist.items():
        groups[w]+=f
    # Before assigning the next sign, every word must remain admissible
    # after projection on just the signs assigned so far. For each class,
    # flag the tokens with at least two separate circular runs in it.
    # Compute this directly from the binary membership transitions.
    span=0;checks=[];items=[]
    tokens=defaultdict(int)
    for (l,w),f in hist.items():
        seq=tuple(scale[j] for j in w)
        mark=((1<<f)-1)<<span
        items.append((l,seq,mark))
        if len(w)>=4:
            tokens[seq]|=mark
        span+=f
    checks=list(tokens.items())
    @lru_cache(maxsize=24000)
    def bad_runs(part,nonzero):
        failures=0
        other=nonzero^part
        if not other:
            return 0
        for seq,mark in checks:
            left=0;right=0
            for b in seq:
                if b&part:
                    left+=1
                elif b&other:
                    right+=1
            if left<2 or right<2:
                continue
            stream=[b&part!=0 for b in seq if b&nonzero]
            if sum(x!=y for x,y in zip(stream,stream[1:]+stream[:1]))>2:
                failures|=mark
        return failures
    @lru_cache(maxsize=4096)
    def levels(part):
        bins=defaultdict(int)
        for _,seq,mark in items:
            bins[sum(1 for b in seq if part&b)]|=mark
        return sorted(bins.items(),reverse=True)
    @lru_cache(maxsize=512)
    def lengths(q):
        bins=defaultdict(int)
        for l,seq,mark in items:
            bins[l-sum(1 for b in seq if q&b)]|=mark
        return sorted(bins.items())
    def review(invalid,k,removed):
        lens=lengths(masks[0])
        den=T-sizes[0]-sum(d*(row&invalid).bit_count() for d,row in lens)
        extra=0
        for i in range(1,k+1):
            if sizes[i]*5<=den:
                continue
            counts=levels(masks[i])
            m=sizes[i]-sum(c*(row&invalid).bit_count() for c,row in counts)
            over=5*m-den
            if over<=0:
                continue
            gains=Counter()
            for c,row in counts:
                for d,lmask in lens:
                    if 5*c<=d:
                        break
                    gains[5*c-d]+=(row&lmask&~invalid).bit_count()
            z=0
            for diff,f in sorted(gains.items(),reverse=True):
                nuse=min((over+diff-1)//diff,f)
                over-=nuse*diff
                z+=nuse
                if over<=0:
                    break
            if over>0:
                return n+1
            extra=max(extra,z)
        return removed+extra
    @lru_cache(None)
    def max_gain(part):
        freqs=Counter()
        for (l,w),f in hist.items():
            freqs[sum(1 for x in w if scale[x]&part)]+=f
        return list(sorted(freqs.items(),reverse=True))
    def inside(part,size,denom,z):
        diff=5*size-denom
        if diff<=0:
            return True
        for value,count in max_gain(part):
            diff-=4*value*min(z,count)
            if diff<=0:
                return True
            z-=min(z,count)
            if not z or not value:
                break
        return False
    # Compute an optimistic limit on any single class mass before pruning.
    prefix=[0]
    for l in sorted(map(len,words),reverse=True):
        prefix.append(prefix[-1]+l)
    sizes=[0]*(dim+1)
    key=[None]*dim
    best=n+1
    state=None
    nodes=0;leaves=0
    def leaf(removed,invalid,k):
        nonlocal best,state,leaves
        if sizes[0]==sum(weights):
            return
        leaves+=1
        cost=review(invalid,k,removed)
        if cost<best:
            active=[(l-sum(key[x]==0 for x in w),w,f) for (l,w),f in hist.items()]
            bad={w for w in groups if must_fail(w,key)}
            assert sum(groups[w] for w in bad)==removed
            assert lower(active,key,bad,n,removed)==cost
            best=cost
            state=(tuple(key),removed)
    def visit(i,k,violations):
        nonlocal nodes
        nodes+=1
        if i==dim:
            leaf(violations.bit_count(),violations,k)
            return
        for label in (k+1,*range(1,k+1),0):
            if not best or (cut is not None and best<=cut):
                break
            wgt=weights[i]
            if not label and sizes[0]+wgt>budget:
                continue
            sizes[label]+=wgt
            masks[label]|=scale[i]
            key[i]=label
            allowed=T-sizes[0]+4*prefix[best-1]
            if 5*max(sizes[1:])<=allowed:
                active=(scale[i]*2-1)^masks[0]
                u=max(k,label)
                if all(inside(masks[v],sizes[v],T-sizes[0],best-1) for v in range(1,u+1)):
                    invalid=0
                    for idx in range(1,u+1):
                        invalid|=bad_runs(masks[idx],active)
                        if invalid.bit_count()>=best:
                            break
                    else:
                        visit(i+1,u,invalid)
            masks[label]^=scale[i]
            key[i]=None
            sizes[label]-=wgt
    visit(0,0,0)
    if state is None:
        return dict(lower=n+1)
    chosen,removed=state
    silence=''.join(x for x,v in zip(signs,chosen)if not v)
    sets=[''.join(x for x,v in zip(signs,chosen)if v==i)for i in range(1,max(chosen)+1)]
    return dict(lower=best,no_choice=removed,additional=best-removed,silent=silence,
               partition=' '.join(sets),nodes=nodes,leaves=leaves)


def tests():
    # Check against all labellings, all removals, including silences.
    # A cap of 20% needs at least 5 readings, so keep two extra signs
    # outside the three-sign projection and use every symbol distinctly
    # or allow projection coalescence. Compare to brute-force relaxation.
    rng=random.Random(50120)
    checked=0
    for i in range(32):
        words=[''.join(rng.choices('ABCDEFG',k=4+i%3)) for _ in range(7)]
        signs,weights,T,hist=projection(words,3)
        for b in [0,T//4]:
            opt=len(words)+1
            for key in product(range(4),repeat=3):
                if not any(key) or sum(m for x,m in zip(key,weights) if not x)>b:
                    continue
                lookup=dict(zip(signs,key))
                mapped=[[lookup[x]for x in w if lookup.get(x)]for w in words]
                length=[sum(lookup.get(x,1)!=0 for x in w) for w in words]
                must=set()
                for j,m in enumerate(mapped):
                    # For each label require at most one run onset.
                    if any(sum(x==v and y!=v for x,y in zip(m,m[1:]+m[:1]))>1 for v in set(m)):
                        must.add(j)
                cost=0
                for v in set(key)-{0}:
                    for k in range(len(must),len(words)+1):
                        if any(must.issubset(cut) and
                               5*sum(m.count(v) for j,m in enumerate(mapped) if j not in cut)<=
                               sum(a for j,a in enumerate(length) if j not in cut)
                               for cut in combinations(range(len(words)),k)):
                            cost=max(cost,k)
                            break
                opt=min(cost,opt)
            answer=solve(words,b,3)
            assert answer['lower']==opt,(answer,opt)
            checked+=1
    from controls120 import blocks,enc,fingerprint,SEED
    rng=random.Random(SEED+1)
    with open(BASE/'01-controles/planted.csv',encoding='utf8')as f:
        planted=iter(list(csv.DictReader(f)))
    positive=0
    for name,num,_,_,words in blocks():
        if len(set(''.join(words)))!=22:
            continue
        for w in words:
            rng.sample(w,len(w))
        for mode in 'LCD':
            for noise in [False,True]:
                cipher,b,k,p=enc(words,mode,noise,rng)
                assert fingerprint(cipher)==next(planted)['sha256']
                if noise:
                    # Check an additional smaller projection under noise.
                    projected=solve(cipher,b,limit=6,cut=k)
                else:
                    projected=solve(cipher,b,limit=12,cut=k)
                assert 5*p<=1 and projected['lower']<=k
                positive+=1
    assert next(planted,None) is None
    DEST.mkdir(parents=True,exist_ok=True)
    result=dict(exhaustive=checked,positive=positive,passed=True)
    print(result)
    (DEST/'tested.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    tests()
