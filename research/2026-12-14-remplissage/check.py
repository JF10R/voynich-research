"""Independent, rational check of nine manuscript decisions from windows.csv."""
import csv,json,itertools
from pathlib import Path
from fractions import Fraction as F
from collections import Counter,defaultdict
if not __debug__:
    raise RuntimeError('Use Python without -O')
results=Path(__file__).resolve().parent/'resultats'


def read(file):
    with open(results/file,encoding='utf8') as src:
        return list(csv.DictReader(src))


def score(seq):
    a=seq.split()
    assert len(a)==16
    seqset=sorted(set(a))
    return {(x,y):(1 if a.index(x)<a.index(y) else -1)-F(a.count(x)-a.count(y),a.count(x)+a.count(y))
               for x,y in itertools.combinations(seqset,2)}


def check(rows,top):
    d=defaultdict(Counter)
    n=Counter()
    part={}
    for r in rows:
        a,b=r['first'],r['previous']
        assert len(set(a.split()))==int(r['distinct']) and len(set(b.split()))==int(r['control'])
        sheet=r['sheet']
        n[sheet]+=1
        assert part.setdefault(sheet,r['part'])==r['part']
        d[sheet].update(score(a))
        d[sheet].subtract(score(b))
    assert len(rows)==int(top['windows'])
    assert max(int(r['distinct']) for r in rows)==int(top['max_unique'])
    assert sum(16-int(r['distinct']) for r in rows)==int(top['required'])
    fit=Counter()
    for s in n:
        if part[s]=='fit':
            fit.update({k:v/n[s] for k,v in d[s].items()})
    sums=[sum(v*fit[k] for k,v in d[s].items())/n[s]/int(top['fit']) for s in n if part[s]=='test']
    assert len(sums)==int(top['held']) and len(part)-len(sums)==int(top['fit'])
    assert abs(float(sum(sums)/len(sums))-float(top['mean']))<1e-8
    assert sum(v>F(1,10**10) for v in sums)==int(top['positive'])
    # Enumerate subset sums with multiplicity, comparing to zero exactly.
    values=[F()]
    for x in sums:
        values=values+[z+x for z in values]
    assert len(values)==int(top['draws'])
    exact=sum(z<=0 for z in values)
    assert sum(z<=F(1,2*10**10) for z in values)==int(top['hit'])
    assert exact*100>len(values) and top['pass_order']=='0'
    return dict(edition=top['edition'],scheme=top['scheme'],windows=len(rows),exact=exact,
                assignments=len(values),tied_at_zero=sum(v==0 for v in values))


def main():
    decisions=read('03-fins/decisions.csv')
    rows=read('03-fins/windows.csv')
    def selected(x):
        return [r for r in rows if (x['edition'],x['scheme'])==(r['edition'],r['scheme'])]
    audit=[check(selected(x),x) for x in decisions]
    assert len(audit)==9 and sum(q['windows'] for q in audit)==len(rows)
    commons=[r for r in rows if r['edition']=='common']
    assert [r['end'] for r in commons if int(r['distinct'])==14]==['f115v.36']
    points={x['seed'] for x in read('04-injections/trials.csv')}
    vals=read('04-injections/trials.csv')
    joint=[]
    for a in read('04-injections/summary.csv'):
        by={r['seed']:r for r in vals if a['rate']==r['rate'] and a['edition']==r['edition']}
        assert set(by)==points and len(points)==100
        assert sum(int(r['pass_order']) for r in by.values())==int(a['detected'])
        assert sum(int(r['right']) for r in by.values())==int(a['right'])
        if a['edition']=='ZL':
            b={r['seed']:r for r in vals if r['rate']==a['rate'] and r['edition']=='IT'}
            joint.append(dict(rate=int(a['rate']),both=sum(by[i]['pass_order']==b[i]['pass_order']=='1' for i in points)))
    doc=dict(verification=audit,both_editions=joint)
    (results/'verification.json').write_text(json.dumps(doc,sort_keys=True,indent=2)+'\n',encoding='utf8')
    print(doc)


if __name__=='__main__':
    main()
