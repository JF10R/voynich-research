"""Conditional entropy, mode accuracy and two explicit counterexamples without a key search."""
from collections import Counter,defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from math import log2,fsum
import re,sys,os,json,unicodedata,random,zipfile

HERE=Path(__file__).resolve().parent
PREV=HERE.parent
sys.path.insert(0,str(PREV/"2026-12-14-place-du-mot"))
from cases91 import save,dump,load,raw_data,tokens
from labels import SIGN
SPLIT=json.loads((PREV/"2026-12-12-initiales-masquees/resultats/01-inventaire/split.json").read_text())
DOCS=json.loads((PREV/"2026-12-12-unites-de-lecture/SOURCES.json").read_text())["external"]
ALPHA={"EVA":re.compile(r"[a-z]"),"benches":SIGN,"runs":re.compile(r"c[tkpf]h|[cs]h|i{2,3}|e{2,3}|[a-z]")}
SN=" "
MODES=["space","inside","join"]


@lru_cache(None)
def content(ed):
    texts,meta=raw_data()
    out=[]
    for loc,t in texts[ed].items():
        if t["kind"]!="P0":
            continue
        page=t["page"]
        p=meta[page]
        sheet=p["Q"]+p["B"]
        part="fit" if sheet in SPLIT['fit']else "test"if sheet in SPLIT['test']else "other"
        assert part!="other" or sheet in ("I1","J1"),(loc,sheet)
        words,cuts=tokens(t["raw"],"strict")
        seq=[]
        for i,w in enumerate(words+[""]):
            if not w or i in cuts:
                if seq:
                    out.append((part,page,loc,sheet,p.get("L","?"),p.get("H","?"),tuple(seq)))
                seq=[]
            if w:
                seq.append(w)
    return out


@lru_cache(None)
def ref(name):
    file=dict(English="pg98.txt",Latin="latVUC_vpl.zip",Italian="ita1885_vpl.zip")[name]
    path=Path(os.environ["PLACE_91"])/file
    obj=DOCS[file]
    assert sha256(path.read_bytes()).hexdigest()==obj["sha256"]
    if name=="English":
        text=path.read_text().split("*** START OF THE PROJECT GUTENBERG EBOOK")[1].split("\n",1)[1].split("*** END OF THE PROJECT GUTENBERG EBOOK")[0]
    else:
        with zipfile.ZipFile(path) as z:
            raw=z.read(obj['member'])
            assert sha256(raw).hexdigest()==obj["member_sha256"]
            text=" ".join(l.split(None,2)[2]for l in raw.decode('utf-8-sig').splitlines()if len(l.split(None,2))==3)
    s=unicodedata.normalize("NFD",text.casefold().replace("æ","ae").replace("œ","oe"))
    return re.findall("[a-z]+","".join(x for x in s if not unicodedata.combining(x)))


def fit_to_book(rows,words):
    start=0
    for *items,t in rows:
        n=len(t)
        assert start+n<=len(words)
        yield (*items,tuple(words[start:start+n]))
        start+=n


def split(w,mode):
    if mode=="doubled":
        return tuple(y for x in w for y in (x,x))
    u=tuple(ALPHA[mode].findall(w))
    assert "".join(u)==w
    return u


def parts(words,mode,breaks):
    line=[]
    for w in words:
        if breaks=="inside":
            yield w
            continue
        if line and breaks=="space":
            line.append(SN)
        line.extend(w)
    if line:
        yield tuple(line)


def series(rows,mode,breaks):
    for *_,w in rows:
        yield from parts([split(t,mode)for t in w],mode,breaks)


def pairs(lines):
    return Counter((a,b)for t in lines for a,b in zip(t,t[1:]))


def predict(train,test):
    d=defaultdict(Counter)
    for (a,b),n in train.items():
        d[a][b]+=n
    best={a:min(x,key=lambda k:(-x[k],k)) for a,x in d.items()}
    yes=sum(n for (a,b),n in test.items() if best.get(a)==b)
    return best,yes


def values(edges):
    nx=Counter();ny=Counter()
    for (a,b),n in edges.items():
        nx[a]+=n;ny[b]+=n
    total=sum(nx.values())
    entropy=fsum(n*log2(nx[a]/n) for (a,b),n in edges.items())/total
    single=fsum(n*log2(total/n) for n in ny.values())/total
    joint=fsum(n*log2(total/n)for n in edges.values())/total
    left=fsum(n*log2(total/n)for n in nx.values())/total
    assert abs(joint-left-entropy)<1e-12
    _,yes=predict(edges,edges)
    return dict(pairs=total,inventory=len(nx.keys()|ny.keys()),unigram_next=single,h2=entropy,
                effective=2**entropy,mode_hits=yes,mode_accuracy=yes/total)


def compare(rows,mode,brk):
    def e(which):
        return pairs(series([r for r in rows if r[0]==which],mode,brk))
    fit=e("fit");test=e("test");all_count=fit+test+e("other")
    top,n=predict(fit,test)
    ntest=sum(test.values())
    return dict(segments=len(rows),words=sum(len(q[-1]) for q in rows),**values(all_count),
                test_pairs=ntest,test_hits=n,test_accuracy=n/ntest if ntest else None),all_count,top


def detail(table,top):
    give=[]
    for a in sorted({x for x,y in table}):
        d={b:n for (k,b),n in table.items()if k==a}
        b=min(d,key=lambda k:(-d[k],k))
        n=sum(d.values())
        give.append(dict(current=a.strip() or '_',following=b.strip()or'_',count=d[b],total=n,
                  p=d[b]/n,choices=len(d),entropy=fsum(m*log2(n/m)for m in d.values())/n,
                  chosen_training=top.get(a,"?").strip()or'_'))
    return give


def euler(line,rng):
    links=defaultdict(list)
    for a,b in zip(line,line[1:]):
        links[a].append(b)
    for targets in links.values():
        rng.shuffle(targets)
    path=[line[0]]
    reversed_trail=[]
    while path:
        u=path[-1]
        if links[u]:
            path.append(links[u].pop())
        else:
            reversed_trail.append(path.pop())
    t=tuple(reversed_trail[::-1])
    assert (line[0],line[-1])==(t[0],t[-1]) and len(t)==len(line)
    assert pairs([line])==pairs([t])
    return t


def proof(rows,mode):
    rng=random.Random(9711)
    origin=list(series(rows,mode,"space"))
    mixed=[euler(l,rng)for l in origin]
    assert len(origin)==len(rows)
    words=lambda l:"".join(l).split()
    c=pairs(origin);d=pairs(mixed)
    assert c==d and values(c)==values(d)
    a=[w for line in origin for w in words(line)]
    b=[w for line in mixed for w in words(line)]
    assert len(a)==len(b)
    counts=Counter(a)
    ex=[dict(loc=r[2],before=" ".join(words(x)),after=" ".join(words(y)),opaque_units=".".join(y))
        for r,x,y in zip(rows,origin,mixed)if x!=y and 6<=len(words(x))<=10][:8]
    return dict(segments=len(rows),different_lines=sum(x!=y for x,y in zip(origin,mixed)),
          words=len(a),different_slots=sum(x!=y for x,y in zip(a,b)),
          unseen=sum(w not in counts for w in b),table_equal=c==d,
          h2_before=values(c)['h2'],h2_after=values(d)['h2'],
          sha256_paths=sha256(json.dumps(mixed).encode()).hexdigest(),examples=ex)


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    rows=[];condition=[];proofs={}
    for ed in ('ZL','IT','English','Latin','Italian'):
        manuscript=ed in ('ZL','IT')
        source=content(ed) if manuscript else list(fit_to_book(content("ZL"),ref(ed)))
        samples=dict(all=source)
        if manuscript:
            for i,prefix in ((4,'currier'),(5,'hand')):
                for k in sorted({r[i]for r in source}):
                    samples[prefix+k]=[r for r in source if r[i]==k]
        for block,seq in samples.items():
            for mode in (list(ALPHA)if manuscript else ['EVA','doubled']):
                if block=="all"and manuscript:
                    proofs[ed+'_'+mode]=proof(seq,mode)
                for brk in MODES:
                    counts,mat,top=compare(seq,mode,brk)
                    rows.append(dict(corpus=ed,block=block,units=mode if manuscript or mode=='doubled'else 'letters',
                                     breaks=brk,**counts))
                    if block=='all':
                        condition.extend(dict(corpus=ed,units=mode if manuscript or mode=='doubled'else 'letters',
                                         breaks=brk,**r)for r in detail(mat,top))
                        if brk=='space':
                            print(ed,mode,counts['words'],round(counts['h2'],5),round(counts['test_accuracy'],5),flush=True)
                    if mode=="doubled":
                        for *_,words in seq[:10]:
                            assert all("".join(split(t,mode)[::2])==t for t in words)
    save(out/'entropy.csv',rows)
    save(out/'following.csv',condition)
    dump(out/'pair_witnesses.json',proofs)
    dump(out/'sources.json',{k:DOCS[k]for k in ('pg98.txt','latVUC_vpl.zip','ita1885_vpl.zip')})


if __name__=='__main__':
    run(Path(sys.argv[1]))
