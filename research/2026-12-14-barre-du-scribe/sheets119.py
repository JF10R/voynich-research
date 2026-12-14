"""Printable local scoring forms. Embed original JPEG streams, scale all at 1.34 pt/px.
The underlying images are not modified. Every crop is a PDF page clipping path.
Usage: VOYNICH_89=<source directory> python3 -B sheets119.py <private output dir> C
"""
from inventory119 import *
def render(folder,stage):
    folder.mkdir(exist_ok=True,parents=True)
    key=[k for k in read(FIRST/'key.csv') if k['stage']==stage]
    pairs={d['num']:d for d in read(FIRST/'pairs.csv')}
    images={d['page']:d for d in read(FIRST/'pages.csv')}
    ref={r['id']:r for r in read(FIRST/'sites.csv') if not r['exclusion']}
    taken=sorted({ref[pairs[k['num']][u]]['photo']for k in key for u in 'AB'})
    objs=[None,None,None,b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>']
    def store(entry):
        objs.append(entry.encode('ascii') if isinstance(entry,str) else entry)
        return len(objs)-1
    def stream(d,b):
        return f'<< {d} /Length {len(b)} >>\nstream\n'.encode()+b+b'\nendstream'
    tags={}
    for i,p in enumerate(taken):
        r=images[p]
        data=a.checked(a.SOURCES/r['file'],r['sha256'])
        tag=store(stream(f"/Type /XObject /Subtype /Image /Width {r['width']} /Height {r['height']} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode",data))
        tags[p]=('Img'+str(i),tag,int(r['width']),int(r['height']))
    leaves=[]
    for batch in 'JKL':
        ks=[r for r in key if r['batch']==batch]
        for block in range(0,len(ks),20):
            page=ks[block:block+20]
            used=set()
            def text(x,y,label,size=12):
                return f'0.08 0.12 0.14 rg BT /F {size} Tf {x} {y} Td ({label}) Tj ET\n'
            g=text(18,812,f'{stage}    {batch}    /    {block+1:02} - {block+len(page):02}',13)
            for n,k in enumerate(page):
                x=12+(n//10)*291
                y=756-(n%10)*76
                g+=f'0.945 0.955 0.96 rg {x} {y-36} 285 71 re f\n'
                g+=text(x+4,y-5,k['index'].zfill(2))
                for col,side in enumerate([k['left'],'B' if k['left']=='A' else 'A']):
                    item=ref[pairs[k['num']][side]]
                    name,tag,w,h=tags[item['photo']]
                    used.add((name,tag))
                    mid=x+89+125*col
                    scale=1.34
                    cx=(int(item['x'])+int(item['right']))/2
                    cy=(int(item['y'])+int(item['bottom']))/2
                    dx=mid-scale*cx
                    dy=y-scale*(h-cy)
                    width=scale*(int(item['width'])+8)
                    height=scale*(int(item['height'])+10)
                    g+=f'q {mid-width/2:.2f} {y-height/2:.2f} {width:.2f} {height:.2f} re W n {w*scale:.2f} 0 0 {h*scale:.2f} {dx:.2f} {dy:.2f} cm /{name} Do Q\n'
            g+=text(18,15,'Beinecke MS 408     /     Yale University Library     /     coordinates after Ryan Allen    -    CC BY 4.0',8)
            content=store(stream('',g.encode()))
            resources=' '.join('/'+name+' '+str(t)+' 0 R' for name,t in sorted(used))
            leaves.append(store('<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F 3 0 R >> /XObject << '+resources+' >> >> /Contents '+str(content)+' 0 R >>'))
    objs[1]=b'<< /Type /Catalog /Pages 2 0 R >>'
    objs[2]=('<< /Type /Pages /Count '+str(len(leaves))+' /Kids ['+' '.join(str(n)+' 0 R' for n in leaves)+'] >>').encode()
    with (folder/(stage+'.pdf')).open('wb') as pdf:
        pdf.write(b'%PDF-1.4\n%\xff\xff\xff\xff\n')
        offsets=[]
        for i,obj in enumerate(objs[1:],1):
            offsets.append(pdf.tell())
            pdf.write(f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n')
        start=pdf.tell()
        pdf.write(f'xref\n0 {len(objs)}\n0000000000 65535 f \n'.encode())
        for pos in offsets:
            pdf.write(f'{pos:010d} 00000 n \n'.encode())
        pdf.write(f'trailer\n<< /Size {len(objs)} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode())
    print(len(leaves),'sheets',len(taken),'scans')


if __name__=='__main__':
    assert sys.argv[2] in ['C','R']
    render(Path(sys.argv[1]),sys.argv[2])
