"""A fixed hidden-key benchmark. No transcription of the Voynich is opened here."""
from align import *
import unicodedata,zipfile
DIR=OUT/'01-nouveaux'


def language(name):
    sources=read(HERE.parent/'2026-12-14-alphabet-de-ligne/SOURCES.csv')
    pin=next(r for r in sources if r['path']==name+'.zip')
    path=EXTRA/pin['path']
    assert sha(path.read_bytes())==pin['sha256']
    with zipfile.ZipFile(path) as z:
        pages=z.read(name+'.txt').decode('utf-8-sig')
    rendered=''.join(re.sub('^[^ ]+ [0-9]+:[0-9]+ ','',l.lower()) for l in pages.splitlines())
    normalized=unicodedata.normalize('NFKD',rendered).translate(str.maketrans('jvwk','iuuc'))
    return re.sub('[^a-z]','',normalized)


def make(source,seed,case):
    rng=random.Random(seed)
    noise,rate,h=(.03,.04,6) if case=='hard' else (.01,.01,2)
    symbols='abcdefghilmnopqrstuxyz'
    assert len(symbols)==22 and set(source)<=set(symbols)
    ids=list(range(len(symbols)*h+8))
    rng.shuffle(ids)
    table={s:ids[i*h:(i+1)*h] for i,s in enumerate(symbols)}
    def encode(message):
        out=[]
        for c in message:
            if rng.random()<rate:
                out.append(rng.choice(ids[-8:]))
            out.append(rng.choice(ids) if rng.random()<noise else rng.choice(table[c]))
        return out
    blocks=rng.sample(range(0,len(source)-360,360),14)
    if case!='none':
        blocks[10:]=blocks[:4]
    rng.shuffle(blocks)
    texts=[encode(source[z:z+300]) for z in blocks]
    true={(i,j) for i,j in itertools.combinations(range(14),2) if blocks[i]==blocks[j]}
    assert len(true)==(0 if case=='none' else 4)
    # Return only the two fixed excerpts to the caller's comparison code.
    return [s[24:120] for s in texts],[s[152:248] for s in texts],true,blocks


def run():
    assert load(OUT/'00-logiciel/check.json')['qualified']
    scores=[]
    detailed=[]
    for lang,name in enumerate(['latVUC_vpl','ita1885_vpl']):
        source=language(name)
        for case in ['mild','none','hard']:
            start=1070400+100*lang+20*['mild','none','hard'].index(case)
            for k in range(12):
                seed=start+k
                a,b,true,blocks=make(source,seed,case)
                choices,_,_,total=matches(a,b,list(range(14)),seed*100,7,7,999)
                first={(z['i'],z['j']) for z in choices}
                final={(z['i'],z['j']) for z in choices if z['keep']}
                info=dict(lang=name,case=case,seed=seed)
                scores.append(dict(**info,truth=len(true),rank=total,hits=len(true&first),recovered=len(true&final),
                                   false=len(final-true),starts=' '.join(map(str,blocks))))
                for r in choices:
                    detailed.append(dict(**info,positive=int((r['i'],r['j']) in true),**r))
            print(name,case,Counter({key:sum(row[key] for row in scores[-12:])
                      for key in ['hits','recovered','false']}),flush=True)
    summary={}
    for case in ['mild','none','hard']:
        group=[r for r in scores if r['case']==case]
        summary[case]={k:sum(r[k] for r in group) for k in ['truth','rank','hits','recovered','false']}
    summary['qualified']=(summary['mild']['recovered']>=.9*96 and
                          summary['mild']['false']==summary['none']['false']==0)
    for f,rows in [('trials',scores),('pairs',detailed)]:
        save(DIR/(f+'.csv'),rows)
    dump(DIR/'summary.json',summary)
    print(summary)


if __name__=='__main__':
    run()
