"""Independent local enumeration, deletion minima, and the change when the blank moves."""
from sources110 import *
from layout import Board,Constraints
from capacities import allocation
DST=OUT/'04-verifications'


def routes(rule,n,pas):
    # Rank of the first label relative to the beginning of its cyclic block.
    for step in pas:
        if len(rule)//math.gcd(len(rule),step)<n:
            continue
        for start in range(len(rule)):
            for orientation in (1,-1):
                for rank in range(n):
                    a=tuple((start+step*((rank+orientation*i)%n))%len(rule) for i in range(n))
                    assert len(set(a))==n
                    yield step,a,''.join(rule[z] for z in a)


def probe_gemini():
    # Loci .7 through .21 form 15 inscriptions and one intervening figure.
    sweep=[]
    jump=[]
    for name,bank in active().items():
        rule=bank[6]
        for size in [16,15]:
            layouts=list(routes(rule,size,[1]))
            for blocked in (range(15) if size==16 else [None]):
                def rank(locus):
                    return locus-7+int(blocked is not None and locus-7>blocked)
                a,b,c,d=map(rank,(9,10,11,18))
                good=[t for _,_,t in layouts if t[b]==t[d]]
                both=[t for t in good if t[a]==t[c]]
                sweep.append(dict(model=name,slots=size,after=blocked+7 if blocked is not None else '',
                           offset=d-b,draws=len(layouts),okaly=len(good),both=len(both),
                           values=''.join(sorted(set(t[b] for t in both)))))
        by=defaultdict(list)
        for step,d,v in routes(rule,16,range(1,30)):
            by[step].append((d,v))
        for step,opts in by.items():
            good=[(d,v) for d,v in opts if v[3]==v[11]]
            both=[(d,v) for d,v in good if v[2]==v[4]]
            ex=both[0][0] if both else ()
            jump.append(dict(model=name,stride=step,layouts=len(opts),okaly=len(good),both=len(both),
                       example=' '.join(str(z+1) for z in ex)))
    save(DST/'gemini.csv',sweep)
    save(DST/'strides.csv',jump)
    for name in active():
        marked=next(v for v in sweep if v['model']==name and v['after']==19)
        slide=[v['after'] for v in sweep if v['model']==name and v['slots']==16 and v['both']]
        no_gap=next(v for v in sweep if v['model']==name and v['slots']==15)
        any_pass=[v['stride'] for v in jump if v['model']==name and v['both']]
        print(name,marked['okaly'],slide,no_gap['both'],any_pass)
        if name!='faces':
            assert not marked['okaly']
        if name not in ['faces','one']:
            assert not any(v['okaly'] for v in sweep if v['model']==name)


def faces(groups,classes):
    # Direct set calculation, not orientation enumeration.
    loc={q:s for s,g in groups.items() for b in g for q in b}
    bank=active()['faces']
    b=Board(groups,bank)
    out=[]
    costs=[]
    proof=[]
    for ed in ['three','two']:
        codes=chosen(classes,ed)
        to_drop=[]
        must=0
        for tag in sorted(set(codes.values())):
            keys=[q for q,k in codes.items() if k==tag]
            v=[bank[loc[q]][::10] for q in keys]
            possible=set.intersection(*(set(u) for u in v))
            # Save *all* minimum sets of removed occurrences of this class.
            removals={tuple(q for q,opts in zip(keys,v) if p not in opts) for p in ASTRA}
            n=min(map(len,removals))
            candidates=sorted(r for r in removals if len(r)==n)
            to_drop.append(candidates)
            must+=n
            out.append(dict(edition=ed,code=tag,loci=' '.join(keys),
                       signs=' '.join(SIGNS[loc[q]] for q in keys),sets=' '.join(v),
                       matches=''.join(sorted(possible)),atleast=n,options=len(candidates)))
            assert bool(possible)==(n==0)
        for variant in itertools.product(*to_drop):
            deleted=sum(variant,())
            assert len(deleted)==must
            trial=keep({q:v for q,v in codes.items() if q not in deleted})
            mem=allocation(b,trial)
            ordered=Constraints(b,trial).find(witness=True)
            if mem is not None and ordered is not None and not any(t['edition']==ed for t in proof):
                keys,arr=ordered
                for q,s in loc.items():
                    proof.append(dict(edition=ed,sign=SIGNS[s],locus=q,code=codes.get(q,''),
                                freed=int(q in deleted),degree=arr[q]+1,planet=bank[s][arr[q]]))
            costs.append(dict(edition=ed,lower=must,removed=' '.join(deleted),
                         free=int(mem is not None),marked=int(ordered is not None)))
        selected=[t for t in costs if t['edition']==ed]
        print(ed,'faces lower',must,'minimum repairs',len(selected),sum(k['free'] for k in selected),
              sum(k['marked'] for k in selected))
        assert any(k['free'] for k in selected)
    save(DST/'face_sets.csv',out)
    save(DST/'face_minima.csv',costs)
    if proof:
        save(DST/'face_witness.csv',proof)
    # The separation of the actual conflict sets must still hold after any
    # common offset and either global direction on the seven-cycle.
    stronger=[]
    for row in out:
        if row['atleast']==0:
            continue
        targets=[NAMES.index(s) for s in row['signs'].split()]
        good=0
        for offset,way,signway in itertools.product(range(7),[1,-1],[1,-1]):
            bags=[{(offset+way*(signway*3*s+j))%7 for j in range(3)} for s in targets]
            good+=bool(set.intersection(*bags))
        assert good==0
        stronger.append(dict(edition=row['edition'],code=row['code'],tested=28,admissible=good))
    save(DST/'phase.csv',stronger)


def full_moves(groups,classes):
    def change(after):
        bank={s:[line.copy() for line in arms] for s,arms in groups.items()}
        v=bank[6][1]
        v.remove(GAP)
        if after:
            v.insert(after-6,GAP)
        else:
            bank[6].append([GAP])
        return bank
    records=[]
    witnesses=[]
    for name,rules in active().items():
        for h in list(range(7,22))+[None]:
            ordered=change(h)
            b=Board(ordered,rules)
            for ed in ['three','two']:
                items=chosen(classes,ed)
                observed=Constraints(b,items).find(witness=True)
                ok=int(observed is not None)
                records.append(dict(table=name,reading=ed,after=h if h else 'separate',accepted=ok))
                if ok:
                    _,arr=observed
                    for s,arms in ordered.items():
                        for line in arms:
                            witnesses.append(dict(table=name,reading=ed,after=h if h else 'separate',sign=SIGNS[s],
                              loci=' '.join(line),degrees=' '.join(str(arr[q]+1) for q in line),
                              planets=''.join(rules[s][arr[q]] for q in line)))
        if name=='one':
            for ed in ['three','two']:
                print(ed,'full', [r['after'] for r in records if r['reading']==ed and r['table']==name and r['accepted']])
    save(DST/'moved.csv',records)
    if witnesses:
        save(DST/'placements.csv',witnesses)


def cancer():
    # Compare in order of transcription .27 through .33.
    # Mercury, Mars, Saturn, Moon/Sun, Sun/Moon, Jupiter, Venus.
    data=[]
    for name,rules in active().items():
        r=rules[7]
        for names in ['HMSLOJV','HMSOLJV']:
            scores=Counter()
            perfect=set()
            for _,d,c in routes(r,7,[1]):
                n=sum(a==b for a,b in zip(names,c))
                scores[n]+=1
                if n==7:
                    perfect.add(d)
            data.append(dict(rule=name,proposal=names,routes=sum(scores.values()),best=max(scores),exact=len(perfect),
                             seven_different=sum(len(set(t))==7 for _,_,t in routes(r,7,[1]))))
    save(DST/'cancer.csv',data)
    print([(w['rule'],w['best'],w['exact']) for w in data])


if __name__=='__main__':
    groups,classes,_=read_blocks()
    probe_gemini()
    faces(groups,classes)
    full_moves(groups,classes)
    cancer()
