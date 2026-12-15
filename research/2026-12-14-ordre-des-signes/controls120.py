"""Known-answer controls. The upper-bound procedure receives no plaintext key."""
from check120 import HOME,OUT,SEED,exact
from constraints120 import Table,MODES
from collections import Counter
from fractions import Fraction
import hashlib,random,sys,json,string

sys.path.insert(0,str(HOME.parent/'2026-12-14-cle-hebraique'))
import hebrew118 as h


def blocks():
    pages={x:h.wlc(x)[x] for x in ['Gen','Exod','Prov']}
    pages['MT']=h.maimonides()
    for name,page in pages.items():
        text=[(ref,h.normal(w,22)) for ref,row in page.items() for w in row]
        for i in range(0,len(text)-1499,1500):
            block=text[i:i+1500]
            words=[w for ref,w in block]
            yield name,i//1500+1,block[0][0],block[-1][0],words


def enc(words,mode,noise,rng):
    freq=Counter(''.join(words))
    assert len(freq)==22
    order=rng.sample(sorted(freq),22)
    glyphs=list(string.ascii_uppercase+string.digits[:4])
    rng.shuffle(glyphs)
    emit={x:[glyphs.pop()] for x in order}
    if noise:
        for x,_ in freq.most_common(6):
            emit[x].append(glyphs.pop())
    mapping={g:x for x,v in emit.items() for g in v}
    assert len(set(mapping.values()))==22
    rank={g:order.index(x) for g,x in mapping.items()}
    ciphertext=[]
    silent=0
    errors=set(rng.sample(range(len(words)),len(words)//100)) if noise else set()
    truth=Counter()
    for j,w in enumerate(words):
        plain=sorted(w,key=order.index)
        if mode=='D' and rng.getrandbits(1):
            plain.reverse()
        if mode!='L':
            s=rng.randrange(len(w))
            plain=plain[s:]+plain[:s]
        out=[rng.choice(emit[x]) for x in plain]
        if noise and rng.random()<.14:
            out.insert(rng.randrange(len(out)+1),rng.choice(glyphs))
            silent+=1
        v=tuple(rank[c] for c in out if c in rank)
        assert exact(v,mode) and Counter(mapping[x] for x in out if x in mapping)==Counter(w)
        if j in errors:
            rng.shuffle(out)
        else:
            truth.update(w)
        ciphertext.append(''.join(out))
    assert len(truth)==22
    if noise:
        assert set(glyphs)<=set(''.join(ciphertext))
    return ciphertext,silent,len(errors),Fraction(max(truth.values()),truth.total())


def fingerprint(words):
    return hashlib.sha256(' '.join(words).encode('utf8')).hexdigest()


def run():
    assert h.load(OUT/'small.json')['passed']
    log=[];roots=[];foils=[]
    rng=random.Random(SEED+1)
    for name,num,a,b,words in blocks():
        plain=Counter(''.join(words))
        roots.append(dict(book=name,block=num,start=a,end=b,letters=len(plain),total=plain.total(),
                          top=round(max(plain.values())/plain.total(),6),sha256=fingerprint(words)))
        if len(plain)!=22:
            continue
        mixed=[''.join(rng.sample(w,len(w))) for w in words]
        foil=Table(mixed)
        actual=Table(words)
        for mode in MODES:
            zero=len(foil.bound(mode,0))
            foils.append(dict(book=name,block=num,mode=mode,raw=len(actual.bound(mode,0)),
                              scrambled=zero,reject=int(zero<22),sha256=fingerprint(mixed)))
            for noise in (False,True):
                cipher,silent,k,share=enc(words,mode,noise,rng)
                table=Table(cipher)
                best=table.bound(mode,k)
                ratio=max(table.clumps(mode,k,[silent])[silent][0],table.star(mode,k,silent)[0])
                projected=table.clumps(mode,k,[silent],12)[silent][0]
                applied=max(projected,table.star(mode,k,silent)[0],
                        ratio if not silent else Fraction(0))
                assert len(best)>=22 and projected<=applied<=ratio<=share
                log.append(dict(book=name,block=num,mode=mode,altered=int(noise),
                                glyphs=len(table.chars),silent=silent,discard=k,real_letters=22,
                                upper=len(best),real_share=round(float(share),6),lower=round(float(ratio),6),applied=round(float(applied),6),
                                sha256=fingerprint(cipher)))
    summary=[]
    for mode in MODES:
        f=[t for t in foils if t['mode']==mode]
        n=len(f)
        rejected=sum(t['reject'] for t in f)
        summary.append(dict(mode=mode,negative=n,rejected=rejected,raw_rejected=sum(t['raw']<22 for t in f),
                        planted=2*n,errors=0,passed=n>0 and rejected>=.95*n))
    gate=dict(passed=all(t['passed'] for t in summary),all_blocks=len(roots),
              below_22=sum(t['letters']<22 for t in roots),highest_frequency=max(t['top'] for t in roots),
              summary=summary)
    h.write(OUT/'blocks.csv',roots)
    h.write(OUT/'planted.csv',log)
    h.write(OUT/'shuffled.csv',foils)
    h.dump(OUT/'gate.json',gate)
    print(gate)


if __name__=='__main__':
    run()
