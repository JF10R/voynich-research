"""Audit 104. Independent locus parser and matcher. Check every eligible letter start."""
from common import *
import subprocess
from functools import lru_cache


def parse_source(ed,pol):
    locs={}
    if ed=='Timm':
        f=ROOT/'voynich_phase6/data/timm_generated_text.txt'
        for n,s in enumerate(f.read_text().splitlines(),1):
            if not s.startswith('#') and s.strip():
                for i,w in enumerate(s.split(),1):
                    locs[f'{n}.{i}']=w
        return locs
    filename='ZL3b-n.txt' if ed=='ZL' else 'IT2a-n.txt'
    for s in (SOURCE/filename).read_text('latin1').splitlines():
        if not s.startswith('<f'):
            continue
        tag,_,text=s[1:].partition('>')
        if not tag.endswith('P0') or tag.endswith('!P0'):
            continue
        text=text.strip()
        code=tag.split(',')[0]
        parts=[]
        for z in re.findall(r'<[^>]*>|\[[^]]*\]|\{[^}]*\}|.',text):
            if z in ('<->','<~>'):
                parts.append('.')
            elif z[0]=='<':
                assert z[1] in '@!%$',z
            elif z==',':
                if pol=='split':
                    parts.append('.')
            elif z[0] in '[{':
                parts.append('?')
            else:
                parts.append(z)
        for i,w in enumerate(''.join(parts).split('.'),1):
            assert w!=''
            locs[f'{code}:{i}']=w if w.isascii() and w.isalpha() and w.islower() else None
    return locs


@lru_cache(None)
def material(ed,pol):
    pairs=parse_source(ed,pol)
    return list(pairs),list(pairs.values()),{w:i for i,w in enumerate(pairs)}


def restore(r):
    positions,forms,idx=material(r['edition'],r['policy'])
    beg=idx[r['first']]
    step=1 if r['direction']=='direct' else -1
    k=[beg+step*i for i in range(96)]
    assert min(k)>=0 and positions[k[-1]]==r['last'] and positions[k[63]]==r['last_fit']
    tokens=[forms[i] for i in k]
    ids=[None]+list(dict.fromkeys(w for w in tokens if w))
    assert digest(bytes(ids.index(w) for w in tokens))==r['signature']
    return tokens, [positions[i] for i in k]


def links(tokens):
    return [(tokens.index(w),i) for i,w in enumerate(tokens) if w and tokens.index(w)<i]


def audit_search(work):
    from calibrate104 import instances
    from engine import Bank
    bank=Bank(work)
    data=[]
    # New reader takes the saved calibration designs, not their labels, to
    # ensure even a non-unique true position is present in the second scan.
    testcases,_,_=instances(bank,random.Random(rng_seed+1),0)
    for r,(_,tok) in zip(table(OUT/'02-tests/calibration.csv')[:120],testcases,strict=True):
        assert digest(bytes(tok))==r['ciphertext_sha256']
        data.append((r,tok,[str(i) for i in range(96)]))
    for group in ['03-timm','04-manuscrit']:
        data.extend((r,*restore(r)) for r in table(OUT/group/'predictions.csv'))
    hits=defaultdict(list)
    count=0
    with (work/'independent.queries').open('w') as f:
        for j,(r,t,_) in enumerate(data):
            pairs=links(t[:64])
            types=len(set(x for x,y in pairs))
            eligible=len(pairs)>=8 and types>=4
            assert (len(pairs),types,int(eligible))==tuple(int(r[k]) for k in ['edges','types','passed_fit'])
            if eligible:
                print(j,*itertools.chain.from_iterable(pairs),-1,file=f)
                count+=1
    with (work/'one-per-line.txt').open('wb') as f:
        for j,r in enumerate(bank.register):
            text=bank.get(j)[0].tobytes()
            assert digest(text)==r['sha256'] and b'\n' not in text
            f.write(text+b'\n')
    subprocess.run([work/'reread',work/'independent.queries',work/'one-per-line.txt',work/'verified.log'],check=True)
    for s in (work/'verified.log').read_text().splitlines():
        query,doc,num=map(int,s.split())
        hits[query].append((doc,num))
    return data,bank,hits,count


def check(work):
    data,bank,hits,count=audit_search(work)
    output=[]
    proof=[]
    stats=defaultdict(Counter)
    for j,(r,t,labels) in enumerate(data):
        group=r.get('edition','control')
        tally=stats[group]
        tally['windows']+=1
        if not int(r['passed_fit']):
            assert not hits[j] and r['status']=='low_information'
            continue
        close=hits[j]
        assert len(close)==len(set(close))==int(r['matches'])
        tally['eligible']+=1
        if r.get('kind')=='positive':
            assert (int(r['origin']),int(r['source_position'])) in close
        if len(close)!=1:
            assert r['status']==('no_match' if not close else 'ambiguous')
        for doc,num in close:
            text=bank.get(doc)[0][num:num+96].tobytes().decode('ascii')
            assert len(text)==96
            failed=[(x,y) for x,y in links(t) if text[x]!=text[y]]
            assert not any(y<64 for x,y in failed)
            pred=[(x,y) for x,y in links(t) if x<64<=y]
            good=sum(text[x]==text[y] for x,y in pred)
            types=len(set(x for x,y in pred))
            assert (len(pred),types)==(int(r['predictable']),int(r['forms']))
            conflict=int(any(text[x+64]!=text[y+64] for x,y in links(t[64:])))
            tally['starts']+=1
            if not failed:
                tally['compatible_96']+=1
                tally['compatible_96_qualified_predictions']+=int(len(pred)>=6 and types>=3)
            if len(close)==1:
                assert (doc,num,good,conflict)==tuple(int(r[k]) for k in ['ref','offset','correct','new_conflicts'])
                why=('few' if len(pred)<6 or types<3 else 'wrong' if len(pred)!=good else
                     'conflict' if failed else 'success')
                assert r['status']==why
                if why in ('wrong','conflict','success'):
                    tally['unique_scored']+=1
                    tally['predicted']+=len(pred)
                    tally['right']+=good
                    if group!='control':
                        for x,y in pred:
                            proof.append(dict(dataset=group,id=r['id'],origin=labels[x],test=labels[y],
                                 group=t[x],ref=doc,position=num+y,forecast=text[x],actual=text[y],
                                 correct=int(text[x]==text[y])))
            a,b=failed[0] if failed else (None,None)
            output.append(dict(dataset=group,id=r['id'],status=r['status'],ref=doc,offset=num,
                          predictable=len(pred),types=types,right=good,failed=len(failed),
                          first_origin=labels[a] if failed else '',first_failure=labels[b] if failed else '',
                          expected=text[a] if failed else '',actual=text[b] if failed else ''))
    out=OUT/'06-relecture'
    save(out/'all.csv',output,'dataset id status ref offset predictable types right failed first_origin first_failure expected actual')
    save(out/'predicted.csv',proof,'dataset id origin test group ref position forecast actual correct')
    info=dict(requests=count,checked=len(data),tallies=dict(stats))
    dump(out/'checked.json',info)
    print(info,flush=True)


if __name__=='__main__':
    check(Path(sys.argv[1]))
