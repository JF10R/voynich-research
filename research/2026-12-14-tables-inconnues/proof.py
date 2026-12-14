"""Study 106. Pure Python checker. No optimizer, plaintext or secret key."""
from collections import Counter,defaultdict
import csv,hashlib,itertools,json,sys
from pathlib import Path
if not __debug__:
    raise RuntimeError("Assertions required")
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=HERE/'resultats'
UNIT=10**6


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(path,rows,fields):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf8',newline='') as fh:
        w=csv.DictWriter(fh,fields.split(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def dump(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf8')


def read(path):
    with path.open(encoding='utf8',newline='') as fh:
        return list(csv.DictReader(fh))


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def ceiling(n,d):
    return -(-n//d)


def check(bank,certificate,budget=138):
    """Compute *valid* integer lower bounds from any allocation, irrespective of its provenance."""
    u,p,s=Counter(),Counter(),Counter()
    assert budget>=0 and all(len(w)>0 and isinstance(f,int) and f>0 for w,f in bank.items())
    for word,charges in certificate.items():
        assert word in bank
        assert len(word)==len(charges) and all(type(x)==int and 0<=x<=charges[0] for x in charges)
        c=charges[0]
        u[word]=c
        for j,charge in enumerate(charges[1:],1):
            p[word[:j]]+=charge
            s[word[j:]]+=c-charge
    roles=[sorted(r.values(),reverse=True) for r in (u,p,s)]
    top=[a[0] if a else 0 for a in roles]
    total=sum(u.values())
    alone=[sum(a[:budget]) for a in roles]
    mixed=sum(sorted(itertools.chain(*roles),reverse=True)[:3*budget])
    assert total>=0 and mixed>=sum(alone)
    # A type outside the selected inventory contributes at most peak.
    # Per occurrence the cap is peak weighted by inverse frequency.
    peak=max(top[:1])
    weighted=max((ceiling(c,bank[w]) for w,c in u.items()),default=0)
    diff=max(0,total-sum(alone))
    delta=max(0,total-mixed)
    return dict(weight=total,maxU=top[0],maxP=top[1],maxS=top[2],paidU=alone[0],
                paidP=alone[1],paidS=alone[2],mixed=mixed,type_cap=peak,position_cap=weighted,
                size=ceiling(total,max(1,sum(top))),sum_min=ceiling(total,max(1,max(top))),
                outside_types=ceiling(diff,max(1,peak)),outside_tokens=ceiling(diff,max(1,weighted)),
                free_types=ceiling(delta,max(1,peak)),free_tokens=ceiling(delta,max(1,weighted)))


def decode(path):
    d={}
    for r in read(path):
        assert r['word'] not in d
        d[r['word']]=[int(r['weight'])]+list(map(int,r['prefix_shares'].split()))
    return d


def write(path,allocation):
    rows=[dict(word=w,weight=v[0],prefix_shares=' '.join(map(str,v[1:]))) for w,v in sorted(allocation.items())]
    save(path,rows,'word weight prefix_shares')


def stats(values):
    return {k:max(z[k] for z in values) for k in
            ('size','sum_min','outside_types','outside_tokens','free_types','free_tokens')}


def verify(folder):
    sets=defaultdict(dict)
    for r in read(folder/'sets.csv'):
        assert r['word'] not in sets[r['sample']]
        sets[r['sample']][r['word']]=int(r['count'])
    all_scores=defaultdict(list)
    for row in read(folder/'proofs.csv'):
        tag=row['sample']
        rowfile=folder/row['path']
        allocation=decode(rowfile)
        expected=check(sets[tag],allocation)
        assert sha(rowfile.read_bytes())==row['sha256']
        for k,v in expected.items():
            assert row[k]==str(v),(tag,k,v)
        all_scores[tag].append(expected)
    summary=read(folder/'summary.csv')
    assert set(all_scores)==set(sets)=={r['sample'] for r in summary}
    for row in summary:
        tag=row['sample']
        report=stats(all_scores[tag])
        report.update(types=len(sets[tag]),tokens=sum(sets[tag].values()))
        assert all(str(v)==row[k] for k,v in report.items()),(tag,report)
    print(len(sets),'samples,',sum(map(len,all_scores.values())),'certificates checked')


if __name__=='__main__':
    verify(Path(sys.argv[1]) if len(sys.argv)>1 else OUT/'02-lectures')
