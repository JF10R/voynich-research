"""Extract the printed units in place. No transcription distributed."""
from pathlib import Path
from lxml import html
import csv,hashlib,itertools,json,random,re,sys
from collections import Counter,defaultdict
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=HERE/'resultats'
EXTERNAL='https://www.manuscripts.org.uk/chd.dk/cals/'
MONTHS=('JANUARIUS','FEBRUARIUS','MARTIUS','APRILIS','MAYUS','JUNIUS',
        'JULIUS','AUGUSTUS','SEPTEMBER','OCTOBER','NOVEMBER','DECEMBER')
SIZES=(31,28,31,30,31,30,31,31,30,31,30,31)
FILES={
    'gks79cal.html':'09b06c438405c111ee04988a66fbd342e67ee30957fc3a3685b8b6dec8c683a1',
    'gks79ca2.html':'c3232edee5d362a7ac48b0c60768a5afbcbcd7beb7ebf9354e767ec27041808b',
    'gks79ca3.html':'0287dbfa50cc0b8e2e37911db7b822d98fa801ea4d1384ee688afef9432f60b8',
    'gks79ca4.html':'28ab0eec8121ccfa47d60f5514be4e8d2aa5689515cd6b769a67542075172c9c',
    'cisiojan.html':'e5fcaecb911798918b3c901c70c56b04ac936ad7cc1d0157004f1cef0b0a23ca',
}
if not __debug__:
    raise RuntimeError("Use standard Python without -O")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def save(path,rows,keys):
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,keys.split(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def dump(path,obj):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(obj,sort_keys=True,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def table(path):
    with path.open('r',encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


def norm(s):
    text=re.sub('[^a-z]','',s.lower()).replace('j','i').replace('v','u')
    assert text
    return text


def source(folder,name):
    raw=(folder/name).read_bytes()
    assert sha(raw)==FILES[name]
    return html.fromstring(raw)


def calendars(folder):
    months={}
    for i,name in enumerate(list(FILES)[:4]):
        t=source(folder,name).xpath('//table')[1]
        group=set()
        for row in t.xpath('.//tr'):
            c=[e.text_content().strip() for e in row.xpath('td')]
            if not c:
                continue
            if c[0].startswith('f.'):
                k=MONTHS.index(c[1])+1
                assert k not in months
                months[k]={}
                group.add(k)
                continue
            for j in (0,3):
                if len(c)<=j or not c[j]:
                    continue
                assert re.fullmatch(r'\d+\.',c[j])
                n=int(c[j][:-1])
                assert n not in months[k]
                assert re.fullmatch(r'\*?[a-zA-Z]+[\s.\-]*',c[j+1])
                months[k][n]=norm(c[j+1])
        assert group==set(range(i*3+1,i*3+4))
    latin={}
    for i,k in enumerate(SIZES,1):
        assert sorted(months[i])==list(range(1,k+1))
        latin[i]=tuple(months[i][j] for j in range(1,k+1))
    t=source(folder,'cisiojan.html').xpath('//table')[2]
    rows=t.xpath('.//tr')
    assert len(rows)==24
    french={}
    for k in range(12):
        cells=rows[2*k+1].xpath('td')
        text=cells[1].text_content()
        assert not re.search('[^A-Za-z.,!?;: \n\r\t]',text)
        units=tuple(map(norm,re.findall(r'[A-Za-z]+',text)))
        assert len(units)==SIZES[k]-int(k==6),(k,units)
        french[k+1]=units
    return {'GKS':latin,'French':french}


def seal(folder):
    codes=calendars(folder)
    out=OUT/'01-calendriers'
    docs=[dict(file=name,url=EXTERNAL+name,sha256=digest) for name,digest in FILES.items()]
    save(out/'inputs.csv',docs,'file url sha256')
    results=[]
    profile=[]
    for book,c in codes.items():
        ids={}
        for m,seq in c.items():
            assigned=[ids.setdefault(x,len(ids)+1) for x in seq]
            profile.extend(dict(book=book,month=m,day=d,unit=k) for d,k in enumerate(assigned,1))
            results.append(dict(book=book,month=m,days=SIZES[m-1],cells=len(seq),distinct=len(set(seq)),
                                largest=max(Counter(seq).values()),fingerprint=sha(' '.join(seq).encode('ascii'))))
    save(out/'summary.csv',results,'book month days cells distinct largest fingerprint')
    save(out/'ids.csv',profile,'book month day unit')
    for book,c in codes.items():
        print(book, sum(map(len,c.values())),len(set(itertools.chain(*c.values()))))


def read_ids():
    data=defaultdict(lambda:defaultdict(list))
    for r in table(OUT/'01-calendriers/ids.csv'):
        seq=data[r['book']][int(r['month'])]
        assert len(seq)+1==int(r['day'])
        seq.append(int(r['unit']))
    return {k:dict(t) for k,t in data.items()}


if __name__=='__main__':
    seal(Path(sys.argv[1]))
