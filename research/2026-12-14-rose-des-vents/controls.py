"""Checks using the 1895 already seen readings and new artificial cases."""
from rose import RESULT,save,dump,score,local,shuffled,artificial
import re

# Steinmeyer & Sievers, volume III, p. 608, MLXVII, only the intercardinals.
# Spelling after joining lines. Latin: first Latin name in the entry for d,
# retaining the two names printed side by side in note 4.
CONTROL={
    "d":[('Ostansundan','Sundanostan'),('Sundanuuestan','Uvestansundan'),
         ('Vuestannord','Norduuestan'),('Nordostan','Ostannord')],
    "b":[('Ostan-svn dan','Svndan ostan'),('Svndan westan','Westan svndan'),
         ('Westan nordvn','Nordvn westan'),('Nordastan','Ostannord')],
    "Latin_d":[('Eurus','Euroauster'),('Euronothus affricus','Affricus'),
               ('Chorus','Cyrcias'),('Aquilo','Vulturnus')]
}


def norm(x,source):
    text=x.lower()
    if source in ('b','d'):
        text=text.replace('v','u')
    return re.sub('[^a-z]','',text)


def main():
    out=RESULT/'01-munich'
    texts=[]
    decisions=[]
    audit={}
    for name,source in CONTROL.items():
        data=tuple((norm(a,name),norm(b,name)) for a,b in source)
        for i,(pair,orig) in enumerate(zip(data,source)):
            texts.append(dict(witness=name,q=i+1,first=orig[0],second=orig[1],
                               x=pair[0],y=pair[1],**local(pair)))
        audit[name]={}
        for order,flips in [('direct',(False,)),('either',(False,True))]:
            stats,rows=score(data,flips)
            decisions.extend(dict(witness=name,order=order,**r) for r in rows)
            audit[name][order]=dict(**stats,orders_0_to_4=shuffled(data,flips))
    save(out/'names.csv',texts,'witness q first second x y size_a size_b bag_gap swaps')
    save(out/'held.csv',decisions,'witness order omit guesses forecast hit')
    audit['artificial']={}
    tests=[]
    for model in ['bare','suffix','decoy']:
        for i in range(100):
            seed=103121400+i
            cases=artificial(model,seed)
            result,_=score(cases)
            tests.append(dict(model=model,seed=seed,**result))
        audit['artificial'][model]=sum(t['hits']==4 for t in tests if t['model']==model)
    a=audit['artificial']
    ok=(audit['d']['direct']['hits']==4 and audit['b']['direct']['complete']==0 and
        sum(r['swaps']>0 for r in texts if r['witness']=='b')>=3 and
        a['bare']>=95 and a['suffix']>=95 and not a['decoy'])
    audit['qualified']=ok
    save(out/'trials.csv',tests,'model seed complete three unique hits')
    dump(out/'control.json',audit)
    print(audit)


if __name__=='__main__':
    main()
