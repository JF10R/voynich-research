"""Separate purely local certificates from held-out continuation. No internet."""
from cycle import HERE,ROOT,RESULT,save,dump,sha,singletons,discovery,oneline
from collections import defaultdict,Counter
from dataclasses import dataclass
from itertools import groupby
from math import ceil
import re,json

TARGET=RESULT/'02-lignes'
SPLIT=HERE.parent/'2026-12-12-initiales-masquees/resultats/01-inventaire/split.json'
PART=json.loads(SPLIT.read_text(encoding='utf8'))
DATA=ROOT/'voynich_20261028/data'
ED={'ZL':'ZL3b-n.txt','IT':'IT2a-n.txt'}
CODES=('runs','words','benches','EVA')
BENCH='cth|ckh|cph|cfh|ch|sh'
TOKENS={'runs':BENCH+'|iii|ii|eee|ee|.','benches':BENCH+'|.','EVA':'.'}
RECORD=re.compile(r'<(f\w+)\.(\d+)(\w*),(.)(P0)>\s*(.*)')
FIELDS=re.compile(r'\$(\w)=(\w+)')
NORMAL=re.compile('[a-z]+(?:[.][a-z]+)*')
PAIR={'runs':[('ch','sh'),('k','t')],'words':[('chedy','shedy')],
      'benches':[('ch','sh'),('k','t')],'EVA':[('k','t')]}


@dataclass(frozen=True)
class Record:
    tag:str
    page:str
    folio:str
    sheet:str
    part:str
    hand:str
    cls:str
    loc:str
    num:int
    suffix:str
    begin:bool
    end:bool
    clean:bool
    words:tuple
    line:int
    index:int

    def code(self,name):
        if name=='words':
            return self.words
        return tuple(s for w in self.words for s in re.findall(TOKENS[name],w))


def pieces(text):
    # Never bridge a gap by deleting its contents. An internal free comment
    # invalidates the entire dot-delimited word, as does an uncertain space.
    text=re.sub('<![^>]*>','?',text)
    text=re.sub(r'\[[^\]]*\]','?',text)
    for span in re.split('<[~-]>',text):
        words=[]
        for x in span.split('.')+['']:
            if re.fullmatch('[a-z]+',x):
                words.append(x)
            elif words:
                yield tuple(words)
                words=[]


def parse(name):
    path=DATA/ED[name]
    assert sha(path.read_bytes())==PART['sources'][path.name]
    page=fields=None
    locs=set()
    audit=Counter()
    for i,line in enumerate(path.read_text(encoding='latin1').splitlines(),1):
        if (h:=re.fullmatch(r'<(f\w+)>\s+<!(.*)>',line)):
            page=h[1]
            fields=dict(FIELDS.findall(h[2]))
            hand=fields.get('H','?')
            continue
        if not line.startswith('<f') or '.' not in line.split('>',1)[0]:
            continue
        if (tag:=re.search(r'<@H=(\w|@)>',line)):
            hand=tag[1] if tag[1]!='@' else '?'
        if not (m:=RECORD.fullmatch(line)):
            continue
        audit['all_P0']+=1
        cls=fields.get('L','?')
        if cls not in ('A','B'):
            continue
        assert m[1]==page
        folio=re.match('f[0-9]+',page)[0]
        sheet=fields['Q']+fields['B']
        assert sheet==PART['folio_to_sheet'][folio]
        part='fit' if sheet in PART['fit'] else 'test'
        assert sheet in PART[part]
        audit['A_B_P0']+=1
        loc=page+'.'+m[2]+m[3]
        assert loc not in locs
        locs.add(loc)
        text=m[6].strip()
        begin='<%>' in text or m[4] in ('@','*')
        end='<$>' in text
        # IVTFF 2.0 has no interlinear !/% padding. Reject either if present.
        plain=re.sub(r'^<%>|<\$>$|<@\w=[\w@]+>','',text)
        full=bool(NORMAL.fullmatch(plain))
        audit['simple']+=int(full)
        for k,words in enumerate(pieces(plain),1):
            audit['segments']+=1
            audit['words']+=len(words)
            yield Record(loc+'#'+str(k),page,folio,sheet,part,hand,cls,loc,
                         int(m[2]),m[3],begin,end,full,words,i,k)
    yield dict(audit)


def corpus():
    by={}
    summary={}
    simple={}
    for ed in ED:
        *records,audit=parse(ed)
        by[ed]=records
        summary[ed]=audit
        simple[ed]={r.loc:r for r in records if r.clean}
        assert len(simple[ed])==audit['simple']
    joint=[]
    core=[]
    for loc,r in simple['ZL'].items():
        q=simple['IT'].get(loc)
        if q is None or r.words!=q.words:
            continue
        assert (r.sheet,r.cls,r.page)==(q.sheet,q.cls,q.page)
        hand=q.hand if q.hand==r.hand and q.hand.isdecimal() else '?'
        rec=Record(**{**vars(r),'hand':hand})
        joint.append(rec)
        core.append(dict(tag=r.tag,ZL=r.line,IT=q.line,group=r.cls,hand=hand,
                         sheet=r.sheet,split=r.part,words=len(r.words)))
    save(TARGET/'concordance.csv',core,'tag ZL IT group hand sheet split words')
    summary['same']=dict(lines=len(joint),words=sum(len(r.words) for r in joint),
                         pages=len(set(r.page for r in joint)),sheets=len(set(r.sheet for r in joint)))
    dump(TARGET/'coverage.json',summary)
    dump(TARGET/'inputs.json',{p.name:sha(p.read_bytes()) for p in
                                [DATA/f for f in ED.values()]+[SPLIT]})
    by['same']=joint
    return by


def runs(records,level,group,part):
    last=None
    out=[]
    for r in records:
        if not r.clean or r.cls!=group or r.part!=part:
            last=None
            continue
        if (last is None or r.page!=last.page or r.num!=last.num+1 or r.suffix or last.suffix
                or r.begin or last.end):
            out.append((r.page,[]))
        out[-1][1].append(r.code(level))
        last=r
    return out


def discover(by):
    audit_rows=[]
    choices=[]
    for ed in ED:
        for code in CODES:
            for group in ('A','B'):
                fit,test=(runs(by[ed],code,group,h) for h in ('fit','test'))
                proposals,stats=discovery(fit)
                checks,verif=discovery(test,sorted(proposals),detail=True)
                meta=dict(edition=ed,code=code,group=group)
                for a,b in sorted(proposals):
                    pair=(a,b)
                    for part,rr in [('fit',proposals),('test',checks)]:
                        choices.append(dict(**meta,a=a,b=b,part=part,**rr[pair]))
                for part,rows,data in [('fit',fit,stats),('test',test,verif)]:
                    info=dict(**meta,part=part,lines=sum(len(x) for _,x in rows),
                              joins=sum(len(x)-1 for _,x in rows),
                              panels=len({p for p,x in rows if len(x)>1}))
                    info.update({k:data.get(k,0) for k in 'tested rare break within boundaries pass'.split()})
                    audit_rows.append(info)
    save(TARGET/'selection.csv',audit_rows,
         'edition code group part lines joins panels tested rare break within boundaries pass')
    save(TARGET/'forecasts.csv',choices,
         'edition code group a b part status na nb inside jumps ab ba panels defects wrong_jumps')
    return sum(d['pass'] for d in audit_rows if d['part']=='test')


def logical(by):
    sums=[]
    certs=[]
    details=[]
    costs=[]
    repeated=[]
    for ed,records in by.items():
        for code in CODES:
            seqs={r.tag:r.code(code) for r in records}
            assert len(records)==len(seqs)
            for key in ('page','hand','cls','sheet'):
                if key=='sheet' and ed!='same':
                    continue
                blocks=defaultdict(list)
                for r in records:
                    label=getattr(r,key)
                    if key=='hand' and not label.isdecimal():
                        continue
                    blocks[label].append((r.tag,seqs[r.tag]))
                verified=Counter()
                vocab=Counter()
                for domain,rows in sorted(blocks.items()):
                    meta=dict(edition=ed,code=code,key=key,domain=domain)
                    cert=(ed=='same')
                    forced,counts,proof,stars=singletons(rows,cert)
                    for row in proof:
                        certs.append(dict(**meta,**row))
                    total=sum(counts.values())
                    amount=sum(counts[x] for x in forced)
                    verified.update(sorted(forced))
                    vocab.update(sorted(counts.keys()))
                    details.append(dict(**meta,segments=len(rows),types=len(counts),
                                        repeated=len(stars),forced=len(forced),positions=total,
                                        excluded=amount))
                    if key=='cls':
                        for a,b in PAIR[code]:
                            d=[oneline(s,a,b) for _,s in rows]
                            costs.append(dict(**meta,a=a,b=b,na=counts[a],nb=counts[b],
                                            broken=sum(1 for v in d if v),
                                            defects=sum(d),minimum_edits=ceil(sum(d)/2),
                                            example=next((tag for (tag,_),v in zip(rows,d) if v),'')))
                if key=='sheet':
                    repeated.extend(dict(code=code,unit=u,seen=vocab[u],forced=n)
                                    for u,n in sorted(verified.items()))
                acc=[r for r in details if (r['edition'],r['code'],r['key'])==(ed,code,key)]
                summary={c:sum(r[c] for r in acc) for c in
                         'segments types repeated forced positions excluded'.split()}
                sums.append(dict(edition=ed,code=code,key=key,domains=len(blocks),**summary))
    cols='segments types repeated forced positions excluded'
    save(TARGET/'totals.csv',sums,'edition code key domains '+cols)
    save(TARGET/'domains.csv',details,'edition code key domain '+cols)
    save(TARGET/'witnesses.csv',certs,'edition code key domain unit count first left right failures')
    save(TARGET/'sheets.csv',repeated,'code unit seen forced')
    save(TARGET/'pairs.csv',costs,'edition code key domain a b na nb broken defects minimum_edits example')


def main():
    checks=json.loads((RESULT/'01-temoins/controls.json').read_text())
    assert checks['letter']['accepted'] and not checks['word']['accepted']
    by=corpus()
    survivors=discover(by)
    print('Individual pair survivors, both editions combined',survivors,flush=True)
    logical(by)


if __name__=='__main__':
    main()
