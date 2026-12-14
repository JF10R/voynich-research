"""The order-free zodiac comparison. Identical labels matter, not their pronunciation."""
from calendar105 import *
from capacity import decide,by_label
SIGN={'f70v2':3,'f70v1':4,'f71r':4,'f71v':5,'f72r1':5,'f72r2':6,'f72r3':7,
      'f72v3':8,'f72v2':9,'f72v1':10,'f73r':11,'f73v':12}
EXACT='f70v2.33'
PINS=load(HERE.parent/'2026-12-14-rotation-des-signes/resultats/02-lignes/inputs.json')
OUT3=OUT/'03-inscriptions'


def read():
    labels={}
    for ed,name in [('ZL','ZL3b-n.txt'),('IT','IT2a-n.txt')]:
        file=ROOT/'voynich_20261028/data'/name
        assert sha(file.read_bytes())==PINS[name]
        for i,s in enumerate(file.read_text('latin1').splitlines(),1):
            m=re.fullmatch(r'<(f\w+)\.(\d+),[@&]Lz>\s*(.*)',s)
            if not m:
                continue
            loc=m[1]+'.'+m[2]
            r=labels.setdefault(loc,dict(locus=loc,month=SIGN[m[1]]))
            assert ed not in r
            clock=re.match(r'<!([0-9]{2}:[0-9]{2})>',m[3])
            r[ed]=m[3][clock.end():].strip() if clock else m[3]
            r[ed+'_line']=i
            if ed=='ZL':
                r['clock']=clock[1] if clock else ''
    assert len(labels)==299
    assert all(set(x)=={'locus','month','ZL','IT','clock','ZL_line','IT_line'} for x in labels.values())
    assert Counter(x['month'] for x in labels.values())=={m:30-(m==6) for m in range(3,13)}
    return list(labels.values())


def joint(row,edition,kind):
    ok=[]
    for ed in ('ZL','IT') if edition=='joint' else (edition,):
        s=row[ed]
        if kind=='joined':
            s=s.translate(str.maketrans('','',',.'))
        if not re.fullmatch(r'[a-z]+(\.[a-z]+)*',s):
            return None
        ok.append(s)
    return ok[0] if len(set(ok))==1 else None


def experiment(rows,edition,kind,offset,sub,omit_july):
    data=defaultdict(list)
    origins=defaultdict(list)
    for r in rows:
        if sub=='no_center' and r['locus']==EXACT:
            continue
        if sub=='no_pisces' and r['month']==3:
            continue
        m=r['month']-offset
        if omit_july and m==7:
            continue
        s=joint(r,edition,kind)
        data[m].append(s or '#'+r['locus'])
        if s:
            origins[s].append(r['locus'])
    return dict(data),dict(origins)


def main():
    assert load(OUT/'02-controles/summary.json')['qualified']
    rows=read()
    save(OUT3/'labels.csv',rows,'locus month clock ZL_line IT_line ZL IT')
    tests=[]
    details=[]
    lengths=[]
    for book,bank in read_ids().items():
        for offset in [0,1]:
            for s in range(3,13):
                m=s-offset
                size=30-int(s==6)
                lengths.append(dict(book=book,offset=offset,month=m,entry_count=size,
                                    cells=len(bank[m]),surplus=len(bank[m])-size))
            for sub in (['all','no_center','no_pisces'] if offset else ['all','no_center']):
                for edition,kind in itertools.product(['joint','ZL','IT'],['literal','joined']):
                    for omit_july in ([0,1] if book=='French' else [0]):
                        data,orig=experiment(rows,edition,kind,offset,sub,omit_july)
                        state,domain,cert=decide(data,bank)
                        params=dict(book=book,offset=offset,panels=sub,skip7=omit_july,
                                      reading=edition,form=kind)
                        total=sum(map(len,data.values()))
                        stable=sum(map(len,orig.values()))
                        needs=by_label(data)
                        bad=sum(not u for u in domain.values())
                        singles=sum(len(u)==1 for u in domain.values())
                        tests.append(dict(**params,labels=total,known=stable,
                                          repeated=len(domain),unreadable=total-stable,
                                          impossible=bad,single=singles,decision=state))
                        for form,alts in sorted(domain.items()):
                            details.append(dict(**params,group=form,
                                where=' '.join(orig[form]),
                                months=' '.join(str(m) for m in sorted(needs[form].elements())),
                                candidates=len(alts),ids=' '.join(map(str,sorted(alts))),
                                example=cert.get(form,'') if cert else ''))
                        if edition=='joint' and kind=='literal' and state!='length':
                            print(book,offset,sub,omit_july,stable,state,bad,
                                  [s for s,v in domain.items() if not v],flush=True)
    fields='book offset panels skip7 reading form'
    save(OUT3/'lengths.csv',lengths,'book offset month entry_count cells surplus')
    save(OUT3/'summary.csv',tests,fields+' labels known repeated unreadable impossible single decision')
    save(OUT3/'domains.csv',details,fields+' group where months candidates ids example')
    print(Counter(r['decision'] for r in tests))


if __name__=='__main__':
    main()
