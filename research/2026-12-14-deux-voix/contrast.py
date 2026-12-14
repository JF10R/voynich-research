"""A held-out ordering decision from exact agreements of prefixes. No fitting by grid search."""
from pathlib import Path
from dataclasses import dataclass
from collections import defaultdict,Counter
import random,itertools,math,csv,hashlib,json,os,re,zipfile,io
import numpy as np
HERE=Path(__file__).resolve().parent
OUT=HERE/'resultats'
HOME=HERE.parents[1]
EXTERNAL=Path(os.environ['YALE'])
if not __debug__:
    raise RuntimeError('Run with assertions enabled')


def read(path):
    with path.open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path,x):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(x,indent=2,ensure_ascii=False,sort_keys=True)+'\n',encoding='utf8')


def save(path,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


@dataclass(frozen=True)
class Pair:
    key:str
    block:int
    first:tuple
    second:tuple
    order:int  # +1 = first is red


def features(a):
    assert len(a)==4 and all(a)
    for j,t in enumerate(a,1):
        for p in (0,j):
            yield (p,0,t)
            for n in (1,2):
                yield (p,n,t[:n])
                yield (p,-n,t[-n:])


def delta(pair):
    d=Counter(features(pair.first))
    d.subtract(features(pair.second))
    return {k:v for k,v in d.items() if v}


def gram(data):
    rows=defaultdict(list)
    for i,item in enumerate(data):
        for k,v in delta(item).items():
            rows[k].append((i,v))
    # Build the Gram matrix directly via sparse postings.
    out=np.zeros((len(data),len(data)),dtype=np.int64)
    for ids in rows.values():
        if len(ids)<2:
            continue
        ix,weight=zip(*ids)
        out[np.ix_(ix,ix)]+=np.outer(weight,weight)
    return out


def vector(x):
    return np.array(x,dtype=np.int64)


SIGNS=vector(list(itertools.product((-1,1),repeat=6)))
SP=[[i,j] for i,j in itertools.combinations(range(6),2)]
PAIR_FLIPS=(SIGNS[:,[i for i,j in SP]]*SIGNS[:,[j for i,j in SP]])


class Trial:
    def __init__(self,data):
        self.data=data
        self.n=len(data)
        assert len(set(x.key for x in data))==self.n
        self.labels=vector([x.order for x in data])
        assert all(abs(x)==1 for x in self.labels)
        b=vector([x.block for x in data])
        self.block=b
        self.units=(b[:,None]==np.arange(1,7)).astype(np.int64)
        self.sizes=[int(x) for x in self.units.sum(axis=0)]
        assert min(self.sizes)>0 and sum(self.sizes)==len(data)
        self.div=math.lcm(*self.sizes)
        # 40 features, max count 4, cross product bounded by 320.
        self.k=gram(data)
        assert np.max(np.abs(self.k))<=320
        self.k[b[:,None]==b]=0
        self.global_div=math.lcm(*(self.sizes[i]*self.sizes[j] for i,j in SP))
        assert max(self.div*6,self.global_div*15)*320<2**63
        self.scales=vector([self.global_div//(self.sizes[i]*self.sizes[j]) for i,j in SP])
        self.means=self.units*vector([self.div//x for x in self.sizes])

    def evaluate(self,labels=None):
        y=self.labels if labels is None else labels
        w=self.means*y[:,None]
        cross=self.k@w
        scores=cross.sum(axis=1)*y
        blocks=self.units*y[:,None]
        between=blocks.T@(self.k@blocks)
        assert np.array_equal(between.T,between) and not np.any(np.diag(between))
        summed=PAIR_FLIPS@(self.scales*vector([between[i,j] for i,j in SP]))
        at_least=int(np.sum(summed>=summed[-1]))
        assert at_least%2==0
        yes,no=int((scores>0).sum()),int((scores<0).sum())
        twice=[int(np.sum(np.sign(scores[y==d])+1)) for d in (1,-1)]
        n=[int((y==d).sum()) for d in (1,-1)]
        assert all(n)
        passed=at_least<=3 and all(ok*5>size*6 for ok,size in zip(twice,n))
        result=dict(n=self.n,win=yes,loss=no,tie=self.n-yes-no,accuracy=(self.n+yes-no)/(2*self.n),
                    positive_first=n[0],acc_first=twice[0]/(2*n[0]),positive_last=n[1],
                    acc_last=twice[1]/(2*n[1]),dot=float(summed[-1])/(15*self.global_div),
                    tails=at_least,orientations=64,conditional=at_least/64,passes=int(passed))
        return result,scores,summed

    def observed(self,name,dst):
        stats,scores,distribution=self.evaluate()
        save(dst/(name+'_choices.csv'),[dict(key=r.key,block=r.block,order=r.order,
             result=('win' if v>0 else 'loss' if v<0 else 'tie'),numerator=int(v),
             denominator=5*self.div) for r,v in zip(self.data,scores)])
        save(dst/(name+'_flips.csv'),[dict(signs=''.join('+' if s>0 else '-' for s in signs),
                numerator=int(val),denominator=15*self.global_div) for signs,val in zip(SIGNS,distribution)])
        return dict(sample=name,**stats)


def opaque(data):
    # Apply one opaque bijection to every character in the sample.
    chars=sorted(set(''.join(w for r in data for w in (r.first+r.second))))
    random.Random(56271).shuffle(chars)
    lookup={c:chr(0xe000+i) for i,c in enumerate(chars)}
    def transform(row):
        return tuple(''.join(lookup[c] for c in w) for w in row)
    return [Pair(r.key,r.block,transform(r.first),transform(r.second),r.order) for r in data]
