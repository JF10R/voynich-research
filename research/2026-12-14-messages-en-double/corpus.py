"""Same matching rule, disjoint blocks within consecutive P0 loci only."""
from align import *
sys.path.insert(0,str(HERE.parent/'2026-12-14-codes-et-passages'))
from dispatch import blocks,PROSE,SOURCE
from dataclasses import dataclass

RUNS=re.compile('cth|ckh|cph|cfh|ch|sh|iii|ii|eee|ee|.')


@dataclass
class Window:
    a:list
    b:list
    page:str
    fol:str
    cls:str
    section:str
    hand:str
    bounds:set
    places:list
    slots:int
    unknown:int
    start:int
    run:int

    def info(self,i):
        return dict(idx=i,page=self.page,folio=self.fol,cls=self.cls,section=self.section,hand=self.hand,
               run=self.run,offset=self.start,start=self.places[0],cut=self.places[95],
               second=self.places[128],last=self.places[-1],words=self.slots,missing=self.unknown,
               sha_a=sha(' '.join(self.a).encode()),sha_b=sha(' '.join(self.b).encode()))


def metadata(ed):
    r={}
    if ed=='Timm':
        return r
    page=None
    for i,string in enumerate((SOURCE/PROSE[ed]).read_text(encoding='latin1').splitlines(),1):
        if mo:=re.fullmatch(r'<(f\w+)>\s+<!(.*)>',string):
            page=mo[1]
            info=dict(re.findall(r'\$(\w)=(\w+)',mo[2]))
            hand=info.get('H','?')
        if m:=re.search(r'<@H=(\w|@)>',string):
            hand=m[1] if m[1]!='@' else '?'
        if page is not None:
            r[i]=(page,info.get('I','?'),hand)
    return r


def windows(ed,mode):
    d=metadata(ed)
    areas=[]
    data=[]
    num=0
    for serial,(page,cls,words) in enumerate(blocks(ed,'split')):
        if cls not in ('A','B','T'):
            continue
        entries=[]
        for k,(token,loc,row) in enumerate(words):
            num+=1
            pieces=[token] if mode=='words' else RUNS.findall(token) if token else [None]
            panel,section,hand=d[row] if ed!='Timm' else (page,'T','?')
            assert panel==page
            entries.extend((s or f'[{num}]',loc+'/'+str(j),num,j==len(pieces)-1,section,hand)
                           for j,s in enumerate(pieces))
        N=len(entries)
        areas.append(dict(run=serial,page=page,cls=cls,units=N,blocks=N//224,unused=N%224))
        for start in range(0,N-223,224):
            part=entries[start:start+224]
            units,coord,nums,stops,sections,hands=zip(*part)
            fol=page if ed=='Timm' else re.match(r'f[0-9]+',page)[0]
            ends={j+1 for j,v in enumerate(stops[128:]) if v}
            ends.add(96)
            section=sections[0] if len(set(sections))==1 else '?'
            hand=hands[0] if len(set(hands))==1 else '?'
            data.append(Window(list(units[:96]),list(units[128:]),page,fol,cls,section,hand,ends,list(coord),
                               len(set(nums)),sum(x.startswith('[') for x in units),start,serial))
    return data,areas


def run_one(out,ed,mode):
    windows_list,regions=windows(ed,mode)
    folder=out/(ed+'-'+mode)
    save(folder/'windows.csv',[v.info(i) for i,v in enumerate(windows_list)])
    save(folder/'regions.csv',regions)
    a=[v.a for v in windows_list]
    b=[v.b for v in windows_list]
    forbidden=[v.fol for v in windows_list]
    edges=[v.bounds for v in windows_list]
    # Record the deterministic candidate identities without using any second excerpt.
    init=matrix(coded(a))
    init[np.equal.outer(np.array(forbidden),np.array(forbidden))]=-1
    first=reciprocal(init)[:15]
    save(folder/'first.csv',[dict(i=i,j=j,score=int(init[i,j])) for i,j in first],'i j score')
    seed=1075000+100*(['Timm','ZL','IT'].index(ed)*2+int(mode=='runs'))
    rows,s,t,n=matches(a,b,forbidden,seed,15,60,9999,edges,first)
    assert (s==init).all()
    extra=[]
    for z in rows:
        i,j=z['i'],z['j']
        x,y=windows_list[i],windows_list[j]
        assert x.fol!=y.fol
        local=dict()
        for label in ['cls','hand','section']:
            for pos,target,h in [('a',i,j),('b',j,i)]:
                domain=getattr(windows_list[target],label)
                ref=[k for k,v in enumerate(windows_list) if getattr(v,label)==domain
                     and k!=h and t[target,k]>=0 and domain!='?']
                local[label+'_'+pos+'_n']=len(ref)
                local[label+'_'+pos+'_ge']=sum(int(t[target,k]>=t[target,h]) for k in ref)
        distinct=len({v for v in x.b if v in y.b})
        opposite=[k for k in range(len(t)) if t[i,k]>=0 and k!=j]
        info=dict(page_a=x.page,page_b=y.page,line_a=x.places[128],line_b=y.places[128],
                  a_ge=sum(int(t[i,k]>=t[i,j]) for k in opposite),
                  b_ge=sum(int(t[j,k]>=t[j,i]) for k in range(len(t)) if k!=i and t[j,k]>=0),
                  distinct_shared=distinct)
        extra.append(dict(**z,**info,**local))
    save(folder/'ranked.csv',extra)
    report=dict(windows=len(a),usable=sum(r['blocks']*224 for r in regions),
                total=sum(r['units'] for r in regions),missing=sum(v.unknown for v in windows_list),
                pages=len(set(v.page for v in windows_list)),eligible=int((s>=0).sum())//2,
                initial=n,selected=len(rows),confirmed=sum(r['repeated'] for r in rows),
                spans=sum(r['repeated']*r['full'] for r in rows),accepted=sum(r['keep'] for r in rows))
    dump(folder/'summary.json',report)
    print(ed,mode,report,flush=True)
    return dict(ed=ed,mode=mode,**report)


def main(mode):
    assert mode in ('artificial','real') and load(OUT/'02-milan/summary.json')['qualified']
    if mode=='real':
        assert (OUT/'03-timm/overview.csv').exists()
    dest=OUT/('03-timm' if mode=='artificial' else '04-voynich')
    rows=[run_one(dest,ed,token) for ed in (['Timm'] if mode=='artificial' else ['ZL','IT'])
                                     for token in ('words','runs')]
    save(dest/'overview.csv',rows)


if __name__=='__main__':
    main(sys.argv[1])
