"""Conditional upper-tail certificates for exchangeable omissions. Python standard library."""
from pathlib import Path
import itertools,math,random,sys,string
from fractions import Fraction
from collections import Counter
STUDY=Path(__file__).resolve().parent
sys.path.insert(0,str(STUDY.parent/'2026-12-14-tables-inconnues'))
from proof import dump,load,read,save,check,decode,write,sha,stats
OUT=STUDY/'resultats'
TESTS=26*28*3*3*2
THRESHOLD=Fraction(1,20*TESTS)
assert TESTS==13104


def tail(H,V,U,K):
    """P(X>=V), X marked survivors in a sample U out of U+K positions, H marked."""
    assert min(V,U,K)>=0 and H>=V and V<=U
    N=U+K
    if not V or not K or H>N or H-V>=K:
        return Fraction(1)
    # By symmetry sample H positions in a universe of U white and K black.
    j=H-V
    t=math.comb(U,V)*math.comb(K,j)
    value=t
    # P(h-1 lost) at fixed H, given P(h lost)
    while j>max(0,H-U):
        t,rem=divmod(t*(U-H+j)*j,(H-j+1)*(K-j+1))
        assert rem==0
        value+=t
        j-=1
    return Fraction(value,math.comb(N,H))


def not_low(H,V,U,K):
    # Rigorous lower bound via E[#marked dropped] >= (H-V+1)*P(too many).
    # If chance to keep V already exceeds threshold, skip the precise tail.
    if not V or not K or H>U+K:
        return True
    return (U+K)*(H-V+1)*(20*TESTS-1)>H*K*(20*TESTS)


def highk(H,V,U,K):
    assert tail(H,V,U,K)<=THRESHOLD
    low=0
    high=K
    while high-low>1:
        m=(low+high)//2
        if tail(H,V,U,m)<=THRESHOLD:
            high=m
        else:
            low=m
    assert tail(H,V,U,low)>THRESHOLD>=tail(H,V,U,high)
    return low


def loosen(H,V,U,K):
    assert tail(H,V,U,K)<=THRESHOLD
    low=0
    high=V
    while high-low>1:
        m=(low+high)//2
        if tail(H,V-m,U,K)<=THRESHOLD:
            low=m
        else:
            high=m
    return high


def prob(fr):
    return f'{float(fr):.10g}'


def sentries(letters):
    for i in range(1,len(letters)):
        x,y=letters[i-1],letters[i]
        yield i,('*'+y,x+'*',x+y)


def inventory(rows):
    H=Counter()
    V=Counter()
    U=0
    volume=0
    known=Counter()
    for letters,firm,possible in rows:
        assert firm<=possible<=set(range(1,len(letters))) and letters
        volume+=len(letters)
        for pos,marks in sentries(letters):
            H.update(marks)
            if pos in firm:
                V.update(marks)
        U+=len(possible)
        breaks=[0]+sorted(firm)+[len(letters)]
        for i,j in itertools.pairwise(breaks):
            if not any(k in possible for k in range(i+1,j)):
                known[letters[i:j]]+=1
    assert sum(H.values())==3*(volume-len(rows))
    assert sum(V.values())==3*sum(len(a) for w,a,b in rows)
    return H,V,U,known
