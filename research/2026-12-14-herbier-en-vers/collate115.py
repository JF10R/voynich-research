"""Optional collation of four diagnostic pairs. No use in selecting starts."""
from verse import *
import os

PINS={
  'ZL3b':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
  'IT2a':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
  'GC2a':'b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f',
  'FG2a':'a1460a05ff610a406e62b4095a8f8e88c04653c1ef4aa5ad6428ddb1ac01fe06',
  'CD2a':'edc18e6de699c50d575925d4f469685ccbbe22c9755b9b8a3b002f83253cbde5'}
JOBS=(('f84v.28',2,4,446),('f81r.7',2,5,1940),('f81r.18',2,4,296),('f81r.15',2,3,293))


def run():
    ref=Poems()
    evidence=[]
    for ed,pin in PINS.items():
        home=ROOT/'voynich_20261028/data' if ed[:2] in ('ZL','IT') else Path(os.environ['PLACE_91'])
        f=home/(ed+'-n.txt')
        assert sha(f)==pin
        records={}
        for n,line in enumerate(f.read_text(encoding='latin1').splitlines(),1):
            if m:=re.fullmatch(r'<(f\w+\.\d+),.P0>\s*(.*)',line):
                records[m[1]]=n,m[2].replace('<$>','').split('.')
        for r,p,q,j in JOBS:
            k=j+3 if j==293 else j
            t='f81r.18' if j==293 else r
            n,x=records[r]
            h,y=records[t]
            first,second=ref.words[j],ref.words[k]
            assert len(x)==len(first) and len(y)==len(second)
            assert first[p-1]!=second[q-1] and first[-p]!=second[-q]
            same=x[p-1]==y[q-1]
            assert same==(ed!='GC2a' or j!=296)
            evidence.append(dict(edition=ed,locus1=r,file1=n,slot1=p,one=x[p-1],locus2=t,file2=h,slot2=q,
                        two=y[q-1],same=int(same),verse1=j,verse2=k,direct1=first[p-1],direct2=second[q-1],
                        reverse1=first[-p],reverse2=second[-q]))
    save(OUT/'06-collation/pairs.csv',evidence)


if __name__=='__main__':
    run()
