"""Verify all six manuscript tests by direct feature enumeration and fractions."""
from pathlib import Path
from collections import Counter
from fractions import Fraction as F
import csv,itertools
BASE=Path(__file__).resolve().parent/'resultats'
D=BASE/'03-transfer'
if not __debug__:
    raise RuntimeError('Assertions required')


def load(p):
    with p.open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def describe(s):
    words=s.split()
    assert len(words)==4
    return Counter((j,i,word if i==0 else word[i:] if i<0 else word[:i])
                   for n,word in enumerate(words,1) for j in (0,n) for i in (-2,-1,0,1,2))


def dot(x,y):
    return sum(v*y.get(k,0) for k,v in x.items())


def run():
    rows=load(BASE/'02-liens/stars.csv')
    info={r['locus']:r for r in rows}
    for report in load(D/'classification.csv'):
        ed,condition=report['sample'].split('_')
        ctr=[Counter() for _ in range(6)]
        cases=[]
        n=Counter()
        expected=[]
        for i,a in enumerate(rows[:-1]):
            b=rows[i+1]
            if int(a['rank'])%2 or a['page']!=b['page'] or a['colour']==b['colour']:
                continue
            if a[ed+'_hand']!=b[ed+'_hand']:
                continue
            if condition=='starts' and '0' in [a[ed+'_starts'],b[ed+'_starts']]:
                continue
            if condition=='geometry' and '0' in [a['matches'],b['matches']]:
                continue
            if all(len(r[ed+'_words'].split())==4 for r in (a,b)):
                expected.append(a['locus']+'-'+b['locus'])
        records=load(D/(report['sample']+'_choices.csv'))
        assert expected==[r['key'] for r in records]
        for r in records:
            a,b=map(info.get,r['key'].split('-'))
            if a['colour']=='C':
                a,b=b,a
            assert (a['colour'],b['colour'])==('R','C')
            i=int(r['block'])-1
            x=describe(a[ed+'_words'])
            x.subtract(describe(b[ed+'_words']))
            ctr[i].update(x)
            n[i]+=1
            cases.append((r,i,x))
        count=Counter()
        for r,i,x in cases:
            score=sum(F(dot(x,y),n[j]) for j,y in enumerate(ctr) if j!=i)/5
            assert score==F(int(r['numerator']),int(r['denominator']))
            count['win' if score>0 else 'loss' if score<0 else 'tie']+=1
        assert all(count[k]==int(report[k]) for k in ('win','loss','tie'))
        pairs={(i,j):F(dot(ctr[i],ctr[j]),n[i]*n[j]) for i,j in itertools.combinations(range(6),2)}
        outcomes=[sum(v*s[i]*s[j] for (i,j),v in pairs.items())/15
                  for s in itertools.product([-1,1],repeat=6)]
        asserted=load(D/(report['sample']+'_flips.csv'))
        assert outcomes==[F(int(r['numerator']),int(r['denominator'])) for r in asserted]
        assert sum(x>=outcomes[-1] for x in outcomes)==int(report['tails'])
        print(report['sample'],len(records),'exact')


if __name__=='__main__':
    run()
