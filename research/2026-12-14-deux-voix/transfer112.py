"""Predeclared transfer of opening signatures to the remaining bifolios."""
from locate112 import *
TO=OUT/'03-transfer'


def select(rows,name,mode):
    by=defaultdict(list)
    for row in rows:
        by[row['page']].append(row)
    census=[]
    keep=[]
    for f,line in by.items():
        for a,b in zip(line[1::2],line[2::2]):
            why=[]
            if a['colour']==b['colour']:
                why.append('same_colour')
            if a[name+'_hand']!=b[name+'_hand'] or not a[name+'_hand'].isdigit():
                why.append('hand')
            first=tuple(a[name+'_words'].split())
            second=tuple(b[name+'_words'].split())
            if min(len(first),len(second))!=4:
                why.append('opening')
            if mode=='starts' and not (int(a[name+'_starts'])==int(b[name+'_starts'])==1):
                why.append('starts')
            if mode=='geometry' and not (int(a['matches'])==int(b['matches'])==1):
                why.append('geometry')
            key=a['locus']+'-'+b['locus']
            order=1 if a['colour']=='R' else -1
            block=int(a['block'])
            assert block==int(b['block']) and int(a['rank'])+1==int(b['rank'])
            census.append(dict(edition=name,analysis=mode,key=key,rank1=a['rank'],rank2=b['rank'],
                          colours=a['colour']+b['colour'],block=block,reason='+'.join(why),keep=int(not why)))
            if not why:
                keep.append(Pair(key,block,first,second,order))
    return keep,census


def main():
    rows=read(DST/'stars.csv')
    scores=[]
    pairs=[]
    positions=[]
    for ed in TEXT:
        for tag in ('all','starts','geometry'):
            name=ed+'_'+tag
            items,sample=select(rows,ed,tag)
            pairs+=sample
            judge=Trial(items)
            r=judge.observed(name,TO)
            scores.append(r)
            # Fixed-order comparator is not trained on the colours.
            # Avoid using evaluate with only one category.
            evidence=(judge.k@judge.means).sum(axis=1)
            orientations=PAIR_FLIPS@(judge.scales*vector([
                (judge.units[:,i]@judge.k@judge.units[:,j]) for i,j in SP]))
            positions.append(dict(sample=name,n=len(items),always_first=r['positive_first']/r['n'],
                 always_second=r['positive_last']/r['n'],predict_rank=(np.sign(evidence)+1).mean()/2,
                 tail=int((orientations>=orientations[-1]).sum()),patterns=64))
    save(TO/'eligibility.csv',pairs)
    save(TO/'classification.csv',scores)
    save(TO/'order.csv',positions)


if __name__=='__main__':
    main()
