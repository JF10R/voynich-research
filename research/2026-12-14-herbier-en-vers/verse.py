"""Reference, opaque line matching and two fixed recovery rules."""
from pathlib import Path
from collections import Counter,defaultdict
import re,hashlib,csv,json,random,unicodedata,itertools
import numpy as np

if not __debug__:
    raise RuntimeError('Assertions required')
DIR=Path(__file__).resolve().parent
ROOT=DIR.parents[1]
ED=DIR.parent/'2026-11-18-opcheor-paralleles/latin'
OLD=DIR.parent/'2026-11-18-finale-au-dessin/temoin'
OUT=DIR/'resultats'
HEAD=12
SIZE=18
SEED=1151214


def read(path,sep='\t'):
    with path.open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f,delimiter=sep))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def dump(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False,sort_keys=True)+'\n',encoding='utf8')


def linesizes(x):
    return tuple(len(line) for line in x)


def masks(x,seed):
    # Cipher randomness affects only the identifiers. All comparisons use equality alone.
    rng=random.Random(seed)
    lookup={}
    out=[]
    for line in x:
        out.append(tuple(lookup.setdefault(s,rng.getrandbits(96)) if s else 0 for s in line))
    assert len(set(lookup.values()))==len(lookup) and 0 not in lookup.values()
    return tuple(out)


class Poems:
    def __init__(self):
        assert sha(ED/'vers.tsv')=='ccbb4145e1e00f3f5a55259a47e661da39d514ebe53618eacf98f956db4c6b34'
        assert sha(ED/'corpus.json')=='c251598bbab3f9f93de40a72d4e039c17f52ce079dd95e86c7322f9a2283893b'
        corpus=json.loads((ED/'corpus.json').read_text(encoding='utf8'))
        self.words={}
        self.title={}
        self.starts=[]
        group=defaultdict(list)
        for n,r in enumerate(read(ED/'vers.tsv'),1):
            assert int(r['rang_du_vers'])==n
            start,end=int(r['premier_mot_notice']),int(r['dernier_mot_notice'])
            title=r['titre']
            self.title[n]=title
            self.words[n]=tuple(corpus[title][start-1:end])
            assert len(self.words[n])==end-start+1
            group[title].append(n)
        assert len(self.words)==2269 and len(group)==77 and sum(map(len,self.words.values()))==13967
        self.index=defaultdict(list)
        self.series={}
        for title,line_ids in group.items():
            assert list(itertools.chain(*(self.words[k] for k in line_ids)))==corpus[title]
            for start in line_ids[:max(0,len(line_ids)-SIZE+1)]:
                span=range(start,start+SIZE)
                assert self.title[start+SIZE-1]==title
                self.starts.append(start)
                self.series[start]=tuple(self.words[n] for n in span)
                self.index[linesizes(self.series[start][:HEAD])].append(start)
        self.dims=np.array([linesizes(self.series[s]) for s in self.starts],dtype=np.int16)
        assert self.dims.shape==(len(self.starts),SIZE)

    def choose(self,prefix,mode):
        assert len(prefix)==HEAD
        if mode=='strict':
            options=self.index.get(linesizes(prefix),[])
            possible=[]
            for i in options:
                _,problems=derive(prefix,self.series[i][:HEAD],mode)
                if not problems:
                    possible.append(i)
            return possible,len(options),0 if options else None
        assert mode=='loose'
        diffs=np.abs(self.dims[:,:HEAD]-np.array(linesizes(prefix))).sum(axis=1)
        low=int(diffs.min())
        opt=[self.starts[j] for j in np.flatnonzero(diffs==low)]
        return opt if low<=4 else [],len(opt),low


def pairs(x,y,mode):
    assert len(x)==len(y)
    for i,(a,b) in enumerate(zip(x,y)):
        if len(a)==len(b):
            for j,(u,v) in enumerate(zip(a,b)):
                yield u,v,i,j,j
        elif mode=='loose' and abs(len(a)-len(b))==1 and min(len(a),len(b))>=2:
            yield a[0],b[0],i,0,0
            yield a[-1],b[-1],i,len(a)-1,len(b)-1


def derive(x,y,mode):
    key={}
    conflict=set()
    for u,v,*_ in pairs(x,y,mode):
        if u and key.setdefault(u,v)!=v:
            conflict.add(u)
    return {u:v for u,v in key.items() if u not in conflict},conflict


def predict(unknown,key):
    return {(i,j):key[u] for i,line in enumerate(unknown)
            for j,u in enumerate(line) if u in key}


def score(x,y,mode,key):
    # Forecast before matching any continuation words. In loose mode the scoring mask
    # can depend on line sizes but never on a match between two words.
    predictions=predict(x,key)
    d=sum(abs(len(a)-len(b)) for a,b in zip(x,y))
    judged=[]
    for u,v,i,j,h in pairs(x,y,mode):
        if (i,j) in predictions:
            forecast=predictions[i,j]
            judged.append(dict(line=i+1,slot=j+1,reference_slot=h+1,
                          forecast=forecast,reference=v,correct=int(v==forecast)))
    correct=sum(r['correct'] for r in judged)
    types=len(set(r['forecast'] for r in judged))
    enough=len(judged)>=3 and types>=2
    return dict(distance6=d,announced=len(predictions),predicted=len(judged),correct=correct,
          types=types,enough=int(enough),tail_pass=int(enough and correct==len(judged)
          and d<=(2 if mode=='loose' else 0))),judged


def inspect(queries,ref,mode):
    assert len(queries)==SIZE
    pre=queries[:HEAD]
    choices,n,loss=ref.choose(pre,mode)
    starting=choices[0] if len(choices)==1 else None
    result=dict(mode=mode,nearest=n,distance12='' if loss is None else loss,
        possible=len(choices),chosen=starting or '',conflict='',distance6='',announced=0,predicted=0,
        correct=0,types=0,enough=0,tail_pass=0,tail_conflict='',accepted=0)
    if not starting:
        return result,[]
    ref_block=ref.series[starting]
    key,problems=derive(pre,ref_block[:HEAD],mode)
    scores,details=score(queries[HEAD:],ref_block[HEAD:],mode,key)
    new_conflict=derive(queries,ref_block,mode)[1]-problems
    result.update(scores,conflict=len(problems),tail_conflict=len(new_conflict),
                  accepted=int(not problems and scores['tail_pass'] and (mode=='loose' or not new_conflict)))
    return result,details


def exact_placements(q,ref):
    # Direct functional check over all 18 lines. Does not use the predictor.
    matches=[]
    for k in ref.index.get(linesizes(q[:HEAD]),[]):
        y=ref.series[k]
        if linesizes(y)!=linesizes(q):
            continue
        seen={}
        if all(not u or seen.setdefault(u,v)==v for a,b in zip(q,y) for u,v in zip(a,b)):
            matches.append(k)
    return matches
