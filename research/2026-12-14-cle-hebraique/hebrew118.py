"""Small auditable sources. No external model or guessed vowels."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,os,json,hashlib,zipfile,re,random,itertools,math,functools
from xml.etree import ElementTree as ET
if not __debug__:
    raise RuntimeError('Use assertions')
HOME=Path(__file__).resolve().parent
ROOT=HOME.parents[1]
REF=Path(os.environ['HEBREU'])
CD=Path(os.environ['PLACE_91'])
OUT=HOME/'resultats'
FINAL='ךםןףץ'
INTERNAL='כמנפצ'
ALPHA='אבגדהוזחטיכלמנסעפצקרשת'
assert len(ALPHA)==22
TABLE=str.maketrans(FINAL,INTERNAL)
HOLD=('Ps','Isa','Jer','Ezek','Job')
SEED=1181412
PINS={'oshb.zip':'607f76d5def08654c2ef59ac1d318794cec7fcf6c9f3c6c445adfc9d35467c8a',
      'voynich.now':'d919262e625b106d3aaf23dde02aa9f06ea320c154aeda464fdaa87245732425',
      'CD2a-n.txt':'edc18e6de699c50d575925d4f469685ccbbe22c9755b9b8a3b002f83253cbde5',
      'kiddush.json':'9b6194ce69319d40c46b330dc36e316d9e6ea1dc3be351f81338bab57441751d'}


def source(key):
    p=(CD if key.startswith('CD') else REF)/key
    assert hashlib.sha256(p.read_bytes()).hexdigest()==PINS[key],key
    return p


def read(f):
    with f.open(encoding='utf8',newline='') as h:
        return list(csv.DictReader(h))


def write(f,rows):
    f.parent.mkdir(parents=True,exist_ok=True)
    with f.open('w',newline='',encoding='utf8') as h:
        out=csv.DictWriter(h,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def dump(f,obj):
    f.parent.mkdir(parents=True,exist_ok=True)
    f.write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf8')


def load(p):
    return json.loads(p.read_text(encoding='utf8'))


def normal(w,n):
    assert n in [22,27]
    return w if n==27 else w.translate(TABLE)


def letters(s):
    return re.sub('[^א-ת]','',s)


def bag(s):
    return ''.join(sorted(s))


@functools.cache
def wlc(name=None):
    res={}
    with zipfile.ZipFile(source('oshb.zip')) as z:
        files=sorted(x for x in z.namelist() if re.search('/wlc/[0-9A-Za-z]+.xml$',x) and not x.endswith('/VerseMap.xml'))
        assert len(files)==39
        for f in files:
            book=Path(f).stem
            if name is not None and book!=name:
                continue
            out={}
            for v in ET.fromstring(z.read(f)).iterfind('.//{*}verse'):
                ref=v.attrib['osisID']
                assert ref not in out and ref.startswith(book+'.')
                words=[letters(''.join(w.itertext())) for w in v.findall('{*}w')]
                out[ref]=[w for w in words if w]
            assert out
            res[book]=out
    return res


def maimonides(join=False):
    doc=load(source('kiddush.json'))
    assert doc['versionTitle']=='Torat Emet 363' and doc['language']=='he' and len(doc['text'])==19
    seq={}
    for i,chapter in enumerate(doc['text'],1):
        for j,section in enumerate(chapter,1):
            plain=re.sub('</?small>','',section)
            assert '<' not in plain
            bare=re.sub('[\u0591-\u05bd\u05bf\u05c1\u05c2\u05c4\u05c5\u05c7]','',plain)
            if join:
                bare=re.sub(r"""(?<=[א-ת])["'׳״](?=[א-ת])""",'',bare)
            seq[f'MT.{i}.{j}']=re.findall('[א-ת]+',bare)
    return seq


def corpora():
    study={}
    lex=Counter()
    for bk,verses in wlc().items():
        if bk in HOLD:
            study[bk]=[w for ref,ws in verses.items() if not ref.startswith('Ps.119.') for w in ws]
        else:
            for ws in verses.values():
                lex.update(ws)
    for opt in (False,True):
        study['MT_joined' if opt else 'MT']=[w for ws in maimonides(opt).values() for w in ws]
    return lex,study


def original():
    corpus=source('voynich.now').read_text('latin1').splitlines()
    first={}
    for j,raw in enumerate(corpus,1):
        match=re.fullmatch(r'<f1r\.(\d+)>\s+([^{]+)(?:\{.*\})?',raw)
        if match:
            i=int(match[1])
            assert i not in first
            text=match[2].strip().rstrip('-#')
            first[i]=(j,text.split('.'))
    assert list(first)==list(range(1,29))
    cd=source('CD2a-n.txt').read_text('latin1').splitlines()
    duplicate=[l.split('<%>')[1].strip().split('.') for l in cd if l.startswith('<f1r.1,')]
    assert duplicate==[first[1][1]]
    return first


def versions():
    line=original()[1][1]
    assert line=='VAS92 9FAE AR APAM ZOE ZOR9 QOR92 9 FOR ZOE89'.split()
    # Order of the printed examples, resolving RTL wrapping by the 2018 quotation.
    original_words='המצות ועשה לה הכהן איש אליו לביחו ו עלי אנשיו'.split()
    for name,word in [('ACL','לביחו'),('Moment','לביתו')]:
        he=original_words.copy()
        he[6]=word
        for n in (27,22):
            yield name,n,line,[normal(s,n) for s in he]
