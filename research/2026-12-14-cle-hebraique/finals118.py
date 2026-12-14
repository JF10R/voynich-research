"""Order-invariant necessary conditions on ordinary Hebrew final forms."""
from folio118 import *
DIR=OUT/'06-finales'


def incompatible(b):
    f=sum(i in FINAL for i in b)
    if f>1:
        return 'two_finals'
    if all(i in INTERNAL for i in b):
        return 'medial_only'
    return ''


def irregular(w):
    return w[-1] in INTERNAL or any(x in FINAL for x in w[:-1])


def counts(words,scope,kind):
    r=Counter(incompatible(w) for w in words)
    return dict(scope=scope,kind=kind,n=len(words),positions=sum(len(w) for w in words),
                unusual_order=sum(map(irregular,words)),two_finals=r['two_finals'],medial_only=r['medial_only'],
                impossible=len(words)-r[''],one_final=sum(sum(x in FINAL for x in w)==1 for w in words))


def checks():
    rng=random.Random(SEED+321)
    counter=0
    for n in range(1,6):
        for w in itertools.product('אכםךמ?',repeat=n):
            clear=[w] if '?' not in w else [tuple(x if x!='?' else 'א' for x in w)]
            # '?' can stand for an ordinary letter with no separate final form.
            oracle=any(not irregular(z) for x in clear for z in itertools.permutations(x))
            assert (not incompatible(w))==oracle
            counter+=1
    ledger=[]
    for s,name in [(wlc(),'WLC'),(dict(mt=maimonides()),'MT'),(dict(mt=maimonides(True)),'MT_joined')]:
        words=[w for doc in s.values() for ws in doc.values() for w in ws]
        raw=counts(words,name,'source')
        mixed=[''.join(rng.sample(w,len(w))) for w in words]
        shuffled=counts(mixed,name,'permutation')
        assert all(raw[k]==shuffled[k] for k in ('n','positions','two_finals','medial_only','one_final'))
        joined=[]
        # Remove boundary after each 10th word, never reuse a token.
        for k,w in enumerate(mixed):
            if k and k%10==0:
                joined[-1]+=w
            else:
                joined.append(w)
        final_words=[w for w in words if w[-1] in FINAL and not irregular(w)]
        pairs=[''.join(rng.sample(final_words,2)) for _ in range(1000)]
        doubled=counts(pairs,name,'forced_pairs')
        assert doubled['two_finals']==len(pairs)
        ledger.extend([raw,shuffled,counts(joined,name,'boundary_loss'),doubled])
    write(DIR/'witnesses.csv',ledger)
    dump(DIR/'gate.json',dict(words_enumerated=counter,pairs_per_source=1000,ok=True))
    print((DIR/'witnesses.csv').read_text())


def entries():
    raw=source('voynich.now').read_text('latin1').splitlines()
    headers={m[1]:m[2] for s in raw if (m:=re.fullmatch(r'<(f\d+[rv])>(.*)',s))}
    for ix,s in enumerate(raw,1):
        m=re.match(r'<(f(\d+)[rv])\.(\d+)>\s*(.*)',s)
        if not m:
            continue
        p,pg,line,expr=m.groups()
        if p=='f1r':
            scope='f1r' if line!='1' else 'training'
        elif "D'Imperio A" in headers.get(p,''):
            scope='A_other'
        elif 75<=int(pg)<=84:
            scope='balneo'
        elif 103<=int(pg)<=116:
            scope='stars'
        else:
            continue
        if p=='f1r':
            words=expr.split('{')[0].strip().rstrip('-#').split('.')
        else:
            expr=re.sub(r'\{[^}]*\}','?',expr)
            expr=expr.split('{')[0].strip().rstrip('-#')
            words=re.split(r'[.#-]+',expr)
        for k,w in enumerate(words,1):
            w=w.strip()
            if re.fullmatch('[A-Z0-9]+',w):
                yield dict(scope=scope,page=p,locus=p+'.'+line,source=ix,group=k,cipher=w)


def scan():
    assert load(DIR/'gate.json')['ok']
    records=list(entries())
    _,_,keys27=allkeys(27)
    detail=[]; total=[]; first=[]
    for scope in ('training','f1r','A_other','balneo','stars'):
        rows=[r for r in records if r['scope']==scope]
        if scope=='f1r':
            assert len(rows)==185
            assert [r['cipher'] for r in rows]==[r['cipher'] for r in read(TEST/'groups.csv')
                        if r['forms']=='27' and r['decision']!='uncertain']
        for num,key in enumerate(keys27,1):
            letter=next(x for x in key if key[x]=='ן')
            assert letter in ('M','P')
            batch=[]
            for row in rows:
                w=row['cipher']
                val=''.join(key.get(x,'?') for x in w)
                why=incompatible(val)
                if why:
                    batch.append(dict(**row,solution=num,nun=letter,reason=why))
            detail.extend(batch)
            if batch:
                first.append(batch[0])
            total.append(dict(scope=scope,solution=num,nun=letter,pages=len(set(r['page'] for r in rows)),
                n=len(rows),types=len(set(r['cipher'] for r in rows)),
                two_finals=sum(r['reason']=='two_finals' for r in batch),
                medial_only=sum(r['reason']=='medial_only' for r in batch),impossible=len(batch),
                forms=len(set(r['cipher'] for r in batch)),affected=len(set(r['page'] for r in batch))))
    write(DIR/'summary.csv',total)
    if detail:
        write(DIR/'conflicts.csv',detail)
        write(DIR/'first.csv',first)
    print((DIR/'summary.csv').read_text())
    if first:
        print((DIR/'first.csv').read_text())


if __name__=='__main__':
    checks()
    scan()
