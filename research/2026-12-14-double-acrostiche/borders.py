"""Equality constraints on two parallel margins. '?' at a margin means no evidence."""
from pathlib import Path
from collections import Counter,defaultdict
import re,hashlib,csv,json,random,itertools

if not __debug__:
    raise RuntimeError('Assertions required')
DIR=Path(__file__).resolve().parent
OUT=DIR/'resultats'
ROOT=DIR.parents[1]
SYMBOLS=re.compile('cth|ckh|cph|cfh|ch|sh|iii|ii|eee|ee|.')
N=36
CUT=24
ALPHA=23
SEED=1171412


def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def write(f,rows):
    f.parent.mkdir(exist_ok=True,parents=True)
    with f.open('w',encoding='utf8',newline='') as fh:
        out=csv.DictWriter(fh,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def dump(f,obj):
    f.parent.mkdir(exist_ok=True,parents=True)
    f.write_text(json.dumps(obj,indent=2,sort_keys=True,ensure_ascii=False)+'\n',encoding='utf8')


def read(f):
    with f.open(encoding='utf8',newline='') as fh:
        return list(csv.DictReader(fh))


def edge(raw,mode):
    # When any symbol in an outer group is ambiguous, free that whole edge.
    t=re.sub(r'<[%$]>|<@\w=[\w@]+>','',raw.strip())
    t=re.sub(r'<![^>]*>|\[[^]]*\]|\{[^}]*\}|@\d+;','?',t)
    words=re.split(r'\.|,|<[~-]>',t)
    def translate(w,k):
        if not re.fullmatch('[a-z]+',w):
            return '?'
        return SYMBOLS.findall(w)[k] if mode=='mark' else w[k]
    return translate(words[0],0),translate(words[-1],-1)


def distinct(x):
    return len(set(x)-{'?'})+x.count('?')


def same_message(a,b):
    # The two domains need not use related alphabets. Masked identities may
    # take fresh IDs or be assigned an existing ID when the map requires it.
    assert len(a)==len(b)
    forward={}
    inverse={}
    for x,y in zip(a,b):
        if '?' in (x,y):
            continue
        if forward.setdefault(x,y)!=y or inverse.setdefault(y,x)!=x:
            return None
    return forward


def congruence(a,b):
    n=len(a)
    assert len(b)==n
    parent=list(range(n))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    for side in (a,b):
        keys={}
        for j,code in enumerate(side):
            if code!='?':
                one=root(keys.setdefault(code,j))
                two=root(j)
                parent[max(one,two)]=min(one,two)
    return tuple(root(i) for i in range(n))


def replay(a,b):
    # Independent transitive closure with bitsets over positions.
    n=len(a)
    sets=[]
    for side in (a,b):
        for name in set(side)-{'?'}:
            sets.append(sum(1<<k for k,v in enumerate(side) if v==name))
    result=[]
    for i in range(n):
        val=1<<i
        old=0
        while old!=val:
            old=val
            for s in sets:
                if val&s:
                    val|=s
        result.append((val&-val).bit_length()-1)
    return tuple(result)


def evaluate(a,b):
    assert len(a)==len(b)==N
    key=same_message(a[:CUT],b[:CUT])
    predicted={} if key is None else {i:key[a[i]] for i in range(CUT,N) if a[i] in key}
    comparable={i:v for i,v in predicted.items() if b[i]!='?'}
    correct=sum(v==b[i] for i,v in comparable.items())
    letters=len(set(comparable.values()))
    possible=same_message(a,b) is not None
    classes=congruence(a,b)
    return dict(unknown_a=a.count('?'),unknown_b=b.count('?'),
        first_ok=int(key is not None),announced=len(predicted),judged=len(comparable),types=letters,
        correct=correct,possible=int(possible),
        accepted=int(possible and correct==len(comparable) and len(comparable)>=6 and letters>=3),
        free=len(set(classes))),classes
