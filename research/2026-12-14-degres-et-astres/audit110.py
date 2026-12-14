"""Stand-alone verification of the main witnesses. Standard library only."""
import csv,json,itertools,math
from pathlib import Path
from collections import Counter,defaultdict
base=Path(__file__).resolve().parent/'resultats'
if not __debug__:
    raise RuntimeError('Use Python without -O')


def fetch(p):
    return list(csv.DictReader((base/p).open(encoding='utf8')))


def run():
    names='Saturn Jupiter Mars Sun Venus Mercury Moon'.split()
    # Historical inputs re-entered by end degree and ruler for Gemini alone.
    gem={'Ptolemy':[(7,'H'),(13,'J'),(20,'V'),(26,'M'),(30,'S')],
         'Egypt':[(6,'H'),(12,'J'),(17,'V'),(24,'M'),(30,'S')]}
    gem['LibraM']=gem['Ptolemy']
    values={k:[next(v for end,v in a if end>=i) for i in range(1,31)] for k,a in gem.items()}
    values['one']=list(('HLSJMOV'*5)[:30])
    values['faces']=list('J'*10+'M'*10+'O'*10)
    tables=defaultdict(list)
    for t in fetch('01-tables/degrees.csv'):
        tables[t['table'],t['sign']].append(t['planet'])
    assert all(tables[k,'Gemini']==v for k,v in values.items())
    # Build each placement by deleting a degree from an array of loci
    # (the label at the hole), then use every starting point and direction.
    for t in fetch('04-verifications/gemini.csv'):
        arr=values[t['model']]
        n=int(t['slots'])
        g=list(range(7,22))
        if t['after']:
            g.insert(g.index(int(t['after']))+1,0)
        assert len(g)==n
        both=one=tot=0
        for i,j,d in itertools.product(range(30),range(n),[-1,1]):
            f={g[(j+d*k)%n]:arr[(i+k)%30] for k in range(n)}
            one+=f[10]==f[18]
            both+=f[10]==f[18] and f[9]==f[11]
            tot+=1
        assert (tot,one,both)==tuple(map(int,[t['draws'],t['okaly'],t['both']]))
    saved=fetch('01-tables/blocks.csv')
    mapping={r['locus']:r for r in saved}
    main=[r['locus'] for r in saved if r['sign']=='Gemini' and r['block']=='2']
    assert (main.index('f72r2.10'),main.index('f72r2.18'))==(3,11)
    assert all(not any(arr[i]==arr[(i+8)%30] for i in range(30))
               for k,arr in values.items() if k!='faces')
    # Construct independently the ten triplets by passing to the next three
    # cycle members. Work only with the source equality classes.
    sky='MOVHLSJ'
    triplets={}
    for i,key in enumerate('Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces'.split()):
        triplets[key]={sky[(3*i+j)%7] for j in range(3)}
        assert triplets[key]==set(tables['faces',key])
    minima={}
    for mode in ('three','two'):
        counts=defaultdict(Counter)
        for row in saved:
            if row[mode]:
                counts[row[mode]][row['sign']]+=1
        deficit={}
        for tag,hist in counts.items():
            required=min(sum(n for sign,n in hist.items() if p not in triplets[sign]) for p in sky)
            if required:
                deficit[tag]=required
        minimum=sum(deficit.values())
        minima[mode]=dict(minimum=minimum,deficit=deficit)
    checked=0
    for file in ['03-lectures/layouts.csv','04-verifications/face_witness.csv']:
        layouts=defaultdict(list)
        for t in fetch(file):
            ed=t.get('edition',t.get('reading'))
            layouts[t.get('model','faces'),ed,t.get('layout','marked')].append(t)
        for (model,ed,kind),records in layouts.items():
            d={}
            counts=Counter()
            fixed={}
            for t in records:
                loc=t['locus']
                r=mapping[loc]
                n=int(t['degree'])
                s=t['sign']
                assert r['sign']==s and t['planet']==tables[model,s][n-1]
                assert loc not in d
                d[loc]=n
                counts[s,n]+=1
                if r[ed] and t.get('freed','0')=='0':
                    assert fixed.setdefault(r[ed],t['planet'])==t['planet']
            assert len(d)==len(counts)==300
            if model=='faces':
                assert sum(int(w['freed']) for w in records)==minima[ed]['minimum']
            for s,b in set((t['sign'],t['block']) for t in saved):
                slots=[t['locus'] for t in saved if t['sign']==s and t['block']==b]
                alternatives=[slots]
                if kind=='sliding' and 'f72r2.19+' in slots:
                    slots.remove('f72r2.19+')
                    alternatives=[slots[:i]+['f72r2.19+']+slots[i:] for i in range(15)]
                def legal(l):
                    for part in (l,l[::-1]):
                        for j in range(len(l)):
                            v=part[j:]+part[:j]
                            if all((d[x]-d[v[0]])%30==i for i,x in enumerate(v)):
                                return True
                    return False
                assert any(legal(z) for z in alternatives)
            checked+=1
    for r in fetch('04-verifications/cancer.csv'):
        arr=tables[r['rule'],'Cancer']
        start=arr+arr
        all_=[start[i:i+7] for i in range(30)]
        readings=[l[j:]+l[:j] for x in all_ for l in [x,x[::-1]] for j in range(7)]
        scores=[sum(a==b for a,b in zip(l,r['proposal'])) for l in readings]
        assert (len(scores),max(scores),scores.count(7))==(420,int(r['best']),int(r['exact']))
    out=dict(main=main,face_minima=minima,full_witnesses=checked,block_checks=80,cancer_checks=10)
    (base/'04-verifications/audit.json').write_text(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
    print(out)


if __name__=='__main__':
    run()
