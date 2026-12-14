"""Post-pilot ranking on the 14 continuous sign streams. No RHS names enter scoring."""
from order import *
import unicodedata
DIR=OUT/'02-milan'
PRIOR=HERE.parent/'2026-12-14-messages-en-double'
PILOT={31,37,64,158}
NUM={30:18,31:15,36:16,37:13,64:22,65:8,158:9}


def parse(i,old):
    data=(Path(os.environ['MILAN'])/f'f{i}.md').read_bytes()
    assert digest(data)==old['sha256']
    naive=[]
    restored=[]
    added=[]
    lineno=0
    for text in data.decode().splitlines():
        if text.startswith('signs: '):
            row=text[7:]
        elif m:=re.match(r'^L[0-9]+ [`]([^`]+)[`]',text):
            row=m[1]
        else:
            continue
        lineno+=1
        n=0
        for field in row.split(' | '):
            simple=field.split(' (',1)[0]
            if '=' not in simple:
                assert field.startswith('then ') and ': ' in field
                token=field.rsplit(': ',1)[1].split()
                assert len(token)==NUM[i]
                restored.extend(unicodedata.normalize('NFC',x) for x in token)
                added.extend(token)
                continue
            left=unicodedata.normalize('NFC',simple.rsplit('=',1)[0].strip())
            if not left or '?' in left or '…' in left or '..' in left:
                left=f'blank-{i}-{lineno}-{n}'
            naive.append(left)
            n+=1
            restored.append(left)
    assert digest('\n'.join(naive).encode())==old['left_sha'] and len(added)==NUM.get(i,0)
    return restored,dict(folio=i,prior=len(naive),restored=len(added),length=len(restored),
                         digest=digest('\n'.join(restored).encode()))


def data():
    docs={}
    items=[]
    for r in table(PRIOR/'resultats/02-milan/inventory.csv'):
        i=int(r['folio'])
        if i in [83,94]:
            continue
        docs[i],r=parse(i,r)
        items.append(r)
    assert len(docs)==14
    save(DIR/'files.csv',items)
    return docs


def measure(text,mask,centred):
    return sum(dot(vector(text,centred),v) for v in mask)


def rank(docs):
    rows=[]
    for centred in [False,True]:
        matrices={k:vector(docs[k][-LEN:],centred) for k in sorted(PILOT)}
        for i,x in docs.items():
            peers=[v for k,v in matrices.items() if k!=i]
            target=measure(x[-LEN:],peers,centred)
            alt=measure(x[-8:],peers,centred) if i==8 else ''
            scores=[measure(x[j:j+LEN],peers,centred) for j in range(len(x)-2*LEN+1)]
            for d in [16,1]:
                ref=scores[::d]
                worse=sum(y>=target-TOL for y in ref)
                rows.append(dict(folio=i,pilot=int(i in PILOT),peers=len(peers),centred=int(centred),
                            step=d,inside=len(ref),score=f'{target:.8g}',rank=worse+1,
                            maximum=f'{max(ref):.8g}',argmax=ref.index(max(ref))*d,
                            beats_all=int(worse==0),without_title=alt))
    save(DIR/'ranks.csv',rows)
    summaries=[]
    for m,d in itertools.product([0,1],[16,1]):
        subset=[r for r in rows if r['centred']==m and r['step']==d]
        good=[r['folio'] for r in subset if r['beats_all']]
        details={r['folio']:r['rank'] for r in subset if r['pilot']}
        summaries.append(dict(centred=m,step=d,first=good,pilot=details))
        print(summaries[-1])
    dump(DIR/'summary.json',summaries)


if __name__=='__main__':
    rank(data())
