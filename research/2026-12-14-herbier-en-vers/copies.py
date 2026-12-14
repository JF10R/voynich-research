"""Measure transfer from the engraved verse boundaries to physical 1478 lines."""
from verse import *
RESULT=OUT/'02-copie'


def answers():
    assert sha(OLD/'bouts.tsv')=='79be6c81fdbaa99b47187591b4cb1662837a05fe334441e910676e2ed99b680c'
    answer={9:[],10:[133]+list(range(135,161)),11:list(range(161,189)),12:[],
            13:[215]+list(range(217,244)),14:list(range(244,268))+[269,270]}
    for r in read(OLD/'bouts.tsv'):
        answer[{'f3r':9,'f4v':12}[r['folio']]].append(int(r['vers']))
    assert answer[9][-1]==134 and len(answer[9])==27 and len(answer[12])==26
    return answer


def graphs(s):
    return tuple(None if '?' in w else unicodedata.normalize('NFC',w.lower()) for w in s.split())


def physical():
    samples=defaultdict(list)
    for r in read(DIR/'copies.tsv'):
        v=int(r['view'])
        rank=int(r['rank'])
        w=graphs(r['notes'])
        assert len(w)==int(r['groups'])
        samples[v,int(r['block'])].append((rank,w))
    assert sum(len(data) for data in samples.values())==162
    assert sum(len(w) for d in samples.values() for _,w in d)==1022
    for (view,block),rows in samples.items():
        for k in range(len(rows)-SIZE+1):
            excerpt=rows[k:k+SIZE]
            assert excerpt[-1][0]==excerpt[0][0]+SIZE-1
            yield view,excerpt[0][0],tuple(line for _,line in excerpt)


def evaluate():
    ref=Poems()
    # Choose all starts and make word predictions with only opaque strings, no answer file.
    responses=[]
    for v,j,x in physical():
        q=masks(x,SEED+v*100+j)
        for method in ('strict','loose'):
            res,details=inspect(q,ref,method)
            responses.append((v,j,x,res,details))
    gold=answers()
    data=[]
    trials=[]
    for v,j,x,res,details in responses:
        expected=gold[v][j-1:j-1+SIZE]
        assert len(expected)==SIZE and len({ref.title[i] for i in expected})==1
        first=expected[0]
        success=res['chosen']==first
        faithful=int(expected==list(range(first,first+SIZE)))
        data.append(dict(view=v,line=j,true_start=first,locate=int(success),contiguous=faithful,
                      **res,identified=int(success and res['accepted'])))
        for det in details:
            i=HEAD+det['line']-1
            u=det['slot']-1
            trials.append(dict(view=v,start_line=j,physical_line=j+i,observed=x[i][u],
               aligned_verse=expected[i],proposed_verse=res['chosen']+i,mode=res['mode'],**det))
    save(RESULT/'cases.csv',data)
    if trials:
        save(RESULT/'claims.csv',trials)
    def summarize(v,mode):
        rows=[r for r in data if r['mode']==mode and (v=='all' or r['view']==v)]
        return dict(view=v,mode=mode,n=len(rows),contiguous=sum(x['contiguous'] for x in rows),
            unique=sum(bool(x['chosen']) for x in rows),correct_starts=sum(x['locate'] for x in rows),
            accepted=sum(x['accepted'] for x in rows),recovered=sum(x['identified'] for x in rows),
            accepted_views=len({x['view'] for x in rows if x['identified']}),
            accepted_new_views=len({x['view'] for x in rows if x['identified'] and x['view'] not in (9,12)}))
    summary=[summarize(v,m) for m in ('strict','loose') for v in [*range(9,15),'all']]
    save(RESULT/'summary.csv',summary)
    overall=summary[-1]
    passed=(2*overall['correct_starts']>=overall['n'] and overall['recovered']>=3
         and overall['accepted']==overall['recovered'] and overall['accepted_views']>=2
         and overall['accepted_new_views']>=1)
    print(overall,'passes numerical gate',passed)
    dump(RESULT/'gate.json',dict(numerical=passed,manual_check_needed=passed,
                available_queries=overall['n']))


if __name__=='__main__':
    evaluate()
