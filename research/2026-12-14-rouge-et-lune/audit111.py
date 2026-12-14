"""Independent formulas from saved centre ranks and dates. No import of the experiment."""
import csv
from itertools import combinations
from pathlib import Path

HERE=Path(__file__).resolve().parent


def read(name):
    with open(HERE/name,encoding='utf-8') as f:
        return list(csv.DictReader(f))


def run():
    if not __debug__:
        raise RuntimeError('Requires assertions')
    stars=read('resultats/03-centres/centres.csv')
    pages={}
    for r in stars:
        if r['visual']=='?':
            assert r['page']=='f106r'
            continue
        pages.setdefault(r['page'],[]).append(int(r['visual']=='R'))
    # In every circular interval, mark count differs from its quota by strictly less than one.
    balanced=set()
    for marks in combinations(range(1,20),7):
        positions=set(marks)
        start=[int(n in positions) for n in range(1,20)]
        twice=start*2
        sums=[0]
        for x in twice:
            sums.append(sums[-1]+x)
        if all(abs(19*(sums[i+k]-sums[i])-7*k)<19 for k in range(1,10) for i in range(19)):
            balanced.add(tuple(start))
    # Intervals with length greater than nine are complements of shorter intervals.
    published=read('resultats/04-temoins/orientations.csv')
    candidates={tuple(int(str(i) in row['red'].split()) for i in range(1,20)) for row in published}
    assert len(balanced)==19 and candidates==balanced
    first=pages.pop('f103r')
    assert first==[int(i in {1,4,6,9,12,14,17}) for i in range(1,20)]
    assert tuple(first) in balanced
    metrics=read('resultats/05-report/summary.csv')[0]
    observed=sum(pages.values(),[])
    err=sum(v!=first[i%19] for i,v in enumerate(observed))
    minimum=sum(min(sum(x!=y for x,y in zip(page,cycle)) for cycle in balanced)
                for page in pages.values())
    assert err==int(metrics['continuous'])==160
    assert minimum==int(metrics['best_free'])==98
    assert len(observed)==304 and len(pages)==22
    assert sum(all(x!=y for x,y in zip(a,a[1:])) for a in pages.values())==17
    assert all(tuple(observed[j:j+19]) not in balanced for j in range(len(observed)-18))
    # Calendar XIV dates from the Julian paschal full moon rule using the epact.
    for r in read('denys.csv'):
        e=int(r['epact'])
        m,d=map(int,r['paschal_xiv'].split('-'))
        assert 21+(15-e)%30==31*(m-3)+d
    for r in read('resultats/04-temoins/masking.csv'):
        if r['model']!='all_origins' or int(r['hidden'])>5:
            continue
        hidden=int(r['hidden'])
        unique=0
        for s in combinations(range(19),hidden):
            count=sum(all(first[j]==x for j,x in enumerate(v) if j not in s) for v in balanced)
            assert count>=1
            unique+=count==1
        assert unique==int(r['unique_correct'])
    print('Independent interval, colour, XIV and masking checks passed.')


if __name__=='__main__':
    run()
