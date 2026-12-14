"""Retrospective power at matched frequency profiles. No change to pass criteria."""
from dispatch import *


def profile(x):
    a,b=Counter(x[:CUT]),Counter(x[CUT:])
    return sorted((a[w],b[w]) for w in (set(a)|set(b))-{0})


def scramble(source,values,rng):
    # Allocate groups of positions using only their multiplicities in the two parts.
    target=[0]*SIZE
    rooms=defaultdict(lambda:[[],[]])
    for k,(w,x) in enumerate(zip(source,values,strict=True)):
        if w:
            rooms[x][int(k>=CUT)].append(k)
    units=profile(source)
    rng.shuffle(units)
    units.sort(key=lambda z:(sum(z),z[0]),reverse=True)
    for symbol,(m,n) in enumerate(units,1):
        choices=[x for x,(a,b) in rooms.items() if len(a)>=m and len(b)>=n]
        if not choices:
            return None
        code=rng.choice(choices)
        for slots,t in zip(rooms[code],(m,n)):
            for j in rng.sample(slots,t):
                target[j]=symbol
                slots.remove(j)
    assert profile(target)==profile(source)
    assert [i for i,w in enumerate(source) if not w]==[i for i,w in enumerate(target) if not w]
    assert equations_match(target,values)
    if set(constraints(source[:CUT]))==set(constraints(target[:CUT])):
        return None
    if len(units)<=len(rooms):
        return None
    return target


def draws(bank):
    trials=[]
    design=[]
    aborts=[]
    rng=random.Random(121410401)
    eligible_zl=list(windows('ZL','split',[]))
    saved=table(OUT/'04-manuscrit/predictions.csv')
    for i,(tag,seq) in enumerate(eligible_zl):
        assert saved[i]['signature']==tag['signature']
        if not eligible(seq[:CUT]):
            continue
        for attempt in range(1,101):
            doc,pos,vals=bank.sample(rng,0)
            c=scramble(seq,vals,rng)
            if c is not None:
                break
        if c is None:
            aborts.append(i)
            continue
        pred=[j for j in range(CUT,SIZE) if c[j] and c[j] in c[:CUT]]
        opts=[(x,y) for x,y in itertools.combinations(pred,2) if vals[x]!=vals[y]]
        common=dict(target=i,origin=doc,begin=pos,tries=attempt,original=saved[i]['status'])
        trials.append((0,c))
        design.append(dict(**common,kind='positive',left='',right='',signature=digest(bytes(c))))
        if opts:
            x,y=rng.choice(opts)
            swapped=c[:]
            swapped[x],swapped[y]=swapped[y],swapped[x]
            assert not equations_match(swapped,vals)
            assert profile(swapped)==profile(seq)
            trials.append((0,swapped))
            design.append(dict(**common,kind='swap',left=x,right=y,signature=digest(bytes(swapped))))
    return trials,design,aborts


def main(work):
    bank=Bank(work)
    trials,design,missed=draws(bank)
    rows=[]
    for x,y in zip(design,evaluate_batch(bank,'paired',trials),strict=True):
        assert y['matches']>0
        if y['matches']==1:
            assert (y['ref'],y['offset'])==(x['origin'],x['begin'])
        r=dict(**x,**y)
        r['room']=int(r['predictable']>=6 and r['forms']>=3)
        assert r['matches']!=1 or not r['room'] or r['status']==('success' if r['kind']=='positive' else 'wrong')
        rows.append(r)
    out=OUT/'09-appariement'
    save(out/'runs.csv',rows,'target origin begin tries original kind left right signature '+COLUMNS+' room')
    audit=dict(aborted=missed,draws=sum(r['tries'] for r in rows if r['kind']=='positive')+100*len(missed))
    def count(tag,subset):
        tally=Counter(x['status'] for x in subset)
        audit[tag]=dict(n=len(subset),unique=sum(x['matches']==1 for x in subset),**tally)
    for label in ['positive','swap']:
        rs=[r for r in rows if r['kind']==label]
        sub=[r for r in rs if r['room']]
        count(label,rs)
        count(label+'_room',sub)
        count(label+'_originally_tested',[r for r in sub if r['original']=='wrong'])
        count(label+'_8_13_room',[r for r in sub if 8<=r['edges']<=13])
    t=audit['positive_room']
    audit['rate_met']=10*t.get('success',0)>=9*t['n'] and not audit['swap'].get('success',0)
    dump(out/'summary.json',audit)
    print(audit)


if __name__=='__main__':
    main(Path(sys.argv[1]))
