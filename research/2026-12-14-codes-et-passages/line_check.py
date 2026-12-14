"""Keep the complete agreement sample intact. The entire source is allowed."""
from motifs import *


def agreements():
    edited={}
    for ed in ('ZL','IT'):
        *lines,info=parse(ed)
        edited[ed]={l.loc:l for l in lines if l.clean}
    return {k:l for k,l in edited['ZL'].items() if k in edited['IT'] and edited['IT'][k].words==l.words}


def format_d(ds):
    return ' '.join(map(str,(0,)+ds))


def textline(p):
    n,eq=p
    return ' '.join(f'{a}={b}' for a,b in eq)


def class_data(lines):
    costs=need(l.words for l in lines)
    shape=Counter(layout(l.words) for l in lines)
    loc=defaultdict(list)
    for l in lines:
        loc[layout(l.words)].append(l.loc)
    volume=sum(len(l.words) for l in lines)
    return costs,shape,loc,volume


def main(work):
    assert load(HERE9/'checks.json')['qualified']
    core=agreements()
    assert len(core)==917
    book=Bank(Path(work))
    prev={(r['cls'],int(r['doc']),int(r['layout'])) for r in table(OUT/'08-courts/coverage.csv')
          if r['strict']=='1' and r['decision'].endswith('open')}
    assert len(prev)==24
    report={}
    fs=[]
    ls=[]
    xs=[]
    totals=[]
    openrows=[]
    for cls in 'AB':
        group=[l for l in core.values() if l.cls==cls]
        costs,shape,loc,volume=class_data(group)
        for w,counts in sorted(costs.items()):
            mapping={l.loc:','.join(str(i) for i,x in enumerate(l.words) if w==x)
                     for l in group if w in l.words}
            for ds,k in sorted(counts.items()):
                fs.append(dict(cls=cls,word=w,positions=format_d(ds),count=k,
                               loci=' '.join(f'{k}/{x}' for k,x in mapping.items())))
        for t,(p,k) in enumerate(sorted(shape.items())):
            ls.append(dict(cls=cls,line_shape=t,length=p[0],equals=textline(p),count=k,
                           loci=' '.join(loc[p])))
        cap=Counter()
        for j,doc in enumerate(book.register):
            for r,seq in enumerate(book.get(j)[1:3],1):
                if not len(seq):
                    continue
                was=int((cls,j,r) in prev)
                row=dict(cls=cls,doc=j,layout=r,previous_open=was,units=len(seq),min_length=volume,
                         type_failures='',shape_failures='',word='',motifs='',minimum='',maximum='',
                         locus='',shape='',examples='',exists='')
                state='open'
                if len(seq)<volume:
                    state='length'
                else:
                    conflicts,failures=prove(seq,costs,shape)
                    row.update(type_failures=len(conflicts),shape_failures=len(failures))
                    if conflicts:
                        _,_,x,motifs,needed,found=conflicts[0]
                        row.update(word=x,motifs=' | '.join(format_d(d)+' * '+str(costs[x][d]) for d in motifs),
                                   minimum=needed,maximum=found)
                        state='word'
                    for _,_,y,md,req,got in conflicts:
                        xs.append(dict(cls=cls,doc=j,layout=r,word=y,
                              motifs=' | '.join(format_d(d)+' * '+str(costs[y][d]) for d in md),
                              minimum=req,maximum=got))
                    if failures:
                        _,p,k,n=failures[0]
                        row.update(locus=loc[p][0],shape=sorted(shape).index(p),examples=k,exists=n)
                        state='both' if conflicts else 'line'
                row.update(state=state)
                totals.append(row)
                if was:
                    openrows.append(row)
                    cap['previous_'+state]+=1
                cap[state]+=1
        report[cls]=dict(lines=len(group),required=volume,forms=len(costs),with_constraints=sum(
                        len(c)>1 for c in costs.values()),shapes=len(shape),decisions=cap,
                        surviving_documents=sorted({r['doc'] for r in totals if r['state']=='open' and r['cls']==cls}))
    assert [len(totals),len(openrows)]==[7950,24]
    for rows,name in [(fs,'demands'),(ls,'shapes'),(xs,'words'),(totals,'all'),(openrows,'remaining')]:
        save(HERE9/(name+'.csv'),rows,' '.join(rows[0]))
    dump(HERE9/'summary.json',report)
    for k,v in report.items():
        print(k,v['decisions'],v['with_constraints'],len(v['surviving_documents']))


if __name__=='__main__':
    main(sys.argv[1])
