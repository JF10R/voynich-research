"""Report other editions, physical locators and the perimeter of the S classification."""
from lines96 import *
from cases91 import register
import witnesses
WINDOWS=(
    ("f113r.32","145,1810,2180,464"), ("f18r.9","200,880,1040,432"), ("f1v.5","445,2154,2050,546"),
    ("f55v.3","1690,461,775,250"), ("f104v.1","1260,93,775,247"),
    ("f58v.28","847,1908,831,243"), ("f87v.3","684,532,830,220"),
    ("f46r.4","85,403,2264,410"), ("f46r.5","85,403,2264,410"),
    ("f104r.22","155,1525,2355,288"), ("f104r.36","168,2340,2350,310"),
)
def refs():
    pics=register()[0]
    for loc,region in WINDOWS:
        p=pics[loc.split('.')[0]]
        x,y,w,h=map(int,region.split(','))
        assert x+w<=p["width"] and y+h<=p["height"]
        url=p['url']
        yield dict(loc=loc,oid=url.split('/')[-5],region=region,
                  url=url.replace("/full/full/",f"/{region}/full/"),sha256=p['sha256'])


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    os.environ["VOYNICH_REFS"]=os.environ["VOYNICH_MORE"]=str(ROOT)
    witnesses.GAPS=tuple(row[0]for row in WINDOWS)+("f24r.1","f49r.2","f30r.4")
    witnesses.MORE=()
    save(out/'scans.csv',list(refs()))
    save(out/'other.csv',list(witnesses.raw_lines()))
    q20=[]
    for style in ('strict','separate','join'):
        for ed in ED:
            t=list(bridges(vm(ed,style)).values())
            q=[r for r in t if r['sheet_s'].startswith('T')]
            st=study(q)
            q20.append(dict(style=style,ed=ed,**{k:st[k] for k in ('n','hits','expected','p','max_hits')}))
    save(out/'q20.csv',q20)


if __name__=="__main__":
    run(Path(sys.argv[1]))
