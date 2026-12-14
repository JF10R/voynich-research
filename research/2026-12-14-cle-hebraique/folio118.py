"""Diagnostic only. No output word is proposed as a reading."""
from transfer118 import *


def allkeys(n):
    orig=next((c,p) for ref,m,c,p in versions() if ref=='Moment' and m==27)
    c,p=orig
    tab=classes(c,p)
    model=tuple((a,tuple(normal(y,n) for y in b)) for a,b in tab)
    known=list(keys(model))
    assert set(map(as_tuple,known))==set(map(as_tuple,
            backtrack(c,[normal(w,n) for w in p],False)))
    return c,model,known


def test():
    assert not load(CAL/'gate.json')['passed']
    lex,_=corpora()
    full={w for verses in wlc().values() for ws in verses.values() for w in ws}
    events=[(f'f1r.{i}',k,w,None) for i,(_,words) in original().items() if i!=1
                       for k,w in enumerate(words,1)]
    rng=random.Random(SEED+225)
    log=[]
    shams=[]
    res=[]
    for n in [27,22]:
        c,g,table=allkeys(n)
        d=dictionary(lex,n)
        allwords=dictionary(full,n)
        stat,detail=report(g,d,c,events,False,allwords)
        for r in detail:
            s=r['cipher']
            got=r.pop('forced')
            if r['decision'] not in ('uncertain','seen','repeat'):
                candidates={bag(''.join(k[z] for z in s)) for k in table if set(s)<=set(k)}
                assert got==(next(iter(candidates)) if len(candidates)==1 else '')
            # Keep positions and counts only. No purported translation is emitted.
            log.append(dict(forms=n,**r))
        group=[r for r in detail if r['lexemes']!='']
        symbols=sorted(set(''.join(''.join(ys) for _,ys in g)))
        words=[predicted(g,r['cipher']) for r in group]
        assert len(words)==stat['forced']
        fullcount=sum(w in allwords for w in words)
        controls=[]
        for k in range(999):
            recode=dict(zip(symbols,rng.sample(symbols,len(symbols))))
            shu=[bag(''.join(recode[x] for x in w)) for w in words]
            kept=sum(w in d for w in shu)
            controls.append(kept)
            shams.append(dict(forms=n,run=k+1,covered=kept,complete=sum(w in allwords for w in shu),
                         singleton=sum(len(d.get(w,()))==1 for w in shu)))
        res.append(dict(forms=n,**stat,complete=fullcount,
             min_sham=min(controls),median_sham=sorted(controls)[499],max_sham=max(controls),
             as_good=sum(y>=stat['covered'] for y in controls),
             as_poor=sum(y<=stat['covered'] for y in controls)))
    write(TEST/'summary.csv',res)
    write(TEST/'groups.csv',log)
    write(TEST/'controls.csv',shams)
    print(*res,sep='\n')


if __name__=='__main__':
    test()
