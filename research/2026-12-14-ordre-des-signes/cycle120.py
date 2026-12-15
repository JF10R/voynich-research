"""Two four-symbol certificates beyond the local triple-count bound."""
from data120 import *
from cross120 import read_cd
from constraints120 import maximal_vertices
from itertools import permutations
from collections import Counter

PROOFS={
   'A':('2M4F','XIVBFYU603PWNMDQJ4TK7HLG',
       [('f3r.19.w7','4O2AM'),('f19v.8.w5','4OFS2'),('f16r.1.w3','29FAM')]),
   'B':('RU24','TNYI6UDJBM2VRXQ3WG7HKL05',
       [('f26v.2.w1','2ARAU'),('f77v.7.w3','49RS2'),('f43r.10.w11','4UPAR')])
}


def follows(w,order,mode):
    z=[order.index(x) for x in w if x in order]
    if mode=='L':
        return sorted(z)==z
    return (sum(a>b for a,b in zip(z,z[1:]+z[:1]))<=1 or
        (mode=='D' and sum(a<b for a,b in zip(z,z[1:]+z[:1]))<=1))


def run():
    root=HOME/'resultats'
    basic=h.read(root/'03-bornes/ranks.csv')
    keys=h.read(HOME.parent/'2026-12-14-cle-hebraique/resultats/03-ligne/keys.csv')
    readings=defaultdict(dict)
    for r in keys:
        assert r['forms']=='27' and r['witness']=='Moment'
        readings[r['solution']][r['code']]=r['value']
    assert len(readings)==4
    for d in readings.values():
        assert d['O']=='י' and d['E']=='ש' and len({d[c]for c in 'APM'})==3
        for w in ('APAM','OEOE'):
            assert not any(follows(w,k,'D') for k in permutations(sorted(set(w))))
    rows=[];examples=[];signals=[]
    for g,events in read_cd().items():
        words=dict(events)
        assert len(words)==len(events)
        table=Table(words.values())
        group,witness,sources=PROOFS[g]
        pivot=group[0]
        required=[]
        for j,(loc,token) in enumerate(sources):
            assert words[loc]==token
            triple=pivot+group[j+1]+group[(j+1)%3+1]
            extracted=''.join(c for c in token if c in triple)
            assert sorted(triple)==sorted(extracted) and follows(extracted,triple,'C')
            required.append(extracted)
            examples.append(dict(group=g,loc=loc,token=token,cut=pivot,order=triple))
        assert not any(all(follows(row,order,'C')for row in required) for order in permutations(group))
        for mode in MODES:
            raw=next(r for r in basic if r['script']=='CD' and r['scope']=='full' and r['group']==g and
                    r['mode']==mode and r['discard']=='0')
            constraints=table.obstruction(mode,0)
            if mode=='C':
                constraints.append(table.mask(group))
            upper=maximal_vertices(len(table.chars),constraints).bit_count()
            order=witness if mode=='C' else raw['attained_order']
            assert set(order)<=set(table.chars) and len(set(order))==len(order)==upper
            assert all(follows(w,order,mode)for w in words.values())
            kept=sum(table.weights[x] for x in order)
            rows.append(dict(group=g,mode=mode,local=raw['upper'],exact=upper,order=order,signs=kept,total=table.total,
                 active_tokens=sum(not set(order).isdisjoint(w) for w in words.values()),tokens=table.n))
        for loc,w in events:
            if w in ('OEOE','OROR','AJAJ','ARAR','8989','898989','APAM','OEOEOE'):
                signals.append(dict(group=g,loc=loc,token=w))
    h.write(root/'05-verification/orders.csv',rows)
    h.write(root/'05-verification/triples.csv',examples)
    h.write(root/'05-verification/examples.csv',signals)
    print(rows)


if __name__=='__main__':
    run()
