"""Select on missingness. Same fair removal experiment, no false transcription."""
from bench108 import *


def test():
    ledger=[]
    for seed in range(108240,108340):
        lines=inputs(seed)
        rows,true=encode(lines,'fair')
        selected=[z for z in rows if not any(x=='a' and i and i not in z[1] for i,x in enumerate(z[0]))]
        h,v,u,b=inventory(selected)
        lost=len(selected)*23-u
        proof,_,_=optimize(b,'outside_tokens',6)
        k=check(b,proof,6)['outside_tokens']
        assert k<=lost and h['*a']==v['*a']
        p=tail(h['*a'],v['*a'],u,k)
        ledger.append(dict(seed=seed,lines=len(selected),removed_all=true,removed_kept=lost,
                           H=h['*a'],V=v['*a'],U=u,K=k,tail=prob(p),reject=int(p<=THRESHOLD)))
    print(sum(r['reject'] for r in ledger),sum(r['lines'] for r in ledger))
    save(OUT/'05-lacunes/selected.csv',ledger,' '.join(ledger[0]))


if __name__=='__main__':
    test()
