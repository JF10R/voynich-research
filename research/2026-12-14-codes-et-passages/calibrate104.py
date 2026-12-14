"""Permutation invariants, independent tiny-bank check and full-bank recovery."""
from engine import *
from fractions import Fraction


def ratio(x):
    n=len(x)
    a=sum(u==v for u,v in itertools.pairwise(x))
    b=sum(i*(i-1) for i in Counter(x).values())
    return Fraction(n*a,b) if b else None


def brute_short():
    assert equations_match('aabcde','AABCBC') and equations_match('adbcbc','AABCBC')
    assert [ratio(s) for s in ('AABCBC','aabcde','adbcbc')]==[1,3,0]
    totals=Counter()
    for code in itertools.product(range(3),repeat=6):
        c=sum(x==y for x,y in itertools.pairwise(code))
        for key in itertools.product(range(2),repeat=3):
            s=[key[x] for x in code]
            assert sum(x==y for x,y in itertools.pairwise(s))>=c
            x,y=ratio(code),ratio(s)
            totals['codes_and_keys']+=1
            totals['larger' if x>y else 'smaller' if x<y else 'equal']+=1
    return dict(totals=totals,example=[dict(seq=s,ratio=str(ratio(s)))
                                       for s in ('AABCBC','aabcde','adbcbc')])


def small(work):
    rng=random.Random(rng_seed)
    docs=[]
    for n in [95,96,97,127,128,129,158,159,160,161,224,235]:
        words=[''.join(rng.choices('abc',k=rng.choice([1,1,1,2]))) for i in range(n)]
        second=words[:]
        second[5:8]=[''.join(second[5:8])]
        second[-14:-12]=[''.join(second[-14:-12])]
        docs.append((words,second))
    docs.append((['a']*193,['aa']*96+['a']))
    with (work/'small.bin').open('wb') as fh:
        for idx,(a,b) in enumerate(docs):
            letters=''.join(a)
            assert letters==''.join(b)
            fh.write(struct.pack('<IIII',idx,len(a),len(b),len(letters)))
            fh.write(letters.encode('ascii'))
            codes=anonymise(a+b)
            arr=codes+list(map(len,a+b))
            fh.write(struct.pack('<%dI'%len(arr),*arr))
    entries={}
    for doc,(a,b) in enumerate(docs):
        for lev,s in enumerate((''.join(a),a,b)):
            pos=0
            for i in range(len(s)-SIZE+1):
                prefix=tuple(s[i:i+CUT])
                key=(doc,0 if not lev else 1,pos,tuple(map(len,prefix)))
                if key not in entries:
                    entries[key]=(lev,i,prefix)
                pos+=len(s[i])
    queries=[]
    for level in range(2):
        for d in range(1,64):
            s=[0]*CUT
            s[63-d]=s[63]=1
            queries.append((level,s))
        for i in range(90):
            ids=rng.sample(range(64),rng.randrange(3,50))
            seq=[0]*64
            for j in ids:
                seq[j]=rng.randrange(1,3+i%4)
            seq[4]=seq[11]=8
            queries.append((level,seq))
    # The all-a final document is compatible with EVERY equality pattern.
    # A second, independent toy bank below removes it to exercise uniqueness.
    hits,_=find(work,'tiny',queries,work/'small.bin')
    unique=0
    for (level,seq),hit in zip(queries,hits):
        valid=[(k,layout,j) for k,(layout,j,ref) in entries.items()
               if k[1]==level and equations_match(seq,ref)]
        assert len(valid)==hit['count'],(hit,len(valid))
        if len(valid)==1:
            (doc,_,offset,_),layout,j=valid[0]
            assert (hit['doc'],hit['letter'],hit['layout'],hit['offset'])==(doc,offset,layout,j)
            unique+=1
    # Remove the final record, retaining identical binary encoding.
    tail=16+193+8*(193+97)
    (work/'tiny_unique.bin').write_bytes((work/'small.bin').read_bytes()[:-tail])
    entries={k:v for k,v in entries.items() if k[0]!=len(docs)-1}
    verify=[]
    for k,(layout,i,t) in entries.items():
        if i%31==0:
            verify.append((k[1],anonymise(t)))
    second,_=find(work,'tiny_unique',verify,work/'tiny_unique.bin')
    for (level,seq),hit in zip(verify,second):
        valid=[(k,layout,j) for k,(layout,j,ref) in entries.items()
               if k[1]==level and equations_match(seq,ref)]
        assert len(valid)==hit['count'] and len(valid)>0
        if len(valid)==1:
            (doc,_,offset,_),layout,j=valid[0]
            assert (hit['doc'],hit['letter'],hit['layout'],hit['offset'])==(doc,offset,layout,j)
            unique+=1
    assert unique>0
    return dict(base=len(hits),second=len(second),unique=unique,exact=len(hits)+len(second))


def seal(rng,vals,level):
    book={}
    for u in vals:
        if u not in book:
            book[u]=2 if level else rng.randint(2,6)
    ciphertext=[(v,int(rng.randrange(5)==0) if level else rng.randrange(book[v])) for v in vals]
    return anonymise(ciphertext)


def instances(bank,rng,level):
    accepted=0
    reasons=Counter()
    batch=[]
    labels=[]
    while accepted<40:
        reasons['draws']+=1
        assert reasons['draws']<100000
        doc,pos,vals=bank.sample(rng,level)
        s=seal(rng,vals,level)
        assert equations_match(s,vals)
        assert sum(x==y for x,y in itertools.pairwise(s))<=sum(x==y for x,y in itertools.pairwise(vals))
        if len(set(s))<=len(set(vals)):
            reasons['no_variants']+=1
            continue
        if not eligible(s[:CUT]):
            reasons['weak_fit']+=1
            continue
        n,k=predictable(s)
        if n<6 or k<3:
            reasons['weak_suffix']+=1
            continue
        assert len(vals)==SIZE
        options=[(i,j) for i,j in itertools.combinations(range(CUT,SIZE),2)
                 if s[i] in s[:CUT] and s[j] in s[:CUT] and vals[i]!=vals[j]]
        if not options:
            reasons['no_different_values']+=1
            continue
        left,right=rng.choice(options)
        swap=list(s)
        swap[left],swap[right]=s[right],s[left]
        mix=list(s)
        rng.shuffle(mix)
        assert s!=mix and not equations_match(swap,vals)
        for kind,text in [('positive',s),('swap',swap),('mix',mix)]:
            batch.append((level,text))
            labels.append(dict(trial=accepted,kind=kind,origin=doc,source_position=pos,
                               ciphertext_sha256=digest(bytes(text)),left=left,right=right))
        accepted+=1
    return batch,labels,dict(reasons)


def main(work):
    out=OUT/'02-tests'
    dump(out/'ratio.json',brute_short())
    dump(out/'tiny.json',small(work))
    bank=Bank(work)
    inputs=[]
    labels=[]
    summary={}
    for level in range(2):
        b,l,r=instances(bank,random.Random(rng_seed+level+1),level)
        inputs.extend(b)
        labels.extend(l)
        summary[level]=r
        print(level,r,flush=True)
    rows=[]
    for r,label in zip(evaluate_batch(bank,'blind',inputs),labels,strict=True):
        if label['kind']=='positive':
            assert r['matches']>0
            if r['matches']==1:
                assert (r['ref'],r['layout'],r['offset'])==(
                    label['origin'],r['level'],label['source_position'])
        rows.append(dict(**label,**r))
    save(out/'calibration.csv',rows,'trial kind origin source_position ciphertext_sha256 left right '+COLUMNS)
    for lev in range(2):
        s=summary[lev]
        for k in ('positive','swap','mix'):
            cases=[z for z in rows if z['level']==lev and z['kind']==k]
            s[k]=dict(Counter(c['status'] for c in cases))
        s['qualified']=s['positive'].get('success',0)>=36 and not any(
            s[name].get('success',0) for name in ('swap','mix'))
    dump(out/'calibration.json',summary)
    print(summary,flush=True)


if __name__=='__main__':
    main(Path(sys.argv[1]))
