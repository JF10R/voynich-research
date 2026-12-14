"""Study 103 | Run the same solver on all fixed radial pairs and observed readings."""
from rose import HERE,ROOT,RESULT,score,local,shuffled,save,dump,hashlib,json,re,product
import sys
from pathlib import Path
REF={
    'carre.jpg':('https://api.digitale-sammlungen.de/iiif/image/v2/bsb00105698_00222/pct:6,7,64,62/1250,/0/default.jpg',
                 'ab3483c57a878152ba20631cf35d991a0d4be93985f6a7c0730395eff9a9a3c5'),
    'roue.jpg':('https://api.digitale-sammlungen.de/iiif/image/v2/bsb00065180_00005/pct:22,30,39,30/full/0/default.jpg',
                '9d26fb793d9bb13d49bd9827ec7e432209629fc47c7f6af1cb040e1d85d22778'),
    'gloses.jpg':('https://archive.org/download/diealthochdeuts03stei/page/n623_w1350.jpg',
                  '98f4d391ef014b8979e4571b50ee837be93db05012715dd3d3065acbedb95f31'),
    'yale.jpg':('https://collections.library.yale.edu/iiif/2/1006197/3400,528,2300,2330/1350,/0/default.jpg',
                '6e9521ac319bf78c400e36c6107104ff854a9d365b8830cdfa75cb0fd5e73892')}
PAIRS=((9,10),(12,13),(15,16),(18,7))
RAYS=tuple(k for p in PAIRS for k in p)


def read(inventory,metadata):
    for file in ('ZL3b-n.txt','IT2a-n.txt'):
        source=ROOT/'voynich_20261028/data'/file
        metadata[file]=dict(sha256=hashlib.sha256(source.read_bytes()).hexdigest())
        for n,line in enumerate(source.read_text(encoding='latin1').splitlines(),1):
            if not (m:=re.fullmatch(r'<f68v2\.(\d+),@Ro>\s+(.+)',line)):
                continue
            k=int(m[1])
            if k not in RAYS:
                continue
            # Stop if any uncertain, compound or exceptional markup appears.
            # Both actual editions have only simple words at these eight loci.
            raw=m[2].strip()
            assert re.fullmatch(r'[a-z]+(?:\.[a-z]+)*',raw)
            assert (file[:2],k) not in inventory
            inventory[file[:2],k]=dict(edition=file[:2],n=n,locus=k,text=raw,
                                        full=raw.replace('.',''),first=raw.split('.')[0],
                                        last=raw.split('.')[-1])
    assert len(inventory)==16


def main():
    ctrl=json.loads((RESULT/'01-munich/control.json').read_text())
    assert ctrl['qualified']
    out=RESULT/'02-yale'
    metadata={}
    for name,(url,sha) in REF.items():
        if len(sys.argv)>1:
            assert hashlib.sha256((Path(sys.argv[1])/name).read_bytes()).hexdigest()==sha
        metadata[name]=dict(url=url,sha256=sha)
    pool={}
    read(pool,metadata)
    dump(out/'sources.json',metadata)
    save(out/'rays.csv',pool.values(),'edition n locus text full first last')
    tests=[]
    local_rows=[]
    answers=[]
    for mode in ('full','first','last'):
        for ed in ('ZL','IT','union'):
            source=('ZL','IT') if ed=='union' else (ed,)
            values=[sorted({pool[e,k][mode] for e in source}) for k in RAYS]
            pairs_by_q=[]
            for i,(u,v) in enumerate(PAIRS):
                choices=list(product(values[2*i],values[2*i+1]))
                pairs_by_q.append(choices)
                for (s,t) in choices:
                    local_rows.append(dict(mode=mode,ed=ed,q=i+1,one=u,two=v,x=s,y=t,**local((s,t))))
            for j,sequence in enumerate(product(*pairs_by_q),1):
                for order,flips in [('direct',(False,)),('either',(False,True))]:
                    counts,held=score(sequence,flips)
                    meta=dict(mode=mode,ed=ed,version=j,order=order)
                    tests.append(dict(**meta,strings=' '.join(x+'/'+y for x,y in sequence),
                                      **counts,orders_0_to_4='/'.join(map(str,shuffled(sequence,flips)))))
                    answers.extend(dict(**meta,**t) for t in held)
    save(out/'local.csv',local_rows,'mode ed q one two x y size_a size_b bag_gap swaps')
    save(out/'hidden.csv',answers,'mode ed version order omit guesses forecast hit')
    save(out/'cycles.csv',tests,'mode ed version order strings complete three unique hits orders_0_to_4')
    print('max local swaps',max(t['swaps'] for t in local_rows),
          'max related triples',max(t['three'] for t in tests),
          'max hidden quadrant hits',max(t['hits'] for t in tests))
    for mode in ('full','first','last'):
        print(mode,'minimum multiset discrepancies by quadrant',
              [min(r['bag_gap'] for r in local_rows if r['mode']==mode and r['q']==i)
               for i in range(1,5)])


if __name__=='__main__':
    main()
