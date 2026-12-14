"""Two historical carriers and exact tests of the edge algorithms."""
from borders import *
import os,html,zipfile
DST=OUT/'01-etalon'
PINS={'sedulius.solis.txt':'64bc69051ef802266e8b61c1d3f7c01be4a3b264b281497ee2ebf4089e5fa2d2',
 'cicero/amic.txt':'d96f12c5f4e21eb8f007de82e97a0704e7331b44dffac0b9cd83d41ffa29c8c8',
 'cicero/off1.txt':'19c67e6b012721e17eb105a8caae80649e77fdd07e73e56de334743fb20865be'}


def references():
    collection=Path(os.environ['YALE'])/'latin-library.zip'
    assert sha(collection)=='bb2005dab0381196a44609e2ac70e323d9c2e89ec84614f8be7ea5323c37a32c'
    originals={}
    with zipfile.ZipFile(collection) as z:
        for loc,pin in PINS.items():
            b=z.read('lat_text_latin_library-76229acaf02efd1964ac32009408a90b6f279758/'+loc)
            assert hashlib.sha256(b).hexdigest()==pin
            originals[loc]=b.decode()
    ald=Path(os.environ['BORDS'])/'aldhelm-preface.html'
    assert sha(ald)=='2f7051ff849b3847f52c9516f70c7b0dce24d2d9b744031fd4733090e5edfef9'
    s=ald.read_text(encoding='utf8')
    src=s[s.index('Arbiter, aethereo'):].split('</p>')[0]
    rows=html.unescape(re.sub('<[^>]*>','',re.sub('<br[^>]*>',r'\n',src)))
    poem=[re.sub('[^A-Z]','',q.upper()) for q in rows.splitlines() if q.strip()]
    assert len(poem)==N,len(poem)
    a=''.join(x[0] for x in poem)
    b=''.join(x[-1] for x in poem)
    assert a==b=='ALDHELMVSCECINITMILLENISVERSIBVSODAS' and distinct(a)==15
    song=[x.strip() for x in originals['sedulius.solis.txt'].splitlines() if x.strip()][3:-3]
    assert len(song)==92
    front=''.join(s[0] for s in song[::4])
    end=''.join(re.sub('[^a-z]','',s.lower())[-1] for s in song[3::4])
    assert front=='ABCDEFGHIKLMNOPQRSTVXYZ' and distinct(front)==ALPHA and distinct(end)<ALPHA
    dump(DST/'edges.json',dict(aldhelm_left=a,aldhelm_right=b,sedulius_left=front,sedulius_right=end))
    yield 'aldhelm',0,a
    for doc,txt in originals.items():
        if not doc.startswith('cicero/'):
            continue
        raw=txt[txt.index('[ 1 ]'):]
        stream=re.sub('[^a-z]','',raw.lower()).replace('j','i').replace('v','u')
        assert len(stream)>=N*200
        for j in range(101,201):
            yield doc.split('/')[1][:-4],j,stream[(j-1)*N:j*N]


def fresh(x,rng,variants=1):
    labels=sorted(set(x))
    chars=rng.sample(range(10**7,10**8),len(labels)*variants)
    return [chars[labels.index(c)*variants+rng.randrange(variants)] for c in x]


def simulations():
    log=[]
    rng=random.Random(SEED)
    refs=list(references())
    assert len(refs)==201
    for source,k,msg in refs:
        for orientation in (+1,-1):
            left,right=fresh(msg,rng),fresh(msg[::orientation],rng)
            for v in (1,3):
                a,b=(left,right) if v==1 else (fresh(msg,rng,v),fresh(msg[::orientation],rng,v))
                for masks in (0,5):
                    u,w=a[:],b[:]
                    for side in (u,w):
                        for i in rng.sample(range(N),masks):
                            side[i]='?'
                    score,classes=evaluate(u,w[::orientation])
                    assert classes==replay(u,w[::orientation]) and score['free']>=distinct(msg)
                    values={}
                    assert all(values.setdefault(group,ch)==ch for group,ch in zip(classes,msg))
                    if v==1:
                        assert score['possible'] and score['judged']==score['correct']
                        if not masks:
                            assert score['free']==distinct(msg)
                            assert bool(score['accepted'])==(score['judged']>=6 and score['types']>=3)
                            if source=='aldhelm':
                                assert score['accepted']
                    log.append(dict(source=source,case=k,orientation=orientation,kind='valid',
                            variants=v,masked=masks,known=distinct(msg),**score))
            suffix=right[::orientation]
            shuffled=rng.sample(suffix,N)
            score,_=evaluate(left,shuffled)
            log.append(dict(source=source,case=k,orientation=orientation,kind='shuffle',
                            variants=1,masked=0,known=distinct(msg),**score))
            pair=next(((i,j) for i in range(CUT,N) if left[i] in left[:CUT]
                        for j in range(CUT,N) if suffix[j]!=suffix[i]),None)
            if pair:
                i,j=pair
                suffix[i],suffix[j]=suffix[j],suffix[i]
                score,_=evaluate(left,suffix)
                assert not score['possible'] and score['correct']<score['judged']
                log.append(dict(source=source,case=k,orientation=orientation,kind='swap',
                            variants=1,masked=0,known=distinct(msg),**score))
    summary=[]
    by=defaultdict(list)
    for r in log:
        by[r['source'],r['kind'],r['variants'],r['masked']].append(r)
    for (src,kind,v,m),items in by.items():
        summary.append(dict(source=src,kind=kind,variants=v,masked=m,n=len(items),
                    possible=sum(r['possible'] for r in items),accepted=sum(r['accepted'] for r in items),
                    predicted=sum(r['judged'] for r in items),correct=sum(r['correct'] for r in items),
                    bound_valid=sum(r['free']>=r['known'] for r in items) if kind=='valid' else ''))
    write(DST/'cases.csv',log)
    write(DST/'summary.csv',summary)
    eligible=[r for r in log if r['kind']=='valid' and r['source']!='aldhelm'
                  and r['variants']==1 and r['masked']==0 and r['accepted']]
    assert len(set((r['source'],r['case']) for r in eligible))>=100
    false=[r for r in log if r['kind']=='shuffle']
    assert 100*sum(r['accepted'] for r in false)<len(false)
    return len(eligible),len(false)


def partitions(n):
    state=[0]
    def extend(high):
        if len(state)==n:
            yield tuple(state)
            return
        for v in range(high+2):
            state.append(v)
            yield from extend(max(high,v))
            state.pop()
    yield from extend(0)


def brute():
    # Enumerate ALL equality patterns of the underlying plaintext. A pattern is
    # feasible iff each observed code on one side always maps to one class.
    cases=0
    for n in range(1,5):
        parts=list(partitions(n))
        patterns=list(itertools.product('ab?',repeat=n))
        def compatible(x,p,injective):
            for i,j in itertools.combinations(range(n),2):
                if '?' in (x[i],x[j]):
                    continue
                if x[i]==x[j] and p[i]!=p[j]:
                    return False
                if injective and x[i]!=x[j] and p[i]==p[j]:
                    return False
            return True
        ok={(x,b):set(p for p in parts if compatible(x,p,b)) for x in patterns for b in (False,True)}
        for a,b in itertools.product(patterns,repeat=2):
            matches=ok[a,False]&ok[b,False]
            assert len(set(congruence(a,b)))==max(len(set(p)) for p in matches)
            assert (same_message(a,b) is not None)==bool(ok[a,True]&ok[b,True])
            cases+=1
    return cases


def parse_checks():
    rows=['<%>shol.oty.cth<$>','aiin.ol,dy<->ch', '?.ar.dy', '[q:o]kal.olee',
            'ytedy.l@185;','cph.yaiii','dair.shey<!corr?>']
    marks=[('sh','cth'),('a','ch'),('?','y'),('?','ee'),('y','?'),('cph','iii'),('d','?')]
    for row,ends in zip(rows,marks):
        assert edge(row,'mark')==ends
        assert edge(row,'char')==(ends[0][0],ends[1][-1])
    rng=random.Random(SEED+7)
    tokens='abcdefghiklmnopqrstuvxyz'
    assert len(tokens)>=ALPHA
    seq=''.join(rng.sample(tokens,ALPHA))
    for mode in ('mark','char'):
        for k in range(ALPHA):
            shuffled=rng.sample(seq,ALPHA)
            a,b=zip(*(edge('<%>'+s+'.ol.'+t+'<$>',mode) for s,t in zip(seq,shuffled)))
            for values in (a,b):
                assert distinct(values)==ALPHA
                copy=list(values)
                copy[k]=copy[k-1]
                assert distinct(copy)==ALPHA-1
    return len(rows)*2+2*ALPHA*2*2


if __name__=='__main__':
    checked=brute()
    parsed=parse_checks()
    successes,controls=simulations()
    report=dict(gate=True,brute_cases=checked,edge_checks=parsed,accepted_pure_prose=successes,shuffled=controls)
    print(report)
    dump(DST/'gate.json',report)
