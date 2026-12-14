"""Positive and negative gates. Does not open either manuscript transcription."""
from optimize106 import *
import contextlib,importlib.util,os,random,re,types,zipfile
OLD=ROOT/'voynich_20261028/controls'
DEST=OUT/'01-temoins'
EXT=Path(os.environ['PLACE_91'])
PINS={'references/naibbe_tables.csv':'434683bbae338737f88b14dde7f2f1e74c9b3b4ba8ee06b7a3b0ac08cfbae533',
      'generated/naibbe_ciphertext.txt':'0a513353388ab77af3650c2e9906bc8d5d9563f90bee3fa34ebc7f4089891f60',
      'naibbe_cv_vc_reuse.py':'542fbd28602c256974a525baac62d8d5f4bf7a18a6d5f91805b86baff57ca025',
      'input/nathist_book16.txt':'7d105774267c4b474777b53b8aa693aea3b4f35b722f9fb1de702db77d1d1fe7'}


def brute(bank,budget):
    # Choose which words to leave out or use intact and all possible cuts.
    costs={k:sum(bank.values())*3 for k in GOALS}
    ways=0
    for segs in itertools.product(*(range(-1,len(w)) for w in bank)):
        U,P,S,off=set(),set(),set(),set()
        ways+=1
        for w,s in zip(bank,segs):
            if s<0:
                off.add(w)
            elif s==0:
                U.add(w)
            else:
                P.add(w[:s])
                S.add(w[s:])
        mx=max(map(len,(U,P,S)))
        sm=sum(map(len,(U,P,S)))
        if not off:
            costs['size']=min(mx,costs['size'])
            costs['sum_min']=min(sm,costs['sum_min'])
        for mode,test in [('outside',mx<=budget),('free',sm<=3*budget)]:
            if test:
                for k,v in [('types',len(off)),('tokens',sum(bank[t] for t in off))]:
                    key=mode+'_'+k
                    costs[key]=min(costs[key],v)
    return ways,costs


def toy():
    rng=random.Random(106743)
    tests=[]
    for n in range(1,7):
        for j,seq in enumerate(itertools.combinations(('a','b','aa','ab','ba','bb'),n)):
            tests.append({w:rng.randint(1,6) for w in seq})
    for i in range(50):
        data=[''.join(z) for n in [1,2,3,4] for z in itertools.product('ab',repeat=n)]
        tests.append({w:rng.randint(1,6) for w in rng.sample(data,rng.randint(2,6))})
    tally=Counter()
    for n,bank in enumerate(tests):
        for b in (0,1,2):
            size,exact=brute(bank,b)
            result=compute(bank,budget=b)
            tally['cases']+=1
            tally['enumerated']+=size
            for name,(_,z,_) in result.items():
                for goal,bound in exact.items():
                    assert z[goal]<=bound,(n,name,goal,z,exact)
                    tally['valid']+=1
                tally['exact_'+name]+=int(z[name]==exact[name])
    # Tiny but decisive condition: all nonempty prefixes and suffixes of
    # different words are disjoint. The minimum *total* is their count.
    for n in range(1,26):
        data={chr(97+j)+'ab'+chr(97+j):1 for j in range(n)}
        vals=compute(data,['sum_min','free_types'],(n-1)//3)
        assert vals['sum_min'][1]['sum_min']==n
        assert vals['free_types'][1]['free_types']==n-3*((n-1)//3)>0
        tally['separated']+=1
    print(dict(tally),flush=True)
    return tally


def generator():
    for name,d in PINS.items():
        assert sha((OLD/name).read_bytes())==d
    # Only the csv loader uses pandas. Substitute the standard reader on
    # this pinned two-column CSV. Never change third-party source files.
    def loader(path):
        assert Path(path).resolve()==(OLD/'references/naibbe_tables.csv').resolve()
        with Path(path).open(encoding='utf-8-sig',newline='') as fh:
            rows=list(csv.DictReader(fh))
        assert len(rows)==414 and all(set(r)=={'code','glyphs'} and r['glyphs'] for r in rows)
        return {k:[r[k] for r in rows] for k in ('code','glyphs')}
    before=sys.modules.get('pandas')
    try:
        sys.modules['pandas']=types.SimpleNamespace(read_csv=loader)
        source=OLD/'naibbe_cv_vc_reuse.py'
        spec=importlib.util.spec_from_file_location('naibbe106',source)
        ci=importlib.util.module_from_spec(spec)
        with contextlib.chdir(OLD):
            spec.loader.exec_module(ci)
    finally:
        if before is not None:
            sys.modules['pandas']=before
        else:
            sys.modules.pop('pandas')
    ci.RESPACING_MODE='random'
    ci.ENABLE_SHORT_RANGE_REUSE=False
    ci.ENABLE_LONG_RANGE_REUSE=False
    ci.UNAMBIGUOUS=True
    rows=defaultdict(set)
    for code,g in ci.placeholder_to_glyph.items():
        rows[code.split('_')[0]].add(g)
    key=tuple(rows[k] for k in ('unigram','prefix','suffix'))
    assert list(map(len,key))==[137,138,138]
    return ci,key


def secrets(name,ci):
    refs=read(HERE.parent/'2026-12-14-alphabet-de-ligne/SOURCES.csv')
    pin=next(r for r in refs if r['path']==name+'.zip')
    data=EXT/pin['path']
    assert sha(data.read_bytes())==pin['sha256']
    with zipfile.ZipFile(data) as z:
        text=z.read(name+'.txt').decode('utf-8-sig')
    words=[]
    for line in text.splitlines():
        m=re.fullmatch(r'\S+ \d+:\d+ (.*)',line)
        if m:
            words.append(re.sub('[^a-z]','',ci.clean_line(m[1])))
    return ''.join(words),pin


def gen_input():
    ci,key=generator()
    # An exact regression to test dependencies and seed handling.
    ptext=(OLD/'input/nathist_book16.txt').read_text()
    random.seed(20261028)
    enc=lambda x: ci.encrypt_naibbe(x,ci.naibbe_tables,ci.placeholder_to_glyph,use_78=False)
    pliny=[' '.join(enc(x)) for raw in ptext.splitlines() if (x:=ci.clean_line(raw))]
    assert sha(('\n'.join(pliny)+'\n').encode())==PINS['generated/naibbe_ciphertext.txt']
    yield 'Pliny','random',20261028,'published',' '.join(pliny).split(),key
    pins={}
    for j,name in enumerate(['latVUC_vpl','ita1885_vpl']):
        seq,pin=secrets(name,ci)
        pins[name]=pin
        for i,mode in enumerate(['random','cv','vc']):
            ci.RESPACING_MODE=mode
            seed=106041+i+j*3
            random.seed(seed)
            start=random.randrange(100000,len(seq)-25000)
            letters=seq[start:start+9000]
            tokens=sum([enc(letters[x:x+90]) for x in range(0,len(letters),90)],[])
            assert all(re.fullmatch('[a-z]+',w) for w in tokens)
            yield name,mode,seed,'fresh',tokens,key
            # Fixed-width, independently sampled names from a small alphabet.
            # Each role gets its own 138 distinct strings on 23*6 code points.
            gen=random.Random(seed+100000)
            syll=[''.join(w) for w in itertools.product('aieynodlr',repeat=3)]
            rooms=[gen.sample(syll,138) for _ in range(3)]
            symbols=sorted(set(ci.clean_line('abcdefghijklmnopqrstuvwxyz')))
            assert len(symbols)==23
            def value(k,x):
                return rooms[k][6*symbols.index(x)+gen.randrange(6)]
            out=[]
            for unit in ci.respace_plaintext(letters):
                assert len(unit) in (1,2)
                out.append(value(0,unit[0]) if len(unit)==1 else value(1,unit[0])+value(2,unit[1]))
            yield name,mode,seed+100000,'random_key',out,tuple(map(set,rooms))
    dump(DEST/'pins.json',dict(external=pins,regression=PINS))


def verified(tokens,key):
    u,p,s=key
    assert max(map(len,key))<=138
    assert all(w in u or any(w[:i] in p and w[i:] in s for i in range(1,len(w))) for w in tokens)


def alter(tokens,seed):
    r=random.Random(seed+30000)
    yield 'clean',tokens,0
    drop=tokens[:1]
    for w in tokens[1:]:
        if r.random()<0.03:
            drop[-1]+=w
        else:
            drop.append(w)
    yield 'merged',drop,len(tokens)-len(drop)
    yield 'letter_shuffle',[''.join(r.sample(w,len(w))) for w in tokens],-1


def main():
    tiny=toy()
    rows=[]
    for name,mode,seed,source,words,key in gen_input():
        verified(words,key)
        for kind,obs,k in alter(words,seed):
            # The optimizer sees a Counter only. The underlying strings and
            # key remain outside. Use the two necessary budget objectives.
            bank=Counter(obs)
            goals=['size','outside_tokens']
            values=compute(bank,goals)
            res=stats([v[1] for v in values.values()])
            if kind=='clean':
                assert res['size']<=138 and res['sum_min']<=414
            if k>=0:
                assert max(res[z] for z in GOALS[2:])<=k
            rows.append(dict(source=source,origin=name,mode=mode,seed=seed,kind=kind,
                             tokens=len(obs),types=len(bank),deleted=k,
                             digest=sha(' '.join(obs).encode()),**res))
            print(source,name,mode,kind,len(bank),res['size'],res['outside_tokens'],k,flush=True)
    save(DEST/'cases.csv',rows,'source origin mode seed kind tokens types deleted digest '+' '.join(GOALS))
    assert len(rows)==39
    dump(DEST/'checks.json',dict(qualified=True,known=1,new_original_tables=6,new_keys=6,
                                 toy=tiny,highs=hp.Highs().version(),numpy=np.__version__))


if __name__=='__main__':
    main()
