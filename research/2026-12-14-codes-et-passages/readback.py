"""Short certificate verification using real normalized strings and no solver or NumPy."""
from common import *


def verify(work):
    directory=OUT/'13-court'
    def text(p):
        with p.open(encoding='latin1') as f:
            return f.read().splitlines()
    raw={k:text(SOURCE/file) for k,file in [('ZL','ZL3b-n.txt'),('IT','IT2a-n.txt')]}
    lines={}
    pair_ledger=defaultdict(Counter)
    freq=defaultdict(Counter)
    for record in table(HERE.parent/'2026-12-14-rotation-des-signes/resultats/02-lignes/concordance.csv'):
        g=record['group']
        loc=record['tag'].split('#')[0]
        rows=[]
        for ed,data in raw.items():
            s=data[int(record[ed])-1]
            assert s.startswith('<'+loc+',')
            tail=s.split('>',1)[1].strip()
            words=re.sub(r'^<%>|<\$>$|<@\w=[\w@]+>','',tail).split('.')
            assert all(re.fullmatch('[a-z]+',x) for x in words)
            rows.append(words)
        a,b=rows
        assert a==b and loc not in lines
        lines[loc]=(g,a)
        freq[g].update(a)
        pair_ledger[g].update(x for x,y in zip(a,a[1:]) if x==y)
    assert len(lines)==917
    assert lines['f88r.27']==('A','qokol chol qokol qokol chol cheey or aiin oldal'.split())
    assert lines['f108v.52']==('B','saiin cheol qokeedy qokeedy chedy qokeey cheal llchey daiin okeey qokeey'.split())
    assert lines['f75r.38']==('B','qokeedy qokeedy qokedy qokedy qokeedy ldy'.split())
    assert lines['f96r.7'][0]=='A' and lines['f96r.7'][1][1]==lines['f96r.7'][1][5]=='or'
    tests={ 'A':(9,lambda t,j:t[j]==t[j+2]==t[j+3] and t[j+1]==t[j+4]),
            'B':(11,lambda t,j:t[j+2]==t[j+3] and t[j+5]==t[j+10])}
    ledger={(r['cls'],int(r['doc']),int(r['layout'])):r for r in table(directory/'layout.csv')}
    assert len(ledger)==7950
    hits=defaultdict(dict)
    for r in table(directory/'hits.csv'):
        key=(r['cls'],int(r['doc']),int(r['layout']))
        pos=int(r['start'])
        assert pos not in hits[key]
        hits[key][pos]=r
    files=table(OUT/'01-references/register.csv')
    states=Counter()
    count=0
    at=Path(work)/'streams.bin'
    with at.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==load(OUT/'01-references/index.json')['sha256']
        for idx,r in enumerate(files):
            f.seek(int(r['offset']))
            doc,n,m,h=struct.unpack('<IIII',f.read(16))
            assert doc==idx
            letters=f.read(h).decode('ascii')
            f.seek((m+n)*4,1)  # Intentionally bypass the word IDs.
            for layout,size in [(1,n),(2,m)]:
                if not size:
                    continue
                sizes=struct.unpack('<'+'I'*size,f.read(4*size))
                off=0
                words=[]
                for length in sizes:
                    words.append(letters[off:off+length])
                    off+=length
                assert off==h
                assert digest(' '.join(words).encode())==r['standard_sha256' if layout==1 else 'second_sha256']
                for g,(width,fn) in tests.items():
                    key=g,doc,layout
                    info=ledger.pop(key)
                    loc=info['locus']
                    assert loc==('f88r.27' if g=='A' else 'f108v.52')
                    starts=[j for j in range(len(words)+1-width) if fn(words,j)]
                    state=info['state']
                    states[g,state]+=1
                    assert sorted(hits[key])==starts and len(starts)==int(info['raw'])
                    if not starts:
                        assert state=='shape'
                        continue
                    total=Counter(words)
                    repeated=Counter(x for x,y in zip(words,words[1:]) if x==y)
                    spaced=Counter(x for x,y in zip(words,words[4:]) if x==y)
                    for j,objection in hits[key].items():
                        count+=1
                        if not objection['word']:
                            assert state!='line'
                            continue
                        w=objection['word']
                        x=words[j+lines[loc][1].index(w)]
                        k=objection['rule']
                        if k=='distance4':
                            assert g=='A' and w=='or'
                            a,b=1,spaced[x]
                        elif k=='pair':
                            a,b=pair_ledger[g][w],repeated[x]
                        else:
                            assert k=='count'
                            a,b=freq[g][w],total[x]
                        assert (a,b)==(int(objection['minimum']),int(objection['found'])) and a>b
                    if state=='line':
                        continue
                    if state=='capacity':
                        a=sum(freq[g][w] for w in pair_ledger[g])
                        b=sum(total[w] for w in repeated)
                        assert a==int(info['required'])>int(info['available'])==b
                        continue
                    assert g=='B' and state=='other'
                    assert not any(words[j]==words[j+1]==words[j+4] and words[j+2]==words[j+3]
                                   for j in range(len(words)-5))
    assert not ledger and count==sum(len(h) for h in hits.values())
    assert sum(states.values())==7950
    print(count,'hits and',sum(states.values()),'layout-by-class decisions checked using literal words')


if __name__=='__main__':
    verify(sys.argv[1])
