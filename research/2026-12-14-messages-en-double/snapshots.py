"""Regenerate the coordinates and confirm both literal three-group matches, without overwriting scans."""
from corpus import *


def run(where):
    photos={1006214:('0054f691ac8fddcac324fba6b385f8ad578cd0f2f9879d5498a325bab0310893','460,695,790,106'),
            1006264:('afad28189500567259ef2041cd1c591644bf6d6c86ac6a39cd1c09503693ad76','1370,1995,838,107')}
    refs=[]
    for oid,(expected,box) in photos.items():
        if where is not None:
            assert sha((Path(where)/f'{oid}.jpg').read_bytes())==expected
        base=f'https://collections.library.yale.edu/iiif/2/{oid}/'
        refs.append(dict(oid=oid,sha256=expected,scan=base+'full/full/0/default.jpg',
                         region=base+box+'/full/0/default.jpg'))
    evidence=OUT/'05-images'
    save(evidence/'sources.csv',refs)
    summaries=[]
    for ed in ('ZL','IT'):
        data,_=windows(ed,'words')
        record=read(OUT/'04-voynich'/(ed+'-words')/'ranked.csv')[0]
        p,q=data[int(record['i'])],data[int(record['j'])]
        first=trace(p.a,q.a)
        assert first['path']=='===' and first['score']==15
        for w,offset in [(p,first['a0']),(q,first['b0'])]:
            assert w.a[offset:offset+3]==['otedy','qokedy','qokedy']
            row=dict(edition=ed,group=w.cls,hand=w.hand,section=w.section,
                     locus=w.places[offset],previous=w.a[offset-1],triple=' '.join(w.a[offset:offset+3]),
                     following=w.a[offset+3])
            summaries.append(row)
    save(evidence/'three.csv',summaries)


if __name__=='__main__':
    run(sys.argv[1] if len(sys.argv)>1 else None)
