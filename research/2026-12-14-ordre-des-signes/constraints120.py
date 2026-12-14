"""Necessary conditions for an unknown nondecreasing or circular alphabet.
All tests are deterministic. Distinct positions in a word are never counted
as independent word witnesses of the same constraint.
"""
from collections import Counter,defaultdict
from functools import lru_cache
from fractions import Fraction
from itertools import combinations,groupby
import math

MODES='LCD'


def cycle(s):
    i=s.index(min(s))
    return s[i:]+s[:i]


def signature(s,mode):
    if mode=='L':
        return s
    x=cycle(s)
    return x if mode=='C' else min(x,cycle(s[::-1]))


def valid(s,order,mode):
    """Direct checker. Symbols absent from order are silent."""
    kept=''.join(c for c in s if c in order)
    if not kept:
        return True
    linear=''.join(sorted(kept,key=order.index))
    if mode=='L':
        return kept==linear
    return kept in linear*2 or (mode=='D' and kept[::-1] in linear*2)


def repeat_witnesses(word):
    # If an arbitrary subword of x y x z survives with y,z != x,
    # cells y or z must be silent or read x. y and z may coincide.
    result=set()
    for x,n in Counter(word).items():
        if n<2:
            continue
        gaps=word.split(x)
        parts=[set(g) for g in [gaps[-1]+gaps[0],*gaps[1:-1]] if g]
        for l,r in combinations(parts,2):
            result.update((x,min(y,z),max(y,z)) for y in l for z in r)
    return result


def indices(mask):
    while mask:
        low=mask&-mask
        yield low.bit_length()-1
        mask^=low


def bits(chars):
    return {c:1<<i for i,c in enumerate(chars)}


def decode(mask,chars):
    return ''.join(chars[i] for i in indices(mask))


def maximal_vertices(n,listings):
    """Largest vertex subset containing no entire listed hyperedge."""
    full=(1<<n)-1
    def prune(edges):
        saved=set()
        for e in sorted(set(edges),key=lambda x:(x.bit_count(),x)):
            assert e
            sub=(e-1)&e
            while sub and sub not in saved:
                sub=(sub-1)&e
            if not sub:
                saved.add(e)
        return tuple(sorted(saved))
    @lru_cache(maxsize=50000)
    def recurse(universe,edges):
        if not edges:
            return universe
        freq=Counter()
        for e in edges:
            for j in indices(e):
                freq[j]+=1<<(6-min(6,e.bit_count()))
        b=1<<max(freq,key=freq.get)
        lower=[];forbid=0;absent=[]
        for e in edges:
            if not e&b:
                absent.append(e)
            elif (e^b).bit_count()==1:
                forbid|=e^b
            else:
                lower.append(e^b)
        rest=universe^b
        no=recurse(rest,tuple(absent))
        if no.bit_count() >= universe.bit_count()-forbid.bit_count():
            return no
        narrowed=prune(e for e in absent+lower if not e&forbid)
        yes=b|recurse(rest^forbid,narrowed)
        return yes if yes.bit_count()>no.bit_count() else no
    return recurse(full,prune(listings))


def min_cover(edges,weights):
    """Minimum cost of a vertex cover, including forced vertices (loops)."""
    @lru_cache(maxsize=4096)
    def visit(es):
        if not es:
            return 0
        loops={l for l,r in es if l==r}
        if loops:
            return sum(weights[l] for l in loops)+visit(tuple(e for e in es if not loops.intersection(e)))
        deg=Counter(i for e in es for i in e)
        v=max(deg,key=deg.get)
        touch={i for e in es if v in e for i in e if v!=i}
        a=weights[v]+visit(tuple(e for e in es if v not in e))
        b=sum(weights[i] for i in touch)+visit(tuple(e for e in es if not touch.intersection(e)))
        return min(a,b)
    return visit(tuple(sorted(edges)))


class Table:
    def __init__(self,words):
        self.freq=Counter(words)
        self.n=self.freq.total()
        self.weights=Counter()
        self.pre=Counter()
        self.sandwich=Counter()
        self.repeats=Counter()
        self.bad=Counter()
        self.req={mode:defaultdict(Counter) for mode in 'CD'}
        for w,f in self.freq.items():
            self.weights.update({x:n*f for x,n in Counter(w).items()})
            self.pre.update({p:f for p in set(combinations(w,2)) if p[0]!=p[1]})
            orders=set(combinations(w,2))
            self.sandwich.update({(x,y):f for x,y in orders if x!=y and (y,x) in orders})
            rs=repeat_witnesses(w)
            self.repeats.update({p:f for p in rs})
            self.bad.update({''.join(sorted(set(t))):f for t in rs})
            # Use just the first copy of each distinct sign. This is a
            # subsequence, hence it must also have the required order.
            seq=''.join(dict.fromkeys(w))
            for mode,k in (('C',3),('D',4)):
                for p in combinations(seq,k):
                    key=''.join(sorted(p))
                    self.req[mode][key][signature(''.join(p),mode)]+=f
        self.chars=''.join(sorted(self.weights,key=lambda c:(-self.weights[c],c)))
        self.total=self.weights.total()
        self.bit=bits(self.chars)
        self.pieces=[(tuple((self.bit[x],n) for x,n in Counter(w).items()),f)
                     for w,f in self.freq.items()]
        self.cost={}
        for mode in MODES:
            if mode=='L':
                d={x+y:min(self.pre[x,y],self.pre[y,x]) for x,y in self.pre if x<y}
            else:
                d=dict(self.bad)
                for key,u in self.req[mode].items():
                    d[key]=max(d.get(key,0),u.total()-max(u.values()))
            self.cost[mode]={s:v for s,v in sorted(d.items()) if v>0}
        self.masscache={}
        self.covers={}

    def mask(self,s):
        return sum(self.bit[x] for x in set(s))

    def obstruction(self,mode,k):
        return [self.mask(e) for e,c in self.cost[mode].items() if c>k]

    def bound(self,mode,k):
        return decode(maximal_vertices(len(self.chars),self.obstruction(mode,k)),self.chars)

    def adjacent(self,mode,k):
        arcs={self.bit[x]:0 for x in self.chars}
        for (x,y),v in self.pre.items():
            if mode=='L' and v>k:
                arcs[self.bit[x]]|=self.bit[y]
        if mode!='L':
            for s,c in self.bad.items():
                if len(s)==2 and c>k:
                    x,y=s
                    arcs[self.bit[x]]|=self.bit[y]
                    arcs[self.bit[y]]|=self.bit[x]
        return arcs

    def loss(self,mask,k):
        """Mass falling in a component, and largest mass removable by k words."""
        if (mask,k) not in self.masscache:
            weight=sum(self.weights[self.chars[i]] for i in indices(mask))
            deleted=0
            if k:
                counts=Counter()
                for p,f in self.pieces:
                    counts[sum(w for b,w in p if mask&b)]+=f
                remaining=k
                for num in sorted(counts,reverse=True):
                    used=min(remaining,counts[num])
                    deleted+=num*used
                    remaining-=used
                    if not remaining:
                        break
            self.masscache[mask,k]=(weight,deleted)
        return self.masscache[mask,k]

    def clumps(self,mode,k,budgets,limit=None):
        """Worst unavoidable letter fraction. Exact minimum of the SCC bound."""
        # A subgraph suffices for a valid lower bound. Omitted vertices
        # retain all their mass in the denominator, even when silent.
        full=(1<<len(self.chars[:limit]))-1
        arcs=self.adjacent(mode,k)
        def components(active):
            reach={v:(arcs[v]&active)|v for v in arcs if v&active}
            for x,below in reach.items():
                for y,r in reach.items():
                    if x&r:
                        reach[y]|=below
            rest=active
            while rest:
                v=rest&-rest
                g=sum(u for u in reach if u&reach[v] and v&reach[u])
                yield g
                rest^=g
        best={b:(Fraction(2),0,0) for b in budgets}
        seen=set()
        def walk(silent,total):
            if silent in seen:
                return
            seen.add(silent)
            choices=[b for b in budgets if total<=b]
            if not choices:
                return
            denom=self.total-total
            def score(g):
                weight,loss=self.loss(g,k)
                return Fraction(weight-loss,max(1,denom-loss))
            if full==silent:
                for b in choices:
                    best[b]=(Fraction(0),silent,0)
                return
            main=max(components(full^silent),key=score)
            value=score(main)
            for b in choices:
                if value<best[b][0]:
                    best[b]=(value,silent,main)
            if not value:
                return
            # To improve a surviving maximum, delete at least one MEMBER.
            # A path in a strongly connected component need never leave it.
            for i in indices(main):
                t=total+self.weights[self.chars[i]]
                if t<=max(choices):
                    walk(silent|(1<<i),t)
        walk(0,0)
        return {b:(p,decode(x,self.chars),decode(y,self.chars))for b,(p,x,y) in best.items()}

    def star(self,mode,k,budget):
        """A repeated centre x requires enough vertices to cover its gap graph.
        The lower bound concedes the entire null and deletion budget to x.
        """
        key=('L' if mode=='L' else 'C',k)
        if key not in self.covers:
            scores=[]
            for x in self.chars:
                if mode=='L':
                    edges={(y,y) for y in self.chars if self.sandwich[x,y]>k}
                else:
                    edges={(y,z) for (c,y,z),f in self.repeats.items() if c==x and f>k}
                scores.append((self.weights[x]+min_cover(edges,self.weights),x))
            self.covers[key]=sorted(scores,reverse=True)
        mass=0
        for lower,x in self.covers[key]:
            mass+=self.weights[x]
            if mass>budget:
                _,loss=self.loss((1<<len(self.chars))-1,k)
                return Fraction(max(0,lower-budget-loss),max(1,self.total-budget-loss)),x
        raise AssertionError('No non-silent sign guaranteed')
