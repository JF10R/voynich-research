"""Positional audit decided after the month-only test, no preferred orientation."""
from calendar105 import *
import os
OUT5=OUT/'05-cercle'


def turns(seq):
    for arr in (seq,seq[::-1]):
        for i in range(len(arr)):
            yield arr[i:]+arr[:i]


def all_blocks(n,width):
    # Cut at any of the inscription gaps. Walk in either direction from
    # any date. A single missing day may lie in any of width-1 inner gaps,
    # or in the part of the month outside the circle.
    assert n>width
    out=set()
    for start in range(n):
        for skip_after in range(width):
            a=tuple(1+(start+j+int(j>skip_after))%n for j in range(width))
            out.update(turns(a))
    return out


def by_deletion(n,width):
    result=set()
    for missing in range(1,n+1):
        cycle=[j for j in range(1,n+1) if j!=missing]
        for i in range(len(cycle)):
            block=tuple((cycle+cycle)[i:i+width])
            for j in range(width):
                for d in [-1,1]:
                    result.add(tuple(block[(j+d*k)%width] for k in range(width)))
    return result


def crosses(a,b,c,d):
    # The two pairs are (a,c) and (b,d), with distinct endpoints.
    low,high=sorted((a,c))
    return (low<b<high)!=(low<d<high)


def admits(labels):
    return labels[0]==labels[2] and labels[1]==labels[3]


def mask(days,seq,spots):
    return tuple(seq[days[k]-1] for k in spots)


def positive(books):
    nturn=0
    for q in itertools.combinations(range(1,10),4):
        true=set(turns(q))
        for perm in itertools.permutations(q):
            assert (perm in true)==crosses(*perm)
            nturn+=1
    toy=0
    for n in range(6,11):
        for r in range(4,n):
            assert all_blocks(n,r)==by_deletion(n,r)
            toy+=1
    blocks=all_blocks(30,15)
    assert blocks==by_deletion(30,15)
    controls=[]
    rng=random.Random(1050615)
    for name,s in books.items():
        months=s[6]
        for trial in range(100):
            missing=rng.randint(1,30)
            seq=[d for d in range(1,31) if d!=missing]
            i=rng.randrange(29)
            step=rng.choice([-1,1])
            v=tuple(seq[(i+j*step)%29] for j in range(15))
            a=rng.randrange(15)
            sample=v[a:]+v[:a]
            assert sample in blocks
            use=set(months)
            cipher=rng.sample(range(1,10001),len(use))
            enc=dict(zip(sorted(use),cipher))
            actual=tuple(enc[months[d-1]] for d in sample)
            eq=[(l,r) for l,r in itertools.combinations(range(15),2) if actual[l]==actual[r]]
            cleared=sum(all(months[b[l]-1]==months[b[r]-1] for l,r in eq) for b in blocks)
            assert cleared>=1
            controls.append(dict(book=name,trial=trial,kind='historical',pairs=len(eq),
                                 gap_inside=int(missing not in {1+(v[0]-1+j*step)%30 for j in range(15,30)}),
                                 placements=cleared))
    watch=(2,3,4,11)
    for trial in range(100):
        x=rng.randrange(30)
        missed=1+((x+rng.randint(1,14))%30)
        full=[1+(x+k)%30 for k in range(16)]
        days=rng.choice(list(turns(tuple(d for d in full if d!=missed))))
        f=list(range(1,31))
        for a,b in [(2,4),(3,11)]:
            f[days[b]-1]=f[days[a]-1]
        assert admits(mask(days,f,watch)) and crosses(*(days[i] for i in watch))
        count=sum(admits(mask(p,f,watch)) for p in blocks)
        assert count>0
        controls.append(dict(book='planted',trial=trial,kind='crossed',pairs=2,
                             gap_inside=1,placements=count))
    save(OUT5/'controls.csv',controls,'book trial kind pairs gap_inside placements')
    # Negative check: no repetition is possible in an all-distinct string.
    assert not any(admits(mask(p,range(30),watch)) for p in blocks)
    return blocks,dict(order_tests=nturn,toy_wheels=toy,blocks=len(blocks),
                       controls=len(controls),historical_with_repeats=sum(r['pairs']>0 for r in controls if r['kind']=='historical'),
                       historical_with_repeats_and_gap=sum(r['pairs']>0 and r['gap_inside'] for r in controls if r['kind']=='historical'),
                       distinct_negative=0)


def run():
    banks=read_ids()
    blocks,qa=positive(banks)
    print(qa,flush=True)
    rows=table(OUT/'04-lectures/align.csv')
    data={r['locus']:r for r in rows}
    ring=[data[f'f72r2.{i}'] for i in range(7,22)]
    pos=tuple(j for j,r in enumerate(ring) if r['three'].startswith(('okal|','okaly|')))
    assert pos==(2,3,4,11)
    assert [ring[i]['three'] for i in pos]==['okal|ohae','okaly|ohae9']*2
    assert data['f73v.27']['three']==ring[pos[0]]['three']
    assert data['f72v3.17']['three']==ring[pos[1]]['three']
    projections=sorted({tuple(p[i] for i in pos) for p in blocks})
    assert all(crosses(*x) for x in projections)
    tally=[]
    ends=[]
    free=[]
    every=[]
    for name,s in banks.items():
        june=s[6]
        first=second=both=0
        for q in projections:
            u=[june[d-1] for d in q]
            first+=u[0]==u[2]
            second+=u[1]==u[3]
            ok=admits(u)
            both+=ok
            if ok:
                every.append(dict(book=name,days=' '.join(map(str,q)),A=u[0],B=u[1]))
        sets=defaultdict(list)
        for d,u in enumerate(june,1):
            sets[u].append(d)
        # Audit after the initial enumeration: drop both cross-month
        # links as well as the consecutive block. Unordered pair of chords.
        pairs=[(u,x) for u,li in sets.items() for x in itertools.combinations(li,2)]
        for (u,(a,c)),(v,(b,d)) in itertools.combinations(pairs,2):
            if len({a,b,c,d})==4:
                free.append(dict(book=name,unit_1=u,unit_2=v,days_1=f'{a} {c}',days_2=f'{b} {d}',
                                 crossed=int(crosses(a,b,c,d))))
        choices=[]
        for m in (12,8):
            local=[(u,x) for u,li in sets.items() if u in s[m] for x in itertools.combinations(li,2)]
            choices.append(local)
        orders=compatible=0
        for (u,(a,c)),(v,(b,d)) in itertools.product(*choices):
            if len({a,b,c,d})!=4:
                continue
            orders+=1
            check=crosses(a,b,c,d)
            compatible+=check
            ends.append(dict(book=name,unit_A=u,unit_B=v,days_A=f'{a} {c}',days_B=f'{b} {d}',
                             order=''.join('A' if i in (a,c) else 'B' for i in sorted((a,b,c,d))),
                             crossed=int(check)))
        tally.append(dict(book=name,blocks=len(blocks),projections=len(projections),
                          first=first,second=second,both=both,free_sets=orders,crossed=compatible))
        print(tally[-1])
    save(OUT5/'summary.csv',tally,'book blocks projections first second both free_sets crossed')
    save(OUT5/'possible.csv',every,'book days A B')
    save(OUT5/'cyclic.csv',ends,'book unit_A unit_B days_A days_B order crossed')
    save(OUT5/'no_links.csv',free,'book unit_1 unit_2 days_1 days_2 crossed')
    dump(OUT5/'checks.json',qa)
    digest='45f7caf4b58744fdcd4928887661b56a135538a5a40a24fea6ca6c5239898269'
    assert sha((Path(os.environ['CAL105'])/'1006203.jpg').read_bytes())==digest
    dump(OUT5/'image.json',dict(sha256=digest,url='https://collections.library.yale.edu/iiif/2/1006203/full/full/0/default.jpg'))


if __name__=='__main__':
    run()
