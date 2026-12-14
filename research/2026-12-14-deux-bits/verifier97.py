"""Vérifier l'étude 97 avec des polynômes de tours. Aucun import du projet."""
import csv, json, math, re, sys
from collections import Counter, defaultdict
from pathlib import Path
from fractions import Fraction as Q
from math import comb, factorial

if not __debug__: raise SystemExit("Relancer sans -O")
root = Path(sys.argv[1])
folder = root / 'research/2026-12-14-deux-bits/resultats/03-test'
split = json.loads((root / 'research/2026-12-12-initiales-masquees/resultats/01-inventaire/split.json').read_text())

def table(name):
    with (folder/name).open(encoding='utf8',newline='') as fd:
        return list(csv.DictReader(fd))

def segments(path,metadata):
    for line in path.read_text(encoding='latin-1').splitlines():
        if (m:=re.fullmatch(r'<(f\w+)>\s+<!(.*)>',line)):
            metadata.setdefault(m[1],dict(re.findall(r'\$(\w)=(\w+)',m[2])))
        elif (m:=re.fullmatch(r'<(f\w+)\.(\d+\w*),[^!]P0>\s*(.*)',line)):
            page=m[1]
            fields=metadata[page]
            sheet=fields['Q']+fields['B']
            if sheet not in split['test'] and sheet not in split['fit']: continue
            raw=re.sub(r'<(?:[!@][^>]*|%|\$)>','',m[3].strip())
            raw=raw.translate(str.maketrans('','','{}!'))
            for s in re.split(r'<[~-]>',raw):
                line=[]
                for token in s.split('.')+['']:
                    if re.fullmatch('[a-z]+',token):
                        line.append(token)
                    elif line:
                        yield page,sheet,fields.get('L','?'),tuple(line)
                        line=[]

def tokenized(w,code):
    comp = set('cth ckh cfh cph sh ch'.split()) if code!='EVA' else set()
    if code=='runs': comp.update('eee ee iii ii'.split())
    signs=[]
    while w:
        sign = next((w[:k] for k in (3,2) if w[:k] in comp), w[0])
        signs.append(sign)
        w=w[len(sign):]
    return tuple(signs)

def cells(rows,code,k):
    training=set()
    grid=defaultdict(list)
    count=0
    for page,sheet,group,words in rows:
        if sheet in split['fit']:
            training.update(words)
            continue
        count+=len(words)
        for i,w in enumerate(words):
            u=tokenized(w,code)
            if len(u)<k+2: continue
            role=('start' if i==0 else 'in')+('-end' if i==len(words)-1 else '')
            j=(len(u)-k)//2
            block=u[j:j+k]
            key=(page,sheet,group,role,str(len(u)),'.'.join(block))
            grid[key].append((u[:j+k],u[j+k:]))
    matrices={}
    for key,items in grid.items():
        a,b=zip(*items)
        if min(len(set(a)),len(set(b)))<2: continue
        if any(tokenized(''.join(x+y),code)!=x+y for x in set(a) for y in set(b)): continue
        matrices[key]=[tuple(''.join(x+y) in training for y in b) for x in a]
    return count,len(training),matrices

def rook_counts(matrix):
    # Travailler avec les succès ou les échecs sur le plateau, au choix.
    n=len(matrix)
    candidates=[]
    for lines in (matrix,tuple(zip(*matrix))):
        for color in (False,True):
            blocks=Counter(tuple(i for i,v in enumerate(line) if v==color) for line in lines)
            blocks.pop((),None)
            candidates.append((math.prod(v+1 for v in blocks.values()),color,blocks))
    _,color,blocks=min(candidates,key=lambda t:t[0])
    # R_t est le nombre de façons de placer t tours sur la couleur retenue.
    # Chaque ligne peut être inutilisée. Les colonnes de même profil se groupent.
    choices=[tuple(j for j,c in enumerate(blocks) if i in c) for i in range(n)]
    current={tuple(blocks.values()):1}
    for allowed in sorted(choices,key=len):
        if not allowed: continue
        nxt=dict(current)
        for left,v in current.items():
            for j in allowed:
                if left[j]:
                    key=left[:j]+(left[j]-1,)+left[j+1:]
                    nxt[key]=nxt.get(key,0)+v*left[j]
        current=nxt
    rook=[0]*(n+1)
    m=sum(blocks.values())
    for rem,v in current.items(): rook[m-sum(rem)]+=v
    # R_t (n-t)! = somme_j C(j,t) P_j. Inversion binomiale.
    p=[sum((-1)**(t-j)*comb(t,j)*rook[t]*factorial(n-t) for t in range(j,n+1)) for j in range(n+1)]
    if not color: p.reverse()
    assert min(p)>=0 and sum(p)==factorial(n)
    return p

def join(poly,p):
    shift=min(i for i,v in enumerate(p) if v)
    keep=[(i-shift,c) for i,c in enumerate(p) if c]
    if len(keep)==1: return shift,poly
    result=[0]*(len(poly)+max(i for i,c in keep))
    for j,v in keep:
        for i,u in enumerate(poly):
            result[i+j]+=u*v
    return shift,result

def verify(name,n,nt,matrices,saved,score,sheets):
    assert set(matrices)==set(saved)
    ledger=defaultdict(Q)
    total=mean=offset=0
    poly=[1]
    for key,matrix in matrices.items():
        r=saved[key]
        p=rook_counts(matrix)
        observed=sum(row[j] for j,row in enumerate(matrix))
        ex=Q(sum(map(sum,matrix)),len(matrix))
        assert int(r['hits'])==observed and Q(r['mean'])==ex
        assert tuple(map(int,r['counts'].split()))==tuple(p)
        total+=observed;mean+=ex
        if sum(bool(x) for x in p)>1:
            ledger[key[1]]+=observed-ex
        s,poly=join(poly,p)
        offset+=s
    assert ledger==sheets
    assert int(score['words'])==n and int(score['training_types'])==nt
    assert total==int(score['observed']) and float(mean)==float(score['expected'])
    assert int(score['low'])==offset and int(score['high'])==offset+len(poly)-1
    prob=Q(sum(poly[total-offset:]),sum(poly))
    assert prob==Q(score['tail_ratio'])
    assert sum(y>0 for y in ledger.values())==int(score['positive_sheets'])
    assert len(ledger)==int(score['sheets'])
    print(name,len(saved),total,round(float(mean),5),float(prob),sum(y>0 for y in ledger.values()),len(ledger),flush=True)

def main():
    detail=defaultdict(dict)
    ledger=defaultdict(dict)
    for r in table('cells.csv'):
        key=tuple(r[k] for k in ('page','sheet','group','role','length','pivot'))
        assert key not in detail[r['test']]
        detail[r['test']][key]=r
    for r in table('sheets.csv'): ledger[r['test']][r['sheet']]=Q(r['gain'])
    metadata={}
    texts={ed:list(segments(root/'voynich_20261028/data'/fn,metadata)) for ed,fn in [('ZL','ZL3b-n.txt'),('IT','IT2a-n.txt')]}
    for r in table('scores.csv'):
        tag='_'.join([r['corpus'],r['units'],r['memory']])
        matrices=cells(texts[r['corpus']],r['units'],int(r['memory']))
        verify(tag,*matrices,detail[tag],r,ledger[tag])

if __name__=='__main__':main()
