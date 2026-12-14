"""Lower bounds on whole-token removals under a single common key.

Relaxation: unknown signs outside the retained alphabet contribute full mass
to the denominator but no obstacles. For each represented letter, grant its
own most favorable word removals when computing a necessary frequency bound.
Independently require the union of the impossible projected words to fit the
SAME number of allowed removals. Bit positions refer to individual tokens.
"""
from collections import Counter,defaultdict
from itertools import combinations
from functools import lru_cache
from constraints120 import indices,decode
import math


def index_bits(mask):
    while mask:
        bit=mask&-mask
        yield bit
        mask-=bit


def subs(mask):
    p=mask
    while p:
        yield p
        p=(p-1)&mask


def blocks(seq):
    # Independent check of the projected cyclic block condition.
    s=[x for i,x in enumerate(seq) if i==0 or seq[i-1]!=x]
    if len(s)>1 and s[-1]==s[0]:
        s.pop()
    return len(set(s))==len(s)


class Search:
    def __init__(self,words,limit=12):
        self.n=len(words)
        self.freq=Counter(words)
        freq=Counter(''.join(words))
        self.chars=''.join(sorted(freq,key=lambda x:(-freq[x],x))[:limit])
        self.d=len(self.chars)
        self.full=(1<<self.d)-1
        self.T=freq.total()
        self.code={x:1<<i for i,x in enumerate(self.chars)}
        self.mass=[sum(freq[self.chars[i]]for i in indices(m))for m in range(self.full+1)]
        # A subsequence a,b,c,d violates a cyclic class v when a,c are in
        # that class and b,d belong to any retained classes other than v.
        raw=defaultdict(Counter)
        offset=0;self.labels=[]
        self.runs={}
        for word,f in self.freq.items():
            dense=[self.code[x] for x in word if x in self.code]
            bits=((1<<f)-1)<<offset
            self.labels.extend([word]*f)
            self.runs[word]=bits
            offset+=f
            for a,b,c,d in combinations(dense,4):
                p=a|c
                q=b|d
                if not p&q:
                    raw[p][q]|=bits
                    raw[q][p]|=bits
        assert offset==self.n
        self.quads={p:tuple(e.items()) for p,e in raw.items()}
        # Threshold for deleting excess mass of a putative class. For a
        # group with c retained letters of this class, deleting it decreases
        # 5*mass - T by at most 4*c. Any additional silent symbols outside
        # the projection can only make the starting excess worse.
        self.hist={}
        for word,f in self.freq.items():
            mask=sum({self.code[x] for x in word if x in self.code})
            if mask:
                key=tuple(sorted(Counter(self.code[x]for x in word if x in self.code).items()))
                self.hist[key]=self.hist.get(key,0)+f
        self.top={}
        self.by_class={}
        self.certificates={}

    def costs(self,part):
        if part not in self.top:
            hist=Counter()
            for chars,f in self.hist.items():
                hist[sum(n for x,n in chars if x&part)]+=f
            self.top[part]=sorted(hist.items(),reverse=True)
        return self.top[part]

    def min_drop(self,part,denom,cap):
        # cap=5 requires 1/5 or less. Use integers throughout.
        excess=cap*self.mass[part]-denom
        if excess<=0:
            return 0
        need=0
        for w,n in self.costs(part):
            if not w:
                break
            unit=(cap-1)*w
            if n*unit>=excess:
                return need+(excess+unit-1)//unit
            excess-=n*unit
            need+=n
        return self.n+1

    def outcomes(self,part):
        if part not in self.by_class:
            pieces=Counter()
            # Keys have size at most two.
            for a in index_bits(part):
                for b in index_bits(part):
                    if a>b:
                        continue
                    for outer,tokens in self.quads.get(a|b,()):
                        if not outer&part:
                            pieces[outer]|=tokens
            self.by_class[part]=tuple(pieces.items())
        return self.by_class[part]

    def invalid(self,part,quiet):
        ans=0
        for out,tokens in self.outcomes(part):
            if not quiet&out:
                ans|=tokens
        return ans

    def certificate(self,partition,quiet,cap):
        """Recompute directly, without either the alternating-pair index
        or its word bitset, for the retained minimizer of the relaxation."""
        assert len(set(partition))==len(partition)
        assert sum(p.bit_count()for p in partition)+quiet.bit_count()==self.d
        assert sum(partition)+quiet==self.full
        key={x:i for i,part in enumerate(partition)for x in decode(part,self.chars)}
        assert set(key)==set(decode(self.full^quiet,self.chars))
        invalid=0
        for w in self.freq:
            if not blocks([key[x]for x in w if x in key]):
                invalid|=self.runs[w]
        denom=self.T-self.mass[quiet]
        floor=0
        for idx,p in enumerate(partition):
            hist=Counter()
            for w,f in self.freq.items():
                hist[sum(key.get(x)==idx for x in w)]+=f
            mass=sum(a*f for a,f in hist.items())
            assert mass==self.mass[p]
            j=0
            for x in sorted(hist,reverse=True):
                left=cap*mass-denom
                if left<=0 or not x:
                    break
                unit=(cap-1)*x
                row=min(hist[x],(left+unit-1)//unit)
                j+=row
                mass-=x*row
                denom-=x*row
            floor=max(floor,j if cap*mass<=denom else self.n+1)
            denom=self.T-self.mass[quiet]
        return invalid,floor

    def optimize(self,budget,cap=5,success=None):
        assert cap>=2
        best=self.n+2;witness=None
        counters=Counter()
        # Upper bound on what ANY k discards can take away.
        lengths=sorted((len(w)for w in self.labels),reverse=True)
        prefix=[0]
        for length in lengths:
            prefix.append(prefix[-1]+length)
        def offer(quiet,parts,bad,floor):
            nonlocal best,witness
            v=max(bad.bit_count(),floor)
            if v<best:
                best=v
                witness=(quiet,tuple(parts),bad,floor)
        # Get a cheap first relaxed solution from singleton classes.
        silent=[q for q in range(self.full) if self.mass[q]<=budget]
        silent.sort(key=lambda q:(self.mass[q],q))
        for q in silent:
            indiv=list(index_bits(self.full^q))
            bad=0
            for p in indiv:
                bad|=self.invalid(p,q)
            floor=max(self.min_drop(p,self.T-self.mass[q],cap) for p in indiv)
            offer(q,indiv,bad,floor)
            if success is not None and best<=success:
                break
        for q in silent:
            if best==0 or (success is not None and best<=success):
                break
            counters['silences']+=1
            left=self.full^q
            denom=self.T-self.mass[q]
            maxmass=(denom+(cap-1)*prefix[min(self.n,best-1)])//cap
            options={i:[]for i in index_bits(left)}
            # No block alone may already reach best. Every partition has
            # a unique class containing each particular pivot.
            for p in subs(left):
                if self.mass[p]>maxmass:
                    continue
                bad=self.invalid(p,q)
                if bad.bit_count()>=best:
                    continue
                floor=self.min_drop(p,denom,cap)
                if floor>=best:
                    continue
                for b in index_bits(p):
                    options[b].append((p,bad,floor))
            if any(not z for z in options.values()):
                continue
            def rec(rem,parts,bad,floor):
                counters['nodes']+=1
                if not rem:
                    offer(q,parts,bad,floor)
                    return
                if not best or (success is not None and best<=success):
                    return
                pivot=min(index_bits(rem),key=lambda b:len(options[b]))
                possible=[]
                for p,err,x in options[pivot]:
                    if p&rem!=p:
                        continue
                    unions=bad|err
                    bound=max(x,floor,unions.bit_count())
                    if bound<best:
                        possible.append((bound,p,unions,max(floor,x)))
                for bound,p,tot,x in sorted(possible):
                    if bound>=best:
                        break
                    rec(rem^p,parts+[p],tot,x)
            rec(left,[],0,0)
        q,parts,bad,floor=witness
        assert self.certificate(parts,q,cap)==(bad,floor)
        return dict(lower=best,forbidden=bad.bit_count(),floor=floor,classes=' '.join(decode(p,self.chars) for p in parts),
                 silent=decode(q,self.chars),loss=self.mass[q],allowed=budget,active=self.chars,
                 covered=self.mass[self.full],total=self.T,n=self.n,combinations=len(silent),
                 checked=counters['silences'],nodes=counters['nodes'])
