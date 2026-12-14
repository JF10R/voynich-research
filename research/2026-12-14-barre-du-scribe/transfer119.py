"""Paired comparisons and limits on applying the reading to other faces."""
from stroke119 import *
from statistics import median


def stats(name,items):
    picked=[r for r in items if r['visual']!='?']
    spread=dict()
    for label in ['centre','left','right','body']:
        tally=Counter(r[label] for r in items)
        score=sum(r[label] for r in items)
        spread[label+'_wins']=tally[1.]
        spread[label+'_ties']=tally[.5]
        spread[label+'_score']=round(score/len(items),6) if items else ''
    return dict(subset=name,pairs=len(items),sheets=len({r['sheet']for r in items}),
            decisions=len(picked),A=sum(r['visual']=='A' for r in picked),
            B=sum(r['visual']=='B' for r in picked),
            median=round(median(r['delta_centre']for r in items),6)if items else '',**spread)


def execute():
    assert json.loads((SECOND/'gate.json').read_text())['passed']
    pairs=join('R')
    groups={}
    summary=[]
    pieces=[]
    def divide(rows,key,subset):
        bins=defaultdict(list)
        for r in rows:
            bins[key(r)].append(r)
        cuts=[]
        for bucket,vals in sorted(bins.items()):
            cuts.append(stats(subset+':'+bucket,vals))
        pieces.extend(cuts)
        return cuts
    def add(description,rows):
        result=stats(description,rows)
        groups[description]=result
        summary.append(result)
    for ci in ['source','transfer','foil']:
        rows=[r for r in pairs if r['test']==ci]
        add(ci,rows)
        if ci=='source':
            add('source_auto',[r for r in rows if r['manual']=='0'])
            add('source_unanimous',[r for r in rows if r['J']==r['K']==r['L']!='?'])
            cuts=divide(rows,lambda r:r['A'].split('.w')[0],'source_line')
            by_line=sum(r['centre_score']for r in cuts)/len(cuts)
        else:
            add(ci+'_line',[r for r in rows if r['line']=='1'])
            cuts=divide(rows,lambda r:r['sheet'],ci+'_sheet')
            if ci=='transfer':
                count=sum(r['centre_score']>.5 for r in cuts)
                ns=len(cuts)
                divide(rows,lambda r:r['a'],'transfer_form')
                divide(rows,lambda r:r['b'],'transfer_partner')
                divide(rows,lambda r:r['page'],'transfer_page')
    p,q,t=[groups[c] for c in ('source','transfer','foil')]
    direction=all(v['A']>v['B'] for v in [p,q])
    advantage=q['centre_score']-max(t['centre_score'],1-t['centre_score'])
    ok=(p['centre_score']>=.75 and q['centre_score']>=.75 and direction and q['pairs']>=20
        and ns>=10 and count>.75*ns and advantage>=.15)
    out=dict(passed=ok,visual_both=direction,source_equal_weight_lines=round(by_line,6),sheets=ns,
             favorable=count,advantage=round(advantage,6),agreement_R=agreement(pairs))
    write(THIRD/'summary.csv',summary)
    write(THIRD/'strata.csv',pieces)
    dump(THIRD/'gate.json',out)
    for row in summary:
        print(*[row[k]for k in ('subset','pairs','centre_wins','centre_ties','centre_score','A','B')])
    print(out)


if __name__=='__main__':
    execute()
