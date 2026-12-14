"""Recompute all probabilities with a different parametrization and verify both inverse boundaries."""
from margin import *
D=OUT/'04-hypergeom'


def alt(h,v,u,k):
    n=u+k
    if n<h or k==0 or not v:
        return Fraction(1)
    if k<=h-v:
        return Fraction(1)
    # Uniform subset of k lost positions. For each possible number of
    # missing marked separators, count the subsets directly.
    num=sum(math.comb(h,i)*math.comb(n-h,k-i) for i in range(max(0,k+h-n),min(k,h-v)+1))
    return Fraction(num,math.comb(n,k))


def check_table():
    tested=exact=inverted=0
    for r in read(D/'all.csv'):
        h,v,u,k=(int(r[x]) for x in ('H','V','U','K'))
        tested+=1
        if not r['upper']:
            assert r['reject']=='0'
            # Markov's inequality ensures a lower bound above threshold.
            assert h>u+k or not v or not k or Fraction((u+k)*(h-v+1)-k*h,(u+k)*(h-v+1))>THRESHOLD
            continue
        exact+=1
        q=alt(h,v,u,k)
        assert prob(q)==r['upper'] and int(q<=THRESHOLD)==int(r['reject'])
        if q<=THRESHOLD:
            m=int(r['max_k_nonrejected'])
            z=int(r['looser_V'])
            assert alt(h,v,u,m)>THRESHOLD>=alt(h,v,u,m+1)
            assert alt(h,v-z,u,k)>THRESHOLD>=alt(h,v-z+1,u,k)
            inverted+=1
    assert tested==TESTS
    print(tested,exact,inverted)


if __name__=='__main__':
    check_table()
