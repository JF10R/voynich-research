"""Controls from two historical texts and planted two-quality diagrams."""
from wheel import *
OUTPUT=OUT/'01-controles'
WALTERS='c29438b3f7a0d773dcc866adc68efe5cdfae8b3963eecbfb8f55b6ac354e018c'
BIZZARRI='430b5eceb19d8efd802e09239e9f1d0ca0410cb77a20b114b549a84ac1bcbec7'
WALPINS=[(2,4),(2,4),(2,4),(2,4)]
CASTPINS=[(17,19),(10,12),(9,11),(33,35)]
SIZES=[(19,27,26,35),(55,50,49,65)]


def historical():
    root=Path(os.environ['ROTA'])
    walters=' '.join(checksum(root/'walters73.html',WALTERS).decode().split())
    groups=re.findall('“([^”]+)”',walters[walters.index('“Ignis calidus et siccus'):])[:8]
    elems=[s.rstrip(',.').lower().split()[:4] for s in groups[:4]]
    seasons=[s.rstrip(',.').lower().split()[4:] for s in groups[:4]]
    humours=[s.rstrip(',.').lower().split() for s in groups[4:]]
    assert list(map(len,elems))==[4]*4 and list(map(len,seasons))==[4,4,3,4]
    bizz=checksum(root/'secreto3.htm',BIZZARRI).decode().splitlines()
    prose=[]
    for i in [69,71,73,75]:
        text,=[l for l in bizz if f'id="kn{i}"' in l]
        raw=html.unescape(re.sub('<[^>]+>','',text)).split('«')[-1].split('»')[0]
        prose.append(re.findall('[a-záéíóúñç]+',raw.lower()))
    assert list(map(len,prose))==[149,125,111,190]
    short=[a[l-1:r] for a,(l,r) in zip(prose,CASTPINS)]
    assert [a[1] for a in short]==['e']*4
    return {'elements':(elems,WALPINS,'agreement'),
        'seasons':(seasons,[(2,4),(2,4),(2,3),(2,4)],'agreement'),
        'humours':(humours,[(3,5),(2,4),(2,4),(2,4)],'none'),
        'pairs':(short,[(1,3)]*4,'same'),
        'prose':(prose,CASTPINS,'same')}


def encode(raw,rng):
    alphabet=sorted(set(''.join(''.join(row) for row in raw)))
    cipher=rng.sample(alphabet,len(alphabet))
    table=str.maketrans(dict(zip(alphabet,cipher)))
    encoded=[[w.translate(table) for w in row] for row in raw]
    return encoded,str.maketrans(dict(zip(cipher,alphabet)))


def targets(data,pins):
    return tuple(tuple(sorted([row[i-1],row[j-1]])) for row,(i,j) in zip(data,pins,strict=True))


def correct(asked,answer):
    return sum(q=={pair} for q,pair in zip(asked,answer,strict=True))


def assess(raw,pins,mode,rng):
    data,key=encode(raw,rng)
    known=targets(data,pins)
    cycles,asked,obs=evaluate(data,mode)
    info=stats(cycles,asked,obs)
    info.update(correct=correct(asked,known),recovered=int(known in {rendered(s) for s in cycles}))
    readable=[]
    for i,pair in enumerate(targets(raw,pins)):
        guesses=sorted(tuple(sorted(w.translate(key) for w in x)) for x in asked[i])
        readable.append(dict(held=i+1,true_pair=' '.join(pair),options=len(guesses),
              included=int(pair in guesses),forecast=' '.join(guesses[0]) if len(guesses)==1 else '',
              correct=int(guesses==[pair])))
    return info,readable


def reference_tests(bench,rng):
    summaries=[]
    predictions=[]
    for title,(data,pins,main) in bench.items():
        for mode in MODES:
            info,readable=assess(data,pins,mode,rng)
            if main==mode:
                assert info['recovered'],(title,mode)
            if max(map(len,data))<10:
                assert evaluate(data,mode)[0]==independent(data,mode)
            summaries.append(dict(witness=title,model=mode,expected=int(mode==main),**info))
            predictions.extend(dict(witness=title,model=mode,**r) for r in readable)
    write(OUTPUT/'historical.csv',summaries)
    write(OUTPUT/'historical_forecasts.csv',predictions)
    return summaries


def plant(mode,j,rng,pool):
    roots=['calid','humid','frigid','sicc'] if mode=='agreement' else ['caliente','umido','frio','seco']
    suffixes=['us','us','a','a'] if mode=='agreement' else ['']*4
    rng.shuffle(roots)
    rng.shuffle(suffixes)
    rows=[]
    pins=[]
    for i,size in enumerate(SIZES[j%2]):
        row=rng.choices(pool,k=size)
        d=rng.randint(1,2)
        a=rng.randrange(size-d)
        roots_here=rng.sample([roots[i-1],roots[i]],2)
        row[a],row[a+d]=[w+suffixes[i] for w in roots_here]
        rows.append(row)
        pins.append((a+1,a+d+1))
    return rows,pins


def damage(data,pins,rng):
    x=[row[:] for row in data]
    h=rng.randrange(4)
    j=rng.choice(pins[h])-1
    x[h][j]='xxxxzzzz'
    return x


def small_cases(rng):
    checks=0
    decoys=[]
    for model in MODES:
        for j in range(24):
            short=[['x']*3 for i in range(4)]
            radicals=['ab','bc','cd','da']
            ends=['']*4 if model=='same' else (['','']+['a','a'] if j%2 else ['ad','ad','d','d'])
            rng.shuffle(ends)
            for n,row in enumerate(short):
                row[0]=radicals[n-1]+ends[n]
                row[-1]=radicals[n]+ends[n]
            assert evaluate(short,model)[0]
            for order in permutations(range(4)):
                data=[short[i] for i in order]
                observed=evaluate(data,model)[0]
                expected=all((order[i]-order[i-1])%4 in (1,3) for i in range(4))
                assert observed==independent(data,model) and bool(observed)==expected
                checks+=1
            broken=damage(short,[(1,3)]*4,rng)
            cycles=evaluate(broken,model)[0]
            assert cycles==independent(broken,model)
            gold=targets(short,[(1,3)]*4)
            assert gold not in {rendered(x) for x in cycles}
            decoys.append(dict(model=model,trial=j+1,cycles=len(cycles),
                     false_use_of_common_x=int(any('x' in p for x in cycles for p in rendered(x)))))
            checks+=1
    write(OUTPUT/'damaged_short.csv',decoys)
    return checks


def run():
    rng=random.Random(SEED)
    bench=historical()
    checks=small_cases(rng)
    ref=reference_tests(bench,rng)
    exclude={'caliente','umido','frio','seco'}|{r+s for r in ('sicc','calid','frigid','humid') for s in ('us','a')}
    pool=[w for row in bench['prose'][0] for w in row if w not in exclude]
    sims=[]
    summary=[]
    for mode in MODES:
        for j in range(100):
            data,pins=plant(mode,j,rng,pool)
            positive,_=assess(data,pins,mode,rng)
            assert positive['recovered']
            damaged=damage(data,pins,rng)
            cipher,_=encode(damaged,rng)
            neg=evaluate(cipher,mode)
            sims.append(dict(model=mode,test=j+1,size=sum(SIZES[j%2]),**positive,
                      false_cycles=len(neg[0]),false_fit=stats(*neg)['fit']))
        runs=[r for r in sims if r['model']==mode]
        right=sum(x['correct'] for x in runs)
        bad=sum(x['false_cycles']>0 for x in runs)
        examples=[r for r in ref if r['model']==mode and r['expected']]
        recall=all(r['recovered'] for r in examples+runs)
        summary.append(dict(model=mode,tests=len(runs),recovered=sum(x['recovered'] for x in runs),
              questions=4*len(runs),unique=sum(x['unique'] for x in runs),correct=right,
              removed_accepted=bad,history_recovered=sum(x['recovered'] for x in examples),
              history_tests=len(examples),logical_gate=int(recall),prediction_gate=int(
              recall and right>=360 and bad<1)))
    write(OUTPUT/'planted.csv',sims)
    write(OUTPUT/'summary.csv',summary)
    dump(OUTPUT/'audit.json',dict(short_comparisons=checks,sectors=4,letters_permuted=True))
    print(summary)


if __name__=='__main__':
    run()
