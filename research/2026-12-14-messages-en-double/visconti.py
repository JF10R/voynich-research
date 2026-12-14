"""Reproducible extraction of approximate sign names, never using RHS values as tokens."""
from align import *
import unicodedata
DEST=OUT/'02-milan'
TWINS={(23,24),(30,31),(36,37),(64,65)}


def signs(i,blob):
    data=(MILAN/f'f{i}.md').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\x00'+data).hexdigest()==blob
    lines=[]
    count=0
    audit=Counter()
    for line in data.decode().splitlines():
        if line.startswith('signs: '):
            text=line[7:]
        elif m:=re.match(r'^L[0-9]+ [`]([^`]+)[`]',line):
            text=m[1]
        else:
            continue
        count+=1
        if i in [83,94] and count>3:
            break
        extracted=[]
        for field in text.split(' | '):
            plain=field.split(' (',1)[0]
            if '=' not in plain:
                audit['no_eq']+=1
                continue
            if plain.count('=')>1:
                audit['multi_eq']+=1
            left=unicodedata.normalize('NFC',plain.rsplit('=',1)[0].strip())
            if not left or '?' in left or '…' in left or '..' in left:
                left='blank-'+str(i)+'-'+str(count)+'-'+str(len(extracted))
                audit['missing']+=1
            extracted.append(left)
        lines.append(extracted)
    c=list(itertools.chain.from_iterable(lines))
    return c,dict(folio=i,blob=blob,sha256=sha(data),lines=len(lines),signs=len(c),types=len(set(c)),
                  masked=audit['missing'],skipped=audit['no_eq'],repeated_equals=audit['multi_eq'],
                  left_sha=sha('\n'.join(c).encode('utf8')))


def sample():
    bank={}
    audit=[]
    for src in read(HERE/'SOURCES.csv'):
        i=int(src['folio'])
        bank[i],row=signs(i,src['blob'])
        audit.append(row)
    assert len(bank)==16 and min(map(len,bank.values()))>=132
    assert min(len(v) for k,v in bank.items() if k not in (83,94))>=248
    save(DEST/'inventory.csv',audit)
    return bank


def run():
    bank=sample()
    summary={}
    allscores=[]
    hits=[]
    for scheme,n,s1,s2,cut in [('main',96,24,152,7),('fragment',52,16,80,8)]:
        ids=sorted(i for i in bank if scheme=='fragment' or i not in (83,94))
        left,right=([[*bank[i][pos:pos+n]] for i in ids] for pos in (s1,s2))
        assert all(len(s)==n for s in left+right)
        rows,a,b,total=matches(left,right,list(range(len(ids))),1074400+n,cut,cut,9999)
        recovered=set()
        for r in rows:
            pair=ids[r['i']],ids[r['j']]
            if r['keep']:
                recovered.add(pair)
            hits.append(dict(scheme=scheme,folio_a=pair[0],folio_b=pair[1],expected=int(pair in TWINS),**r))
        for i,j in itertools.combinations(range(len(ids)),2):
            allscores.append(dict(scheme=scheme,a=ids[i],b=ids[j],expected=int((ids[i],ids[j]) in TWINS),
                   left=int(a[i,j]),right=int(b[i,j]),top_a=int(a[i].max()),top_b=int(a[j].max()),
                   second_a=int(b[i].max()),second_b=int(b[j].max())))
        got=sorted(TWINS&recovered)
        extra=sorted(recovered-TWINS)
        summary[scheme]=dict(enrolled=len(ids),reciprocals=total,found=got,missed=sorted(TWINS-recovered),wrong=extra)
    save(DEST/'scores.csv',allscores)
    save(DEST/'ranked.csv',hits)
    summary['qualified']=bool(load(OUT/'01-nouveaux/summary.json')['qualified'] and
                    len(summary['main']['found'])>=3 and not summary['main']['wrong'])
    dump(DEST/'summary.json',summary)
    print(summary)


if __name__=='__main__':
    run()
