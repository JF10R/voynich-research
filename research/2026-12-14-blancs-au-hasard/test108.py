"""Exact decisions. Publish the arguments and the exact tails for every potentially positive test."""
from sample import *
PROOF=OUT/'03-certificats'
TEST=OUT/'04-hypergeom'
MARKS=('*q','y*','yq')
ALL=sorted((set(string.ascii_lowercase+'*')))
PROPERTIES=sorted(x+y for x in ALL for y in ALL if x+y!='**')
assert len(PROPERTIES)==728


def compute(tag,mode,h,v,u,k):
    rows=[]
    for label in PROPERTIES:
        H,V=h[label],v[label]
        skip=not_low(H,V,u,k) and label not in MARKS
        p=Fraction(1) if skip else tail(H,V,u,k)
        ok=p<=THRESHOLD
        # Compute inverse only for actual rejections (others deliver no upper
        # bound at the observed table minimum).
        more=loosen(H,V,u,k) if ok else ''
        limit=highk(H,V,u,k) if ok else ''
        rows.append(dict(tag=tag,mode=mode,mark=label,H=H,V=V,U=u,K=k,unconfirmed=H-V,
             upper='' if skip else prob(p),reject=int(ok),max_k_nonrejected=limit,looser_V=more))
    return rows


def run():
    known=load_data()
    ledger=[]
    summary=[]
    for r in read(PROOF/'allocations.csv'):
        tag=r['tag']
        mode=r['mode']
        h,v,u,b=known[tag]
        path=PROOF/r['file']
        assert r['digest']==sha(path.read_bytes())
        cert=decode(path)
        info=check(b,cert)
        assert all(r[k]==str(x) for k,x in info.items())
        k=info['outside_tokens' if mode=='fixed' else 'free_tokens']
        assert int(r['bound'])==k
        results=compute(tag,mode,h,v,u,k)
        selected=[d for d in results if d['reject']]
        top=min(selected,key=lambda d:float(d['upper'])) if selected else None
        record=dict(tag=tag,mode=mode,K=k,U=u,all_hits=len(selected),best=top['mark'] if top else '',
                    tail=top['upper'] if top else '')
        print(tag,mode,k,len(selected),record['best'],record['tail'],flush=True)
        summary.append(record)
        ledger.extend(results)
    assert len(ledger)==TESTS
    sentry=[d for d in ledger if d['mark'] in MARKS]
    common=[]
    for dom in ('AB','A','B'):
        for mode in ['fixed','free']:
            matches=Counter(r['mark'] for r in ledger if r['tag'].split('-')[1]==dom and
                            r['mode']==mode and r['reject'])
            common.extend(dict(dom=dom,mode=mode,mark=k) for k in sorted(matches) if matches[k]==3)
    save(TEST/'summary.csv',summary,' '.join(summary[0]))
    save(TEST/'all.csv',ledger,' '.join(ledger[0]))
    save(TEST/'sentries.csv',sentry,' '.join(sentry[0]))
    save(TEST/'shared.csv',common,'dom mode mark')


if __name__=='__main__':
    run()
