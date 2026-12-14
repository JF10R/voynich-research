"""Blind pretext checks. No manuscript input dependency."""
from order import *
import unicodedata,zipfile
ALPHA='abcdefghilmnopqrstuxyz'
FORMULA='inprincipioeratv'.replace('v','u')
assert len(FORMULA)==LEN
DST=OUT/'01-temoins'


def source(name):
    pin=next(r for r in table(HERE.parent/'2026-12-14-alphabet-de-ligne/SOURCES.csv') if r['path']==name+'.zip')
    path=Path(os.environ['PLACE_91'])/pin['path']
    assert digest(path.read_bytes())==pin['sha256']
    with zipfile.ZipFile(path) as z:
        t=z.read(name+'.txt').decode('utf-8-sig')
    text=''.join(re.sub('^[^ ]+ [0-9]+:[0-9]+ ','',l.lower()) for l in t.splitlines())
    text=unicodedata.normalize('NFKD',text).translate(str.maketrans('jvwk','iuuc'))
    x=re.sub('[^a-z]','',text)
    assert set(x)<=set(ALPHA)
    return x


def panels(words,seed):
    rng=random.Random(seed)
    ids=list(range(2*len(ALPHA)))
    rng.shuffle(ids)
    key={x:ids[2*i:2*i+2] for i,x in enumerate(ALPHA)}
    links=[(a,b) for x,y in itertools.combinations(ALPHA[:LEN],2) for a in key[x] for b in key[y]]
    picks=rng.sample(range(0,len(words)-LEN,LEN),32*6*2)
    def code(w):
        return [rng.choice(key[c]) for c in w]
    packets=defaultdict(dict)
    for s in range(32):
        board=defaultdict(list)
        for i in range(6):
            a=picks[(s*6+i)*2]
            b=picks[(s*6+i)*2+1]
            first=code(words[a:a+LEN])
            second=code(words[b:b+LEN])
            added=code(ALPHA[:LEN])
            randomised=rng.sample(added,LEN)
            for tag,present in [('table',added),('half',added if rng.random()<.5 else first),
                                ('shuffled',randomised),('absence',first),('formula',code(FORMULA))]:
                board[tag].append(pair(present,second))
        for k,records in board.items():
            packets[k][s]=average(records)
    return packets,links,digest(' '.join(map(str,picks)).encode())


def simulations():
    rows=[]
    for j,name in enumerate(['latVUC_vpl','ita1885_vpl']):
        txt=source(name)
        for i in range(50):
            seed=1090100+j*50+i
            packets,links,hashval=panels(txt,seed)
            for tag,sheets in packets.items():
                fit={s:v for s,v in sheets.items() if s<16}
                held={s:v for s,v in sheets.items() if s>=16}
                values,pred,projections=test(fit,held,seed)
                right=sum(pred.get((a,b),-pred.get((b,a),0.))>TOL for a,b in links)
                rows.append(dict(case=tag,book=name,seed=seed,slots=hashval,correct=right,total=len(links),**values))
    stats={}
    for k in packets:
        part=[r for r in rows if r['case']==k]
        assert len(part)==100
        stats[k]=dict(alerts=sum(r['pass_order'] for r in part),
                      good=sum(r['correct'] for r in part),all=sum(r['total'] for r in part),
                      accuracy=sum(r['correct'] for r in part)/sum(r['total'] for r in part))
    save(DST/'trials.csv',rows)
    ok=(stats['table']['alerts']>=90 and stats['table']['accuracy']>=.90 and
        stats['absence']['alerts']<=5 and stats['shuffled']['alerts']<=5)
    dump(DST/'summary.json',dict(qualified=ok,by_case=stats))
    print(stats,ok,flush=True)


def no_message():
    p=ROOT/'voynich_phase6/data/timm_generated_text.txt'
    data=p.read_text(encoding='utf8')
    rows=[]
    notices=[]
    for i,w in enumerate(data.splitlines(),1):
        if not w or w.startswith('#'):
            continue
        assert re.fullmatch('[a-z. ]+',w)
        seq=[q for s in re.findall('[a-z]+',w) for q in RUNS.findall(s)]
        if len(seq)>=LEN:
            rows.append((i,seq[-LEN:]))
    for i in range(0,len(rows)-5,6):
        notices.append((rows[i+5][1],rows[i+4][1]))
    n=len(notices)//6
    order=sorted(set(x for a,b in notices for x in a+b))
    rng=random.Random(1090000)
    rng.shuffle(order)
    assert len(order)>=LEN
    synthetic={}
    for add in [False,True]:
        all_={i:average([pair(order[:LEN] if add else a,b) for a,b in notices[6*i:6*i+6]]) for i in range(n)}
        val,_,_=test({k:d for k,d in all_.items() if k<n//2},{k:d for k,d in all_.items() if k>=n//2},1090011)
        synthetic['added' if add else 'original']=val
    info=dict(sha256=digest(p.read_bytes()),lines=len(rows),units=n,order=order[:LEN],scores=synthetic)
    print(info)
    dump(DST/'timm.json',info)


if __name__=='__main__':
    assert load(DST/'math.json')['words']==9840
    no_message()
    simulations()
