"""Rebuild and hash the reference bank once. No Voynich readings are loaded here."""
from common import *
import html
import numpy as np
sys.path.insert(0,str(OLD/'src'))
from lexicons import each_original,normaliser,EXTERNAL
from library_expansion import corpus,split
from panel import targets
sys.path.insert(0,str(HERE.parent/'2026-12-14-mots-entre-deux-livres'))
from conditions96 import viandier
BEDE='https://la.wikisource.org/w/index.php?title=De_natura_rerum_(Beda)&oldid=174328'
MACER=HERE.parent/'2026-11-18-opcheor-paralleles/latin/corpus.json'


def new_docs(work):
    assert digest(MACER.read_bytes())=='c251598bbab3f9f93de40a72d4e039c17f52ce079dd95e86c7322f9a2283893b'
    for i,(tag,forms) in enumerate(load(MACER).items(),1):
        a=[w for w in map(normaliser,forms) if w]
        yield ('Macer',tag),a,a
    rows,info=viandier()
    seq=defaultdict(dict)
    for form,items in rows.items():
        for x in items:
            k=x['book'],int(x['row'])
            assert x['slot'] not in seq[k]
            seq[k][x['slot']]=form
    for (key,idx),units in sorted(seq.items()):
        assert set(units)==set(range(1,len(units)+1))
        a=[normaliser(units[j]) for j in sorted(units)]
        assert all(a)
        yield ('Sion' if key=='H' else 'Vatican',str(idx)),a,a
    s=(work/'beda.html').read_text(encoding='utf8')
    excerpt=s[s.index('CAPUT XI. De stellis.'):s.index('CAPUT XXV. De aere.')]
    raw=html.unescape(re.sub(r'</?p>',' ',excerpt))
    raw=re.sub(r'\([0-9]{4}[A-D]\)','',raw)
    assert not re.search(r'<[^>]+>',raw)
    parts=re.split(r'CAPUT [XVI]+\. [^\n]*\n',raw)[1:]
    assert len(parts)==14
    count=0
    for i,text in enumerate(parts,11):
        tokens=re.findall('[A-Za-z]+',text)
        count+=len(tokens)
        a=[normaliser(w) for w in tokens]
        assert all(a)
        yield ('Beda',str(i)),a,a
    assert count==1577
    dump(OUT/'01-references/added.json',dict(viandier=info,macer=digest(MACER.read_bytes()),
                      bede=dict(url=BEDE,words=count,chapters=len(parts),excerpt_sha256=digest(excerpt.encode()))))


def documents(work):
    for r,raw,a,b in each_original(OLD/'resultats'):
        yield (r['source'],r['name']),a,b
    checked=iter(table(OLD/'resultats/74-bibliotheque/references.csv'))
    for tag,byte,omit in corpus():
        if omit:
            continue
        record=next(checked)
        a,b=split(byte.decode('utf-8-sig'))
        assert record['reference']==tag
        assert digest(''.join(a).encode())==record['sha256']
        assert len(a)==int(record['standard']) and len(b)==int(record['split'])
        yield ('Latin_Library',tag),a,b
    assert next(checked,None) is None
    yield from new_docs(work)


def restore47(name,words):
    v=load(PANEL/'RESULTATS.json')['panel'][name]
    assert len(words)>=9000
    d={}
    for lag in (1,2,3):
        observed=0
        expected=0.
        for i in range(0,9000,150):
            run=words[i:i+150]
            observed+=sum(x==y for x,y in zip(run,run[lag:]))
            expected+=(150-lag)*sum(n*(n-1) for n in Counter(run).values())/(150*149)
        row=dict(observe=observed,attendu=round(expected,2),rapport=round(observed/expected,3))
        assert v['d'+str(lag)]==row,(name,lag,v['d'+str(lag)],row)
        if lag==1:
            d=dict(name=name,words=9000,identical=observed,expected=row['attendu'],ratio=row['rapport'])
    return d


def writebank(work):
    here=OUT/'01-references'
    manifest=[]
    prior=[]
    bank=work/'streams.bin'
    targets47=set(targets())
    # All integers are little-endian uint32. Each record is self-delimiting.
    with bank.open('wb') as fh:
        for i,((family,name),a,b) in enumerate(documents(work)):
            if family=='original' and name in targets47:
                prior.append(restore47(name,a))
            s=''.join(a)
            assert s and ''.join(b)==s and all(a) and all(b)
            if b==a:
                b=[]
            vals={}
            def stream(w):
                return np.asarray([vals.setdefault(u,len(vals)+1) for u in w],dtype='<u4')
            x,y=stream(a),stream(b)
            al=np.asarray(list(map(len,a)),dtype='<u4')
            bl=np.asarray(list(map(len,b)),dtype='<u4')
            offset=fh.tell()
            fh.write(struct.pack('<IIII',i,len(a),len(b),len(s)))
            fh.write(s.encode('ascii'))
            for vec in (x,y,al,bl):
                fh.write(vec.tobytes())
            manifest.append(dict(doc=i,bank=family,source=name,offset=offset,
                               letters=len(s),words=len(a),alt=len(b),
                               sha256=digest(s.encode()),standard_sha256=digest(' '.join(a).encode()),
                               second_sha256=digest(' '.join(b).encode()) if b else ''))
            if i in (191,2298):
                print('Indexed',i+1,flush=True)
    assert len(prior)==47 and set(r['name'] for r in prior)==targets47
    save(here/'register.csv',manifest,'doc bank source offset letters words alt sha256 standard_sha256 second_sha256')
    save(here/'replication.csv',prior,'name words identical expected ratio')
    summary={}
    for lev in ('letters','words','alt'):
        summary[lev]=dict(units=sum(r[lev] for r in manifest),
                          eligible=sum(r[lev]>=SIZE for r in manifest),
                          starts=sum(max(0,r[lev]-SIZE+1) for r in manifest))
    summary.update(records=len(manifest),sha256=hashlib.file_digest(bank.open('rb'),'sha256').hexdigest(),
                   distinct_strings=len(set(r['sha256'] for r in manifest)))
    dump(here/'index.json',summary)
    print(summary,flush=True)


if __name__=='__main__':
    writebank(Path(sys.argv[1]))
