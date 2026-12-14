"""Rank on the first part, then test on a disjoint part. Python traceback and compiled score."""
from collections import Counter,defaultdict
from pathlib import Path
import ctypes,csv,hashlib,itertools,json,random,os,re,sys
import numpy as np
if not __debug__:
    raise RuntimeError('run with assertions')
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=HERE/'resultats'
MILAN=Path(os.environ['MILAN'])
EXTRA=Path(os.environ['PLACE_91'])
LIB=ctypes.CDLL(str(MILAN/'align107.so'))
ARR=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
LIB.matrix.argtypes=[ctypes.c_int,ctypes.c_int,ARR,ARR]
LIB.matrix.restype=None
LIB.several.argtypes=[ctypes.c_int,ctypes.c_int,ARR,ARR,ARR]
LIB.several.restype=None


def dump(path,d):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(d,sort_keys=True,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def read(path):
    with path.open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


def save(path,data,keys=None):
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]) if keys is None else keys.split(),lineterminator='\n')
        w.writeheader()
        w.writerows(data)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def coded(rows):
    ids={}
    return np.ascontiguousarray([[ids.setdefault(v,len(ids)) for v in r] for r in rows],dtype='i4')


def matrix(x):
    m,n=x.shape
    assert m>=2 and 0<n<256
    a=np.full((m,m),-1,dtype='i4')
    LIB.matrix(m,n,x,a)
    return a


def series(x,y):
    m,n=y.shape
    assert x.shape==(n,) and 0<n<256
    out=np.empty(m,dtype='i4')
    LIB.several(m,n,x,y,out)
    return out


def trace(a,b):
    # No comparison to the C++ result until this traceback is complete.
    x,y=list(a),list(b)
    n=len(x)
    m=len(y)
    h=[[0]*(m+1) for _ in range(n+1)]
    k=[[-10000]*(m+1) for _ in range(n+1)]
    l=[[-10000]*(m+1) for _ in range(n+1)]
    top=u=v=0
    for i in range(1,n+1):
        for j in range(1,m+1):
            k[i][j]=max(h[i-1][j]-6,k[i-1][j]-2)
            l[i][j]=max(h[i][j-1]-6,l[i][j-1]-2)
            h[i][j]=max(0,k[i][j],l[i][j],h[i-1][j-1]+(5 if x[i-1]==y[j-1] else -1))
            if h[i][j]>top:
                top=h[i][j]
                u,v=i,j
    i,j=u,v
    path=[]
    while h[i][j]>0:
        if h[i][j]==h[i-1][j-1]+(5 if x[i-1]==y[j-1] else -1):
            i-=1
            j-=1
            path.append('=' if x[i]==y[j] else 'x')
        elif h[i][j]==k[i][j]:
            while k[i][j]==k[i-1][j]-2:
                i-=1
                path.append('v')
            i-=1
            path.append('v')
        else:
            assert h[i][j]==l[i][j]
            while l[i][j]==l[i][j-1]-2:
                j-=1
                path.append('h')
            j-=1
            path.append('h')
    path=''.join(reversed(path))
    assert top==sum((5 if c=='=' else -1) if c in '=x' else (-2 if j and path[j-1]==c else -6)
                    for j,c in enumerate(path))
    assert u-i==len(path)-path.count('h') and v-j==len(path)-path.count('v')
    return dict(score=top,a0=i,b0=j,a1=u,b1=v,span_a=u-i,span_b=v-j,exact=path.count('='),path=path)


def chunks(n,ends=None):
    if ends is None:
        ends=set(range(1,n+1))
    i=0
    result=[]
    while i<n:
        j=min(n,i+8)
        while j<n and j not in ends:
            j+=1
        result.append(list(range(i,j)))
        i=j
    return result


def perm(x,y,ends,score,nperm,seed):
    pieces=chunks(len(y),ends)
    rng=np.random.default_rng(seed)
    orders=np.argsort(rng.random((nperm,len(pieces))),axis=1)
    if len(y)%8==0 and all(len(c)==8 for c in pieces):
        ys=y.reshape(-1,8)[orders].reshape(-1,len(y))
    else:
        ids=np.array([list(itertools.chain.from_iterable(pieces[k] for k in row)) for row in orders])
        ys=y[ids]
    val=series(x,np.ascontiguousarray(ys))
    at=int((val>=score).sum())
    return dict(parts=len(pieces),trials=nperm,ge=at,median=float(np.median(val)),largest=int(val.max()),
                p=(at+1)/(nperm+1))


def reciprocal(scores):
    out={}
    for i,row in enumerate(scores):
        m=row.max()
        if m>=0 and (row==m).sum()==1:
            out[i]=int(row.argmax())
    return sorted([(i,j) for i,j in out.items() if i<j and out.get(j)==i],key=lambda pair:(-scores[pair],pair))


def matches(left,right,ban,seed,cut,correction,nperm,endsets=None,only=None):
    """Rank entirely from the left part. Recompute right ranks among all legal partners."""
    a,b=coded(left),coded(right)
    assert a.shape==b.shape and len(ban)==len(a)
    m,n=a.shape
    disallowed=np.equal.outer(np.asarray(ban),np.asarray(ban))
    s=matrix(a)
    s[disallowed]=-1
    first=reciprocal(s)
    picked=first[:cut]
    if only is not None:
        assert picked==only
    t=matrix(b)
    t[disallowed]=-1
    confirmed=set(reciprocal(t))
    rows=[]
    for rank,(i,j) in enumerate(picked,1):
        tr=trace(b[i].tolist(),b[j].tolist())
        train=trace(a[i].tolist(),a[j].tolist())
        assert tr['score']==t[i,j] and train['score']==s[i,j]
        full=int(min(tr['span_a'],tr['span_b'])*3>=n*2)
        record=dict(rank=rank,i=i,j=j,initial=int(s[i,j]),initial_same=train['exact'],
                    repeated=int((i,j) in confirmed),full=full,**tr)
        p0=dict(parts='',trials='',ge='',median='',largest='',p='')
        p1=p0.copy()
        valid=bool(full and (i,j) in confirmed)
        if valid:
            p0=perm(b[i],b[j],None,t[i,j],nperm,seed+rank*2)
            valid=p0['p']*correction<=.05
            if endsets is not None:
                p1=perm(b[i],b[j],endsets[j],t[i,j],nperm,seed+rank*2+1)
                valid=valid and p1['p']*correction<=.05
        record.update(p0)
        if endsets is not None:
            record.update({'units_'+k:v for k,v in p1.items()})
        rows.append(dict(**record,keep=int(valid)))
    return rows,s,t,len(first)


def controls():
    count=0
    for n in range(1,7):
        seqs=list(itertools.product('ab',repeat=n))
        arr=coded(seqs)
        m=matrix(arr)
        for i,z in enumerate(seqs):
            checks=series(arr[i],arr)
            assert checks[i]==5*n
            for j in range(i+1,len(seqs)):
                assert m[i,j]==checks[j]==trace(z,seqs[j])['score']
            count+=len(seqs)-i
    rng=random.Random(107723)
    for _ in range(200):
        n=rng.choice([11,25,52,96])
        a=''.join(rng.choices('abcdefghj',k=n))
        b=''.join(rng.choices('abcdefghj',k=n))
        assert trace(a,b)['score']==matrix(coded([a,b]))[0,1]
        count+=1
    dump(OUT/'00-logiciel/check.json',dict(qualified=True,tests=count,numpy=np.__version__))
    print(count)


if __name__=='__main__':
    controls()
