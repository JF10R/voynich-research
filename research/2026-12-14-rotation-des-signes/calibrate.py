"""Study 102. Reads only external controls and the source descriptor of study 97."""
from cycle import (sha,dump,save,singletons,discovery,ROOT,RESULT,HERE)
from collections import Counter
from itertools import combinations,permutations
from pathlib import Path
from zipfile import ZipFile
import json,random,re,sys,unicodedata
from math import ceil

EVID=RESULT/'01-temoins'
inputs={
    'webtoy.html':('https://zodiackillerciphers.com/wiki/index.php?title=Webtoy%27s_transcription_scheme',
                   '0b892414acc7b941801b7fddf6c2af14051884d9d9cc1c70627d540ae79dfc5f'),
    'key.html':('https://zodiackillerciphers.com/408/key.html',
                '2d6650c38273a305bbe71fcc08c1f63748ccb077c41f925bdf06918b8ad6d6af')}


def keyrows(directory):
    web,html=[(directory/name).read_text(encoding='latin1') for name in inputs]
    web=re.search(r'<pre>(.*?)</pre>',web,re.S)[1].strip().splitlines()
    pics=[re.findall(r'src="alphabet/darker/([^"]+).jpg"',r)
          for r in re.findall(r'<tr class="c">(.*?)</tr>',html,re.S)]
    truth=[re.findall(r'<td[^>]*>\s*([A-Z])',r)
           for r in re.findall(r'<tr class="p">(.*?)</tr>',html,re.S)]
    assert all(len(stream)==24 and all(len(line)==17 for line in stream)
               for stream in (web,pics,truth))
    pairs=set(zip(''.join(web),sum(pics,[])))
    assert len(set(''.join(web)))==len(pairs)==len(set(sum(pics,[])))
    return [[(17*j+k+1,s,t) for k,(s,t) in enumerate(zip(line,truth[j]))]
            for j,line in enumerate(web)]


def audit_key(directory):
    lines=keyrows(directory)
    train=sum(lines[:8],[])
    pool=sorted(s for s,n in Counter(s for _,s,_ in train).items() if n>=3)
    table=[]
    examples=[]
    for k in (2,3,4):
        audit=Counter()
        for group in combinations(pool,k):
            audit['enumerated']+=1
            filt=lambda panel:[hit for hit in panel if hit[1] in group]
            first=filt(train)
            order=[s for _,s,_ in first[:k]]
            valid=lambda hits,offset:all(s==order[(offset+j)%k] for j,(_,s,_) in enumerate(hits))
            if len(set(order))!=k or not valid(first,0):
                continue
            audit['fit']+=1
            second=filt(sum(lines[8:16],[]))
            if not second:
                audit['empty']+=1
                continue
            if not valid(second,len(first)):
                continue
            audit['continued']+=1
            valid_group=len(set(t for _,_,t in first+second))==1
            common=set.intersection(*[{t for _,s,t in first+second if s==a} for a in order])
            majority=[Counter(t for _,s,t in sum(lines,[]) if s==a).most_common(1)[0][0] for a in order]
            audit['same_at_every_hit']+=int(valid_group)
            audit['shared_reading']+=bool(common)
            audit['same_full_key_mode']+=len(set(majority))==1
            if k==4:
                cuts=[filt(r) for r in lines[8:16]]
                starts=[r[0][1] for r in cuts if r]
                good=sum(valid(sum(p,[]),len(first)) for p in permutations(cuts))
                last=filt(sum(lines[16:],[]))
                broken=next((pos for j,(pos,s,_) in enumerate(last)
                             if s!=order[(len(first)+len(second)+j)%k]),None)
                examples.append(dict(ordered_variants=order,fit=len(first),next=len(second),
                    same_reading=valid_group,firsts=len(starts),reset_matches=starts.count(order[0]),
                    permuted_orders_matching=good,permutations=40320,last=len(last),
                    first_mismatch_line=1+(broken-1)//17 if broken else None,
                    first_mismatch_col=1+(broken-1)%17 if broken else None))
        table.append(dict(size=k,**audit))
    return dict(symbols_admitted=len(pool),cards=table,examples=examples)


def latin(source):
    meta=json.loads((HERE.parent/'2026-12-14-deux-bits/resultats/01-bits/sources.json').read_text())['latVUC_vpl.zip']
    assert sha(source.read_bytes())==meta['sha256']
    with ZipFile(source) as archive:
        data=archive.read(meta['member'])
    assert sha(data)==meta['member_sha256']
    body=' '.join(x.split(' ',2)[-1] for x in data.decode('utf-8-sig').splitlines())
    base=unicodedata.normalize('NFKD',body.casefold().replace('æ','ae').replace('œ','oe'))
    words=re.findall('[a-z]+',''.join(s for s in base if not unicodedata.combining(s)))
    return words,meta


def problem(src,n,seed):
    rand=random.Random(seed)
    width=n*32
    stream=[]
    fo=src+src[:width]
    for _ in range(32):
        start=rand.randrange(len(src))
        stream.append(fo[start:start+width])
    cnt=Counter(u for panel in stream for u in panel)
    focus=[k for k,_ in cnt.most_common(3)]
    ids=list(range(len(cnt)+6))
    rand.shuffle(ids)
    key={k:tuple(ids.pop() for _ in range((focus.index(k)+2) if k in focus else 1))
         for k in cnt}
    assert not ids
    groups=[key[k] for k in focus]
    pairs={tuple(sorted(p)) for g in groups for p in combinations(g,2)}
    assert len(pairs)==10
    return stream,key,pairs


def encode(stream,key,n,name,seed):
    rng=random.Random(seed+200000)
    out=[]
    alphabet=list(key)
    # A meaningless generator emits a target symbol one time in three.
    common=[k for k,vals in key.items() if len(vals)>1]
    for j,page in enumerate(stream):
        lines=[]
        indices=Counter()
        if name=='no_message':
            page=[rng.choice(alphabet if rng.randrange(3) else common) for _ in page]
        for i in range(0,len(page),n):
            if name=='reset':
                indices.clear()
            row=[]
            for x in page[i:i+n]:
                g=key[x]
                if len(g)==1 or name=='block':
                    row.extend(g)
                elif name=='free':
                    row.append(rng.choice(g))
                else:
                    row.append(g[indices[x]%len(g)])
                    indices[x]+=1
            lines.append(row)
        if name=='shuffle':
            rng.shuffle(lines)
        out.append((j,lines))
    return out


def evaluate(runs):
    fit,_=discovery(runs[:16])
    test,_=discovery(runs[16:],sorted(fit))
    return set(fit),set(test)


def calibration(words):
    rows=[]
    summary={}
    for level,src,n in [('letter',''.join(words),45),('word',words,10)]:
        for trial in range(40):
            seed=12014000+100*n+trial
            stream,key,pairs=problem(src,n,seed)
            for name in ('cycle','free','reset','shuffle','block','no_message'):
                runs=encode(stream,key,n,name,seed)
                learn,pred=evaluate(runs)
                true=pairs if name in ('cycle','no_message') else set()
                observed=len(true & pred)
                tested=0
                if name in ('reset','cycle','block','no_message'):
                    records=[(j*32+i,row) for j,lines in runs for i,row in enumerate(lines)]
                    forbidden=singletons(records)[0]
                    assert all(x not in forbidden for g in pairs for x in g)
                    tested=len(set(x for g in pairs for x in g))
                rows.append(dict(level=level,trial=trial,seed=seed,model=name,
                                 planted=len(true),fit=len(learn),pred=len(pred),correct=observed,
                                 wrong=len(pred)-observed,complete=int(pred==true),
                                 invariants_checked=tested))
        group={}
        for name in sorted(set(r['model'] for r in rows)):
            case=[r for r in rows if r['model']==name and r['level']==level]
            item={k:sum(row[k] for row in case) for k in
                  ('planted','fit','pred','correct','wrong','complete','invariants_checked')}
            item.update(alarms=sum(bool(r['wrong']) for r in case),trials=len(case))
            group[name]=item
        group['accepted']=(all(group[m]['alarms']<=2 for m in ('free','reset','shuffle','block'))
            and all(group[m]['correct']*10>=group[m]['planted']*9
                    and group[m]['correct']*100>=group[m]['pred']*99
                    for m in ('cycle','no_message')))
        summary[level]=group
        print(level,'qualified',group['accepted'],'recovered',group['cycle']['correct'],
              'counter',group['no_message']['correct'],flush=True)
    return rows,summary


def main():
    ext,latinzip=map(Path,sys.argv[1:])
    for name,(_,expected) in inputs.items():
        assert sha((ext/name).read_bytes())==expected
    witness=audit_key(ext)
    print(json.dumps(witness),flush=True)
    words,meta=latin(latinzip)
    dump(EVID/'sources.json',{**{k:dict(url=u,sha256=h) for k,(u,h) in inputs.items()},
                              'latVUC_vpl.zip':meta})
    dump(EVID/'projection.json',witness)
    rows,summary=calibration(words)
    save(EVID/'runs.csv',rows,'level trial seed model planted fit pred correct wrong complete invariants_checked')
    dump(EVID/'controls.json',summary)


if __name__=='__main__':
    main()
