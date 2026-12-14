"""Forward predictions from a hidden ten-word example. Unique spelling required."""
from columns118 import *
CAL=OUT/'04-validation'
TEST=OUT/'05-folio'


def dictionary(lex,n):
    d=defaultdict(set)
    for w in lex:
        word=normal(w,n)
        d[bag(word)].add(word)
    return dict(d)


def scrambled(tab,rng):
    vals=[y for a,b in tab for y in b]
    rng.shuffle(vals)
    return tuple((a,tuple(vals.pop() for _ in ys)) for a,ys in tab)


def coded(words,n,rng):
    alpha=ALPHA+(FINAL if n==27 else '')
    syms=[chr(65+i) for i in range(len(alpha))]
    rng.shuffle(syms)
    enc=dict(zip(alpha,syms))
    return [''.join(enc[c] for c in rng.sample(w,len(w))) for w in words],enc


def report(tab,d,train,events,truth=False,complete=None):
    known={x for a,b in tab for x in a}
    seen={bag(w) for w in train}
    history=set()
    log=[]
    s=Counter()
    for loc,k,w,target in events:
        row=dict(locus=loc,position=k,cipher=w,decision='',lexemes='',all_books='',forced='')
        if not truth and not re.fullmatch(r'[0-9A-Z]+',w):
            assert not truth
            choice='uncertain'
        elif bag(w) in seen:
            choice='seen'
        elif bag(w) in history:
            choice='repeat'
        else:
            history.add(bag(w))
            if set(w)-known:
                choice='unknown'
            elif (value:=predicted(tab,w)) is None:
                choice='ambiguous_key'
            else:
                options=d.get(value,())
                row.update(lexemes=len(options),forced=value if not truth else '')
                if complete is not None:
                    row['all_books']=len(complete.get(value,()))
                if len(options)==1:
                    choice='one'
                    if truth and next(iter(options))==target:
                        s['right']+=1
                elif options:
                    choice='several'
                else:
                    choice='absent'
        s[choice]+=1
        if not truth:
            row['decision']=choice
            log.append(row)
    stat=summary(s,truth)
    assert stat['tokens']==len(events)
    return stat,log


def summary(s,truth):
    r={k:s[k] for k in ['uncertain','seen','repeat','unknown','ambiguous_key','one','several','absent']}
    r['tokens']=sum(r.values())
    r['forced']=r['one']+r['several']+r['absent']
    r['covered']=r['one']+r['several']
    r['distinct']=r['unknown']+r['ambiguous_key']+r['forced']
    if truth:
        r['right']=s['right']
    return r


def measure(batches):
    rows=[]
    for n in (27,22):
        for section in (*HOLD,'Bible','MT','MT_joined'):
            subset=[r for r in batches if r['forms']==n and
                    (r['book']==section or (section=='Bible' and r['book'] in HOLD))]
            nums=[sum(s[k] for s in subset) for k in ['tokens','distinct','forced','covered','one','right',
                            'fake_one','fake_right','fake_covered','fake_forced']]
            ag=dict(zip(['total','new','certain','attested','announced','right',
                         'wrong_key_n','wrong_key_right','wrong_key_attested','wrong_key_forced'],nums))
            q=sum(s['one']>=5 for s in subset)
            assert ag['certain']==ag['wrong_key_forced']
            x,y,z,w=ag['right'],ag['announced'],ag['wrong_key_right'],ag['wrong_key_n']
            passed=(len(subset)>=30 and 5*q>=4*len(subset) and y>0 and w>0 and
                    10*x>=9*y and 10*(x*w-y*z)>=3*y*w)
            rows.append(dict(forms=n,book=section,n=len(subset),at_least_five=q,
                       **ag,precision=round(x/y,6) if y else None,
                       fake_precision=round(z/w,6) if w else None,gate=int(passed)))
    return rows


def run():
    assert load(DST/'checks.json')['gate']
    rng=random.Random(SEED+124)
    lex,study=corpora()
    batches=[]
    for n in (27,22):
        d=dictionary(lex,n)
        for bk in (*HOLD,'MT','MT_joined'):
            stream=[normal(w,n) for w in study[bk]]
            for k in range(0,len(stream)-199,200):
                target=stream[k:k+200]
                c,enc=coded(target,n,rng)
                g=classes(c[:10],target[:10])
                assert g and all({enc[y] for y in ys}==set(xs) for xs,ys in g)
                v=[('',j+1,w,z) for j,(w,z) in enumerate(zip(c,target)) if j>=10]
                for _,_,word,gold in v:
                    true=predicted(g,word)
                    assert true is None or true==bag(gold)
                actual,_=report(g,d,c[:10],v,True)
                sham,_=report(scrambled(g,rng),d,c[:10],v,True)
                batches.append(dict(forms=n,book=bk,first=k+1,
                      solutions=math.prod(math.factorial(len(xs)) for xs,_ in g),
                      known=len(set(''.join(c[:10]))),**actual,
                      **{'fake_'+key:sham[key] for key in ['one','right','covered','forced']}))
    rows=measure(batches)
    write(CAL/'blocks.csv',batches)
    write(CAL/'summary.csv',rows)
    dump(CAL/'gate.json',dict(blocks=len(batches),training_tokens=sum(lex.values()),
       vocabulary=len(lex),reserved_counts={k:len(v) for k,v in study.items()},
       passed=all(r['gate'] for r in rows if r['book'] in ('Bible','MT'))))
    print((CAL/'summary.csv').read_text())


if __name__=='__main__':
    run()
