"""Hold back starts, orientations, substitution tables, and middle letters."""
from controls117 import *
DST2=OUT/'02-depart'


def locate(p,q):
    matches=[]
    passed=[]
    for j in range(len(p)-N+1):
        for step in (+1,-1):
            a,b=p[j:j+N],q[j:j+N][::step]
            if same_message(a,b) is None:
                continue
            matches.append((j,step))
            if evaluate(a,b)[0]['accepted']:
                passed.append((j,step))
    return set(matches),set(passed)


def texts():
    archive=Path(os.environ['YALE'])/'latin-library.zip'
    assert sha(archive)=='bb2005dab0381196a44609e2ac70e323d9c2e89ec84614f8be7ea5323c37a32c'
    with zipfile.ZipFile(archive) as z:
        pins={k:v for k,v in PINS.items() if k.startswith('cicero/')}
        pins['caesar/gall1.txt']='4a5771c209e09e0fc41259189885ed6ed5d1d3f59d4d6be22c3d463fc73a5755'
        sequence={}
        for k,expected in pins.items():
            data=z.read('lat_text_latin_library-76229acaf02efd1964ac32009408a90b6f279758/'+k)
            assert hashlib.sha256(data).hexdigest()==expected
            raw=data.decode().split('[ 1 ]',1)[1]
            sequence[k]=re.sub('[^a-z]','',raw.lower()).replace('j','i').replace('v','u')
    return sequence


def run():
    assert json.loads((DST/'gate.json').read_text())['gate']
    streams=texts()
    rng=random.Random(SEED+11)
    pool=streams.pop('caesar/gall1.txt')
    records=[]
    for book,text in streams.items():
        for j in range(100):
            off=rng.randrange(len(pool)-100*N+1)
            carrier=pool[off:off+100*N]
            msg=text[j*N:(j+1)*N]
            true=rng.randrange(101-N)
            direction=rng.choice([1,-1])
            target=(true,direction)
            left=list(carrier[::N])
            right=list(carrier[N-1::N])
            # Same substitution dictionaries affect the signal and its entire carrier.
            alpha=sorted(set(msg+carrier))
            a=dict(zip(alpha,rng.sample(range(32),len(alpha))))
            b=dict(zip(alpha,rng.sample(range(32),len(alpha))))
            left=[a[x] for x in left]
            right=[b[x] for x in right]
            _,sham=locate(left,right)
            left[true:true+N]=[a[x] for x in msg]
            right[true:true+N]=[b[x] for x in msg[::direction]]
            possible,admitted=locate(left,right)
            assert target in possible
            actual=evaluate(left[true:true+N],right[true:true+N][::direction])
            assert actual[0]['free']==distinct(msg)
            ok=actual[0]['accepted']
            assert bool(ok)==(target in admitted)
            records.append(dict(source=book,sample=j+1,start=true+1,step=direction,
                possible=len(possible),admitted=len(admitted),answers=' '.join(
                    str(i+1)+('/+' if s==1 else '/-') for i,s in sorted(admitted)),
                expected=ok,exact=int(admitted=={target}),wrong_unique=int(len(admitted)==1 and target not in admitted),
                multiple=int(len(admitted)>1),blank_admitted=len(sham)))
    write(DST2/'decisions.csv',records)
    summary={k:sum(r[k] for r in records) for k in ['expected','exact','multiple','wrong_unique','blank_admitted']}
    summary.update(n=len(records),feasible=len(records),no_answer=sum(r['admitted']==0 for r in records))
    dump(DST2/'summary.json',summary)
    print(summary)


if __name__=='__main__':
    run()
