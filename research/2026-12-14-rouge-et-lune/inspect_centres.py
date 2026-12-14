"""Frozen centre colours on page-specific AI readings. No image exported."""
from pixels import *
STAGE=OUT/'03-centres'


def annotations():
    old=centres()
    all_={k:(*v[:-1],'R' if v[-1] else 'C',i) for i in 'ac' for k,v in old[i].items()}
    for r in read(HERE/'lectures_d_i.csv'):
        key=int(r['image']),int(r['rank'])
        assert key not in all_ and r['centre'] in ('R','C','?')
        all_[key]=(int(r['x']),int(r['y']),r['centre'],r['reader'])
    assert len(all_)==324
    return all_


def measured():
    all_=annotations()
    groups,_=editions()
    checks=[]
    summary=[]
    for f,src in sources().items():
        path=Path(os.environ['YALE'])/(src['oid']+'.jpg')
        assert sha(path)==src['sha256']
        im=cv2.imread(str(path),cv2.IMREAD_COLOR|cv2.IMREAD_IGNORE_ORIENTATION)
        assert im.shape[:2]==(int(src['height']),int(src['width']))
        reader=[(j,*v) for (oid,j),v in all_.items() if oid==int(src['oid'])]
        reader.sort()
        assert [j for j,*_ in reader]==list(range(1,len(reader)+1))
        assert all(a[2]<b[2] for a,b in zip(reader,reader[1:]))
        for j,x,y,tag,k in reader:
            roi=im[y-5:y+6,x-5:x+6]
            assert roi.shape==(11,11,3)
            b,g,r=map(int,np.median(roi,axis=(0,1)))
            colour='R' if r-g>=38 and r-b>=30 and g<122 else 'C'
            # ZL mentions f106r's small star as a companion on the same line.
            # It lacks a comment for f107v.45. Do not shift the other ranks.
            index=j-(f=='f106r' and j>=4)
            missing=(f=='f106r' and j==3) or (f=='f107v' and j==15)
            if missing:
                idx=note=code=comp=source=''
            else:
                idx=index
                info=groups[f][idx-1]
                note=info['category']+(' dotted' if info['dot'] else '')
                code='R' if info['category'].startswith('D') or info['dot'] else 'C'
                comp=int(code==tag)
                source=info['next']
            checks.append(dict(page=f,oid=src['oid'],rank=j,reader=k,subset='fit' if k in 'ac' else 'check',
                   x=x,y=y,visual=tag,median_R=r,median_G=g,median_B=b,pixels=colour,
                   same='' if tag=='?' else int(tag==colour),zl_rank=idx,zl_next=source,zl=note,
                   dark_or_dotted=code,agrees=comp))
        p=[c for c in checks if c['page']==f]
        assert sum(c['zl_rank']!='' for c in p)==len(groups[f])
        summary.append(dict(page=f,subset=p[0]['subset'],marks=len(p),red=sum(x['visual']=='R' for x in p),
                       uncertain=sum(x['visual']=='?' for x in p),pixel_red=sum(x['pixels']=='R' for x in p),
                       mismatch=sum(x['same']==0 for x in p),zl=sum(x['zl_rank']!='' for x in p),
                       zl_diff=sum(x['agrees']==0 for x in p)))
    return checks,summary


def report():
    checks,summary=measured()
    save(STAGE/'centres.csv',checks)
    save(STAGE/'pages.csv',summary)
    for grade in ('fit','check'):
        p=[x for x in checks if x['subset']==grade]
        print(grade,len(p),Counter((x['visual'],x['pixels']) for x in p),
              Counter((x['visual'],x['dark_or_dotted']) for x in p))
    for x in checks:
        if x['same']!=1 or x['agrees']!=1:
            print(x['page'],x['rank'],x['visual'],x['pixels'],x['median_R'],x['median_G'],x['median_B'],x['zl'])


if __name__=='__main__':
    report()
