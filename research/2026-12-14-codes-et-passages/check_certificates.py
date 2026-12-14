"""Verify diagnostics by a sliding counter independent of the interval search."""
from common import *
from engine import Bank
from reread import material


def direct(text,length,m):
    amount=Counter(text[:length])
    doubled=Counter(x for x,y in zip(text,text[1:length]) if x==y)
    top=score=sum(n for w,n in doubled.items() if amount[w]>=m)
    best=0
    for i in range(length,len(text)):
        y=text[i]
        x=text[i-length]
        score-=doubled[x]*(amount[x]>=m)
        amount[x]-=1
        doubled[x]-=int(text[i-length+1]==x)
        score+=doubled[x]*(amount[x]>=m)
        score-=doubled[y]*(amount[y]>=m)
        amount[y]+=1
        doubled[y]+=int(text[i-1]==y)
        score+=doubled[y]*(amount[y]>=m)
        if score>top:
            best=i-length+1
            top=score
    return top,best


def review(work):
    bank=Bank(work)
    obs=load(OUT/'05-frontiere/observed.json')['by_class']
    forms=table(OUT/'07-frequence/forms.csv')
    seen={}
    for r in table(OUT/'07-frequence/witness.csv'):
        cls=r['cls']
        m=int(r['m'])
        need=sum(int(w['doubles']) for w in forms
                 if w['cls']==cls and w['strict']==r['strict'] and int(w['minimum'])>=m)
        assert need==int(r['need'])
        if not int(r['excluded']):
            continue
        doc=int(r['doc'])
        layout=int(r['layout'])
        n=obs[cls]['upper']
        key=(doc,layout,n,m)
        if key not in seen:
            seen[key]=direct(bank.get(doc)[layout].tolist(),n,m)
        assert (int(r['maximum']),int(r['start']))==seen[key]
        assert need>int(r['maximum'])
    samples=[]
    tasks=table(OUT/'04-manuscrit/predictions.csv')
    outcomes=table(OUT/'06-relecture/all.csv')
    for hit in outcomes:
        if hit['dataset'] not in ('IT','ZL') or int(hit['failed']):
            continue
        task=tasks[int(hit['id'])]
        doc,pos=int(hit['ref']),int(hit['offset'])
        text=bank.get(doc)[0].tobytes().decode('ascii')
        tags,seq,ix=material(task['edition'],task['policy'])
        start=ix[task['first']]
        assert task['direction']=='direct'
        for step in [-1,1]:
            key={}
            for j in range(96):
                if w:=seq[start+j]:
                    assert key.setdefault(w,j)==j or text[pos+key[w]]==text[pos+j]
            for delta in range(1,1+len(tags)):
                i=95+delta if step==1 else -delta
                if not (0<=pos+i<len(text) and 0<=start+i<len(seq)):
                    raise ValueError("end of source")
                assert tags[start+i].startswith(task['page']+'.')
                w=seq[start+i]
                if w and text[pos+key.setdefault(w,i)]!=text[pos+i]:
                    samples.append(dict(id=int(hit['id']),ref=doc,offset=pos,direction=step,
                         alphabet=''.join(sorted(set(text[pos:pos+96]))),distance=delta,
                         group=w,origin=tags[start+key[w]],at=tags[start+i],
                         predicted=text[pos+key[w]],actual=text[pos+i]))
                    break
    save(OUT/'06-relecture/beyond.csv',samples,'id ref offset direction alphabet distance group origin at predicted actual')
    print(len(seen),'frequency certificates,',len(samples),'extensions')


if __name__=='__main__':
    review(Path(sys.argv[1]))
