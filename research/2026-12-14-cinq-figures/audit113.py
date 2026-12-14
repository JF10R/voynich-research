"""Cross-check candidate and placement counts with integer angles and Boolean tables."""
from csv import DictReader,DictWriter
from decimal import Decimal
from itertools import permutations
from pathlib import Path
import numpy as np

BASE=Path(__file__).resolve().parent/'resultats'
THIRD=BASE/'03-cinq'
DEST=BASE/'04-controle'
RADIX=10**7
TURN=360*RADIX


def fixed(t):
    f=Decimal(t)*RADIX
    assert f==int(f)
    return int(f)


def rows(p):
    with p.open(encoding='utf8') as f:
        return list(DictReader(f))


def save(p,data):
    with p.open('w',encoding='utf8',newline='') as f:
        w=DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(data)


def run():
    assert __debug__
    report=[]
    witnesses=[]
    DEST.mkdir(parents=True,exist_ok=True)
    annual=rows(BASE/'02-restitution/grid.csv')
    positions=rows(THIRD/'loci.csv')
    data={(int(r['year']),r['sign'],int(r['k'])):fixed(r['phase']) for r in annual}
    assert len(data)==len(annual)==200*30*5
    all_years=range(1301,1501)
    for case in rows(THIRD/'selection.csv'):
        named=case['scope']=='named'
        offsets=[0,19] if int(case['reprise']) else [0]
        ranks=[list(range(int(r['first']),int(r['last'])+1)) if case['restriction']=='same_ring'
               else list(range(1,31)) for r in positions]
        indexes=[0,3] if named else list(range(5))
        sizes=[len(ranks[i]) for i in indexes]
        any_hit=np.zeros(sizes,dtype=bool)
        year_hit=np.zeros(200-offsets[-1],dtype=bool)
        bound=fixed(case['max_error'])
        new,full={},{}
        for i in indexes:
            a=np.array([[data[y,positions[i]['sign'],k] for k in ranks[i]] for y in all_years],dtype='int64')
            for obj,ok in ((new,(a<=bound)|(a>=TURN-bound)),(full,(np.abs(a-TURN//2)<=bound))):
                obj[i]=ok[:-19]&ok[19:] if offsets[-1] else ok
        for i,j in ([(0,3)] if named else permutations(indexes,2)):
            hit=new[i][:,:,None] & full[j][:,None,:]
            pair=hit.any(axis=0)
            year_hit|=hit[:,ranks[i].index(int(positions[i]['k'])),ranks[j].index(int(positions[j]['k']))]
            if named:
                any_hit|=pair
                if case['year']=='1408' and case['restriction']=='same_sign':
                    for t,k,l in zip(*np.nonzero(hit)):
                        witnesses.append(dict(reprise=case['reprise'],start=1301+int(t),
                          gemini=ranks[i][k],virgo=ranks[j][l],max_error=case['max_error'],
                          same_rings=int(6<=ranks[i][k]<=21 and 19<=ranks[j][l]<=30)))
            else:
                shape=[sizes[z] if z in (i,j) else 1 for z in indexes]
                any_hit|=(pair if i<j else pair.T).reshape(shape)
        assert int(year_hit.sum())==int(case['years_no_worse'])
        assert year_hit[int(case['year'])-1301]
        assert int(any_hit.sum())==int(case['placements_no_worse'])
        assert any_hit.size==int(case['placements'])
        report.append(dict(reprise=case['reprise'],scope=case['scope'],restriction=case['restriction'],
            bound=case['max_error'],qualifying_starts=' '.join(map(str,np.where(year_hit)[0]+1301)),
            count=int(any_hit.sum()),total=any_hit.size))
    assert len(report)==10 and witnesses
    save(DEST/'witnesses.csv',witnesses)
    save(DEST/'crosscheck.csv',report)
    print('All ten year and placement counts agree to the stored precision.')


if __name__=='__main__':
    run()
