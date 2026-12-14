"""Build the query file at the cut, then perform independent suffix checks."""
from common import *
import mmap,subprocess
import numpy as np


class Bank:
    def __init__(self,work):
        self.work=work
        self.path=work/'streams.bin'
        self.register=table(OUT/'01-references/register.csv')
        self.index=load(OUT/'01-references/index.json')
        self.fh=self.path.open('rb')
        assert hashlib.file_digest(self.fh,'sha256').hexdigest()==self.index['sha256']
        self.data=mmap.mmap(self.fh.fileno(),0,access=mmap.ACCESS_READ)
        self.windows={}

    def get(self,i):
        row=self.register[i]
        origin=int(row['offset'])
        j,n,m,r=struct.unpack_from('<IIII',self.data,origin)
        assert j==i and (n,m,r)==tuple(int(row[k]) for k in ('words','alt','letters'))
        origin+=16
        a=np.frombuffer(self.data,dtype='u1',count=r,offset=origin)
        w=np.frombuffer(self.data,dtype='<u4',count=2*(n+m),offset=origin+r)
        return a,w[:n],w[n:n+m],w[n+m:n+m+n],w[n+m+n:]

    def sample(self,rng,k):
        if k not in self.windows:
            col='letters' if k==0 else 'words'
            self.windows[k]=list(itertools.accumulate(max(0,int(row[col])-SIZE+1) for row in self.register))
        import bisect
        where=self.windows[k]
        z=rng.randrange(where[-1])
        doc=bisect.bisect_right(where,z)
        start=z-(where[doc-1] if doc else 0)
        vals=list(map(int,self.get(doc)[k][start:start+SIZE]))
        assert len(vals)==SIZE
        return doc,start,vals

    def alignments(self,hit):
        assert hit['count']==1
        row=self.get(hit['doc'])
        ver=hit['layout']
        assert ver in (0,1,2)
        pos=hit['offset']
        if ver:
            assert hit['letter']==sum(map(int,row[ver+2][:pos]))
        else:
            assert hit['letter']==pos
        refs=[row[ver][pos:pos+SIZE].tolist()]
        twin=hit['twin']
        if twin!=-1:
            assert ver==1
            refs.append(row[2][twin:twin+SIZE].tolist())
            assert refs[0][:CUT]==refs[1][:CUT]
        assert all(len(z)==SIZE for z in refs)
        return refs


def find(work,job,inputs,source=None):
    # 'inputs' are exactly the 64 training units. Test values and the source
    # ids are never serialized to the executable.
    inp=work/(job+'.q')
    out=work/(job+'.csv')
    with inp.open('w',encoding='ascii') as f:
        for j,(lev,seq) in enumerate(inputs):
            assert len(seq)==CUT and lev in (0,1)
            print(j,lev,*seq,file=f)
    result=subprocess.run([str(work/'lookup'),str(source or work/'streams.bin'),str(inp),str(out)],
                          check=True,text=True,capture_output=True)
    print(job,result.stdout.strip(),flush=True)
    data=[{k:int(v) for k,v in r.items()} for r in table(out)]
    assert len(inputs)==len(data) and all(d['id']==i for i,d in enumerate(data))
    return data,result.stdout.strip()


def evaluate(hit,bank,seq):
    empty=dict(correct='',worst='',new_conflicts='',passage=0)
    if hit['count']!=1:
        return dict(status='no_match' if not hit['count'] else 'ambiguous',**empty)
    refs=bank.alignments(hit)
    scores=[]
    conflicts=[]
    for ref in refs:
        assert equations_match(seq[:CUT],ref[:CUT])
        rule={s:v for s,v in zip(seq[:CUT],ref[:CUT]) if s}
        scores.append(sum(s in rule and rule[s]==v for s,v in zip(seq[CUT:],ref[CUT:])))
        conflicts.append(not equations_match(seq[CUT:],ref[CUT:]))
    total,nforms=predictable(seq)
    if total<6 or nforms<3:
        state='few'
    elif min(scores)<total:
        state='wrong'
    elif any(conflicts):
        state='conflict'
    else:
        state='success'
    return dict(status=state,correct=max(scores),worst=min(scores),
                new_conflicts=int(any(conflicts)),passage=int(state=='success'))


def evaluate_batch(bank,job,batch):
    inputs=[]
    ids=[]
    for lev,s in batch:
        assert len(s)==SIZE
        fit=s[:CUT]
        if eligible(fit):
            ids.append(len(inputs))
            inputs.append((lev,fit))
        else:
            ids.append(None)
    hits,summary=find(bank.work,job,inputs)
    for idx,((lev,s),qid) in enumerate(zip(batch,ids)):
        edges,distinct=info(s[:CUT])
        pred,forms=predictable(s)
        hit=hits[qid] if qid is not None else None
        base=dict(id=idx,level=lev,edges=edges,types=distinct,predictable=pred,forms=forms,
                  passed_fit=int(qid is not None),matches=hit['count'] if hit else '',
                  ref='',layout='',offset='',letter='',twin='')
        if hit and hit['count']==1:
            base.update(ref=hit['doc'],**{k:hit[k] for k in ('layout','offset','letter','twin')})
        if hit:
            scores=evaluate(hit,bank,s)
        else:
            scores=dict(status='low_information',correct='',worst='',new_conflicts='',passage=0)
        yield dict(**base,**scores)


COLUMNS=('id level edges types predictable forms passed_fit matches ref layout offset letter twin '
         'status correct worst new_conflicts passage')
