"""Post-selection image and alternate transcription receipts for f76v.32 and .41."""
from pathlib import Path
from cycle import HERE,ROOT,RESULT,sha,dump,save
import sys,csv,re
ext,scans=map(Path,sys.argv[1:])
out=RESULT/'03-f76v'
with (HERE.parent/'2026-12-14-alphabet-de-ligne/SOURCES.csv').open(encoding='utf8') as fh:
    inputs={r['path']:r for r in csv.DictReader(fh)}
records=[]
refs={}
for edition in ['ZL3b','IT2a','CD2a','FG2a','GC2a']:
    name=edition+'-n.txt'
    src=(ROOT/'voynich_20261028/data' if edition[:2] in ['ZL','IT'] else ext)/name
    if name in inputs:
        assert sha(src.read_bytes())==inputs[name]['sha256']
        refs[name]=inputs[name]
    mids=[]
    sides=set()
    for locus,i in [('32',3),('41',2)]:
        [(n,row)]=[(n,x) for n,x in enumerate(src.read_text(encoding='latin1').splitlines(),1)
                   if x.startswith('<f76v.'+locus+',')]
        triplet=row.split('>')[1].strip().split('.')[i:i+3]
        left,middle,right=triplet
        sides.update((left,right))
        mids.append(middle)
        records.append(dict(file=name,line=n,locus='f76v.'+locus,first=i+1,left=left,
                            middle=middle,right=right))
    assert len(sides)==1 and mids[0]!=mids[1]
for j,box,digest in [(32,'820,2390,1520,240','9ed0f2b621e4b0c840a158ff264adc54e18931d635431775b2f53c86aae2e1d4'),
                     (41,'920,2935,1175,240','0885dca9bed7811284bb5f9ccd5738a4e8f7b75e001eae18305b89105d20fb4a')]:
    name='ligne%d.jpg'%j
    assert sha((scans/name).read_bytes())==digest
    refs[name]=dict(sha256=digest,url='https://collections.library.yale.edu/iiif/2/1006211/'+box+'/full/0/default.jpg')
save(out/'readings.csv',records,'file line locus first left middle right')
dump(out/'sources.json',refs)
