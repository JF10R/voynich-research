"""Independent controls for the additional bound on joint discards."""
from common120 import Search,blocks
from controls120 import blocks as passages,enc,SEED,OUT,h
from constraints120 import MODES
from itertools import product,combinations
from collections import Counter
import random


def brute(words,chars,budget,cap):
    weights=Counter(''.join(words))
    n=len(words)
    answer=n+1
    for values in product(range(5),repeat=len(chars)):
        # All labellings reached after removal of gaps between used ranks.
        if set(values)-{0}!=set(range(1,max(values)+1)):
            continue
        key=dict(zip(chars,values))
        silence=sum(f for x,f in weights.items() if key.get(x)==0)
        if silence>budget or not any(values):
            continue
        seq=[tuple(key[x]for x in w if key.get(x)) for w in words]
        penalties=0
        for w in seq:
            transitions=sum(a!=b for a,b in zip(w,w[1:]+w[:1]))
            penalties+=int(transitions>len(set(w)))
        if penalties>=answer:
            continue
        for j in set(values)-{0}:
            histogram=sorted((w.count(j)for w in seq),reverse=True)
            mass=sum(histogram)
            body=weights.total()-silence
            k=0
            for count in histogram:
                if cap*mass<=body:
                    break
                mass-=count
                body-=count
                k+=1
            penalties=max(penalties,k)
        answer=min(answer,penalties)
    return answer


def tests():
    rng=random.Random(SEED+92)
    hits=0;cases=0
    for i in range(80):
        abc='abcde'[:3+i%3]
        source=[''.join(rng.choices(abc,k=rng.randint(3,8)))for _ in range(8)]
        tab=Search(source,limit=4)
        for cap in (2,3,5):
            for budget in [0,tab.T//4]:
                v=tab.optimize(budget,cap)['lower']
                alt=brute(source,tab.chars,budget,cap)
                assert v==alt,(source,cap,budget,v,alt)
                hits+=int(v>0)
                cases+=1
    assert Search(['abac']*5+['b','c']*2).optimize(0,3)['lower']>0
    assert Search(['aabbcc','caabbc','ccbbaa']).optimize(0,3)['lower']==0
    # All planted trials are reproduced using their original PRNG path.
    rng=random.Random(SEED+1)
    from controls120 import fingerprint
    planted=iter(h.read(OUT/'planted.csv'))
    logs=[]
    for name,num,_,_,words in passages():
        if len(set(''.join(words)))!=22:
            continue
        for w in words:
            rng.sample(w,len(w))
        for mode in MODES:
            for noise in [False,True]:
                cipher,silent,k,share=enc(words,mode,noise,rng)
                assert fingerprint(cipher)==next(planted)['sha256']
                assert 5*share<=1
                r=Search(cipher)
                result=r.optimize(silent,5,success=k)
                assert result['lower']<=k
                logs.append(dict(book=name,block=num,mode=mode,noise=int(noise),
                       discarded=k,silent=silent,relaxed_solution_cost=result['lower']))
    assert next(planted,None) is None
    h.write(OUT/'joint.csv',logs)
    summary=dict(small=cases,small_nonzero=hits,minimal=2,planted=len(logs),passed=True)
    h.dump(OUT/'joint.json',summary)
    print(summary)


if __name__=='__main__':
    tests()
