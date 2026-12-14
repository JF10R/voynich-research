"""Read ten word-annotation entries from a pinned CFRAMUZ ZIP range.
No page text, paths from headers or individual word transcriptions are exported."""
from collections import defaultdict
from pathlib import Path
from hashlib import sha256
import re
import struct
import sys
import zlib
import numpy as np

from cases91 import save,dump
from stats91 import Design

EXPECTED="cab5a2abd06e666ccd79029da014785630e2b9547e8d1f7409f299a9448c8933"


def parse(fragment):
    raw=fragment.read_bytes()
    assert len(raw)==53937 and sha256(raw).hexdigest()==EXPECTED
    pos=0
    docs={}
    while pos<len(raw):
        tag,version,flags,meth,clock,date,crc,n,size,length,extra=struct.unpack_from("<4sHHHHHIIIHH",raw,pos)
        assert tag==b"PK\x03\x04" and flags==0 and meth==8 and 0<n<=size<50000
        pos+=30
        name=raw[pos:pos+length].decode()
        assert re.fullmatch(r"Ramuz_transcriptions/la_mort_du_grand_favre/GT_with_transcription/IS5337_2_005_00[0-9]{3}\.png\.txt",name)
        page=int(name.split("_")[-1].split(".")[0])
        pos+=length+extra
        data=zlib.decompress(raw[pos:pos+n],-15)
        pos+=n
        assert len(data)==size and zlib.crc32(data)==crc
        rows=defaultdict(list)
        for line in data.decode("utf8").splitlines()[1:]:
            if not line.strip():
                continue
            m=re.fullmatch(r"ID: (\d+) x: (\d+) y: (\d+) w: (\d+) h: (\d+) wn: (\d+) ln: (\d+) c: ?(.*)",line)
            if m is None:
                raise ValueError((page,"unexpected format"))
            i,x,y,w,h,order,row=map(int,m.groups()[:7])
            rows[row].append((order,x,x+w,w,any(c.isalpha() for c in m[8])))
        assert page not in docs
        docs[page]={k:sorted(a) for k,a in rows.items()}
    assert set(docs)==set(range(417,427)) and pos==len(raw)
    return docs


def run(fragment,out):
    documents=parse(fragment)
    obs=[]
    groups=lines=0
    for page,body in sorted(documents.items()):
        starts=[]
        words=[]
        ends={}
        for j,a in sorted(body.items()):
            assert a[0][0]==1 and all(r[0]<s[0] and r[1]<s[1] for r,s in zip(a,a[1:]))
            starts.append(a[0][1])
            words.extend(x[3] for x in a)
            ends[j]=max(x[2] for x in a)
        groups+=len(words)
        lines+=len(body)
        med=float(np.median(words))
        start=float(np.median(starts))
        span=float(np.median([ends[j]-a[0][1] for j,a in body.items()]))
        good={j:ends[j] for j,a in body.items() if len(a)>=5 and ends[j]-a[0][1]>=.70*span}
        for j,e in sorted(good.items()):
            b=body.get(j+1,[])
            if len(b)<5 or not b[0][4] or b[0][1]>start+med:
                continue
            margins=[v for k,v in good.items() if k!=j]
            assert len(margins)>2
            edge=round(float(np.quantile(margins,.9)),3)
            obs.append(dict(page=page,sheet=page,line=j,D=round(edge-e,3),H=b[0][3],V=b[1][3],
                            margin=edge,observed_end=e))
    assert (groups,lines)==(2895,246)
    design=Design(obs)
    test=design.measured(seed=917855)
    good=(test["H"]>0 and test["difference"]>0 and test["p_H"]<=.05 and test["p_difference"]<=.05)
    data=dict(source="CFRAMUZ 2017, la_mort_du_grand_favre",range="927735961-927789897",
              sha256=EXPECTED,groups=groups,lines=lines,pages=len(documents),test=test,accepted=good)
    out.mkdir(parents=True,exist_ok=False)
    save(out/"lines.csv",obs)
    dump(out/"report.json",data)
    print(data)


if __name__=="__main__":
    run(Path(sys.argv[1]),Path(sys.argv[2]))
