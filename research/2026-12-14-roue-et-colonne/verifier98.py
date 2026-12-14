"""Contre-calcul de l'étude 98, sans import des programmes de l'étude.

Exécution dans l'étude ou avec son dossier en argument
    PLACE_91=/chemin/vers/sources python3 -B verifier98.py [dossier_etude] [--z3]

Le contrôle de base utilise seulement la bibliothèque standard. --z3 ajoute
une preuve indépendante en arithmétique entière, par z3 -in. Aucun fichier
n'est créé. Le programme valide les calculs sur les transcriptions, pas les
lectures d'encre. Le jeu privé deck98, s'il est conservé, est aussi vérifié.
"""
import argparse
from ast import literal_eval
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import combinations, permutations, product, islice
import json
import os
from pathlib import Path
from random import Random
import re
import subprocess

N = 17
PINS = (4, 11)
TARGET = (9, 16)
DIGEST = {
    'ZL3b-n.txt': 'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
    'IT2a-n.txt': '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
    'GC2a-n.txt': 'b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f',
    'FG2a-n.txt': 'a1460a05ff610a406e62b4095a8f8e88c04653c1ef4aa5ad6428ddb1ac01fe06',
    'f57v_prstence.tsv': '088b918df8a0a8dd312e17e47ab0fc564da99734042d6eb13bf8487f9fce3220',
    'f66r_sloupce.tsv': '7f3ddea70b856be882484eaebda2922d218065988f04a7509efa3c7db32f6074',
    '1006187.jpg': '2bf46dbeaaaab4a97075f46f503582da0eef2b352eb92277d7a3b6db1a3a0b8c',
}


def read_json(path):
    return json.loads(path.read_text(encoding='utf8'))


def rows(path):
    with path.open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t' if path.suffix == '.tsv' else ','))


def check_hash(path, expected=None):
    data = path.read_bytes()
    assert sha256(data).hexdigest() == (expected or DIGEST[path.name]), path.name
    return data


def load_inputs(study, place):
    data = study.parents[1]/'voynich_20261028/data'
    parts = {}
    for name in ('ZL3b-n.txt', 'IT2a-n.txt', 'GC2a-n.txt', 'FG2a-n.txt'):
        ed = name[:2]
        raw = check_hash((data if ed in ('ZL', 'IT') else place)/name)
        lines = {}
        for line in raw.decode('latin1').splitlines():
            tag, _, text = line.partition('>')
            locus = tag[1:].split(',')[0]
            text = re.sub(r'<![^>]*>', '', text).strip()
            if locus == 'f57v.3' and ed == 'ZL':
                ring = text.split('.')
                assert len(ring) == 4*N
            if re.fullmatch(r'f66r\.\d+', locus):
                j = int(locus.split('.')[1])
                if 1 <= j <= 49:
                    assert j not in lines
                    lines[j] = text
        parts[ed] = [lines[i] for i in range(1, 16 if ed == 'FG' else 50)]
    return parts, [ring[j:j+N] for j in range(0, 4*N, N)]


def layouts(c):
    assert len(c) == 34
    return {'pairs': list(zip(c[::2], c[1::2])),
            'rotated_pairs': list(zip(c[1::2], c[2::2]+c[:1])),
            'halves': list(zip(c[:N], c[N:]))}


def word_cases(parts):
    for left, right in product('rs', 'rn'):
        yield 'ZL_'+left+right, [s.replace('[r:s]', left).replace('[r:n]', right)
                                 for s in parts['ZL'][:15]]
    for ed in ('IT', 'GC', 'FG'):
        yield ed, parts[ed][:15]


def pair_cases(parts):
    for ed in ('ZL','IT','GC'):
        c = [s if s != '?' else f'unknown-{j}' for j,s in enumerate(parts[ed][15:])]
        for k, v in enumerate(layouts(c).values()):
            yield ed+'_'+str(k), v


def limits(forms, pos):
    # Pour i < j, -cap_i <= (j-i)d <= cap_j. Comparer toutes les paires.
    caps = [10**len(s)-1 for s in forms]
    spans = [(caps[i], caps[j], pos[j]-pos[i]) for i,j in combinations(range(len(forms)),2)]
    low = max(-(a//gap) for a,_,gap in spans)
    high = min(b//gap for _,b,gap in spans)
    # Aux queues égales, écarts multiples de 10^longueur. Les différences
    # de rang avec la première occurrence suffisent pour chaque queue.
    first = {}
    conditions = set()
    for s, i in zip(forms, pos):
        for length in range(1,len(s)+1):
            key = tuple(s[-length:])
            old = first.setdefault(key, i)
            if old != i:
                conditions.add((i-old, 10**length))
    # Chercher le premier entier satisfaisant toutes les congruences.
    # Leur intersection est un sous-groupe additif des entiers.
    upper = max((m for _,m in conditions), default=1)
    by = next(d for d in range(1,upper+1) if all(d*g % m == 0 for g,m in conditions))
    return low, high, by


def fits(forms, positions, start, step):
    key = {}
    for s, p in zip(forms, positions):
        val = start+(p-positions[0])*step
        if not 0 <= val < 10**len(s):
            return False
        for symbol in reversed(s):
            val, digit = divmod(val, 10)
            if key.setdefault(symbol,digit) != digit:
                return False
    return True


def enumerate_shortest(forms, pos, bound=None):
    # Le programme d'origine propage des résidus. Ici, chaque valeur entière
    # possible du mot le plus court détermine toute la suite à pas fixé.
    lo, hi, by = bound or limits(forms, pos)
    index = min(range(len(pos)), key=lambda j:len(forms[j]))
    distance = pos[index]-pos[0]
    for d in range(lo, hi+1):
        if not d or d % by:
            continue
        for n in range(10**len(forms[index])):
            a = n-distance*d
            if fits(forms, pos, a, d):
                yield a,d


def check_smt(cases):
    # Vérification directe sans aucune borne de pas, aucun calcul de suffixe
    # ni hypothèse sur les positions absentes, et sans contrainte AllDifferent.
    code = ['(set-logic QF_LIA)']
    expected = []
    for label, forms, pos, possible in cases:
        keys = {s:'x'+str(j) for j,s in enumerate(sorted({u for w in forms for u in w}))}
        code.extend(['(push 1)', '(declare-const d Int)', '(assert (not (= d 0)))',
                     '(declare-const a Int)'])
        for s in keys.values():
            code += [f'(declare-const {s} Int)', f'(assert (and (<= 0 {s}) (<= {s} 9)))']
        for w,i in zip(forms,pos):
            value = '0'
            for x in w:
                value = f'(+ (* 10 {value}) {keys[x]})'
            code.append(f'(assert (= {value} (+ a (* {i-pos[0]} d))))')
        code.extend(['(check-sat)', '(pop 1)'])
        expected.append('sat' if possible else 'unsat')
    q = subprocess.run(['z3','-in'],input='\n'.join(code)+'\n',text=True,capture_output=True,check=True)
    assert not q.stderr and len(q.stdout.splitlines()) == len(expected)
    for (name,*_), truth, got in zip(cases,expected,q.stdout.splitlines()):
        assert truth == got, (name,truth,got)
    return dict(Counter(expected))


def audit_numbers(study, data, use_z3):
    folder = study/'resultats/serie'
    stats = Counter()
    smt = []
    for fname, cases in (('words.csv',word_cases(data)),('pairs.csv',pair_cases(data))):
        saved = rows(folder/fname)
        by_case = {(r['input'],int(r['reversed_digits'])):r for r in saved}
        assert len(saved) == len(by_case)
        for name, forms in cases:
            for rev in range(2):
                x = [s[::-1] for s in forms] if rev else forms
                n = len(x)
                key = (name,rev)
                r = by_case.pop(key)
                seq = list(range(n))
                bound = limits(x, seq)
                assert tuple(int(r[a]) for a in ('min_step','max_step','necessary_multiple')) == bound
                sol = list(enumerate_shortest(x, seq, bound))
                assert n == int(r['entries']) and len(sol) == int(r['n_solutions'])
                assert sol[:3] == literal_eval(r['first_solutions']) == []
                assert bound[2] > max(-bound[0],bound[1])
                stats[fname]+=1
                smt.append((key,x,seq,False))
                if fname == 'pairs.csv':
                    continue
                for tag, span, absent in (('gaps',n+2,2), ('drop',n,1)):
                    plans = survivors = 0
                    for omit in combinations(range(span),absent):
                        pos = [i for i in range(span) if i not in omit]
                        y = x if tag=='gaps' else [x[i] for i in pos]
                        b = limits(y,pos)
                        plans+=1
                        if b[2] <= max(-b[0],b[1]):
                            survivors+=1
                            assert not list(enumerate_shortest(y,pos,b)), (key,tag,omit)
                            smt.append(((key,tag,omit),y,pos,False))
                    stats[tag]+=plans
                    stats[tag+'_open']+=survivors
                    assert literal_eval(r[tag+'_yielding_solutions']) == []
                    if tag=='gaps':
                        assert plans==int(r['plans']) and survivors==int(r['pass_bounds'])
        assert not by_case
    assert stats == {'words.csv':14,'pairs.csv':18,'gaps':1904,'gaps_open':45,'drop':210,'drop_open':10}
    controls = read_json(folder/'controls.json')
    rnd = Random(984536)
    historic = rows(study.parent/'2026-11-18-nombres-et-reperes/marge/positions-f49v.tsv')
    examples = {'Plimpton_254_f2r':list(range(19,1,-1)), 'Plimpton_254_f2v':list(range(16,1,-1)),
                'f49v_marginal_digits':[int(t['chiffre_arabe_visible']) for t in historic if t['chiffre_arabe_visible']]}
    for name, truth in examples.items():
        code = rnd.sample(list('abcdefghij'),10)
        labels = [''.join(code[int(c)] for c in str(t)) for t in truth]
        r = controls[name]
        assert truth==r['actual'] and labels==r['labels']
        pos = list(range(len(truth)))
        sol = list(enumerate_shortest(labels,pos))
        assert [list(v) for v in sol]==r['solutions']
        assert (truth[0],truth[1]-truth[0]) in sol
        smt.append((name,labels,pos,True))
        if len(truth)>6:
            n = len(truth)-3
            predicted = [[a+i*d for i in range(n,n+3)] for a,d in enumerate_shortest(labels[:n],pos[:n])]
            assert len(predicted)==r['n_prefix'] and predicted==r['next_three']==[truth[-3:]]
            bad = labels[:-1]+labels[-2:-1]
            assert r['duplicate_last_two_rejected'] and not list(enumerate_shortest(bad,pos))
            smt.append((name+'_duplicate',bad,pos,False))
    unique = 0
    for k in range(200):
        a = rnd.randint(0,730)
        d = rnd.choice([1,2,3,4,5,7,9,11,13,15])
        pos = sorted(rnd.sample(range(17),15))
        signs = rnd.sample(list('abcdefghijklmnopqrst'),20)
        truth = [a+j*d for j in pos]
        words = [''.join(signs[int(c)+(10*rnd.randrange(2) if k%3==0 else 0)]
                         for c in str(t).zfill(1 if k%2 else 3)) for t in truth]
        if k%4<2:
            pos,words,truth,d = [16-j for j in reversed(pos)],words[::-1],truth[::-1],-d
        assert fits(words,pos,truth[0],d)
        sols = list(islice(enumerate_shortest(words,pos),2))
        assert sols and (len(sols)>1 or sols[0]==(truth[0],d))
        unique += len(sols)==1
    for _ in range(80):
        x = [''.join(rnd.choices('abcdef',k=rnd.randint(1,2))) for _ in range(rnd.randint(3,11))]
        pos = sorted(rnd.sample(range(17),len(x)))
        # Balayage indépendant de tous les départs et pas dans [-99,99].
        possible = {(a,d) for a in range(10**len(x[0])) for d in range(-99,100)
                    if d and fits(x,pos,a,d)}
        assert set(enumerate_shortest(x,pos))==possible
    assert controls['synthetic']==dict(containing_truth=200,unique=unique,brute_comparisons=80)
    stats['synthetic_unique']=unique
    return dict(stats), (check_smt(smt) if use_z3 else None)


def walks():
    # Sur le corps F17 la marche est entièrement déterminée par les images
    # distinctes des rangs 5 et 12. L'inverse de 12-5 vaut 5 modulo 17.
    result = {}
    for u,v in permutations(range(N),2):
        step = 5*(v-u)%N
        path = tuple((u+(j-4)*step)%N for j in range(N))
        assert path[4]==u and path[11]==v and len(set(path))==N
        result[path[0]+1,step]=path
    assert len(result)==272 and result[6,1][4:12:7]==TARGET
    return dict(sorted(result.items()))


def subseq_length(order, column):
    # Longueur de la sous-suite croissante de positions de la colonne.
    # Les positions d'une même lettre sont parcourues en ordre décroissant
    # pour ne jamais utiliser deux fois la même occurrence de la roue.
    positions = defaultdict(list)
    for j in reversed(range(len(column))):
        positions[column[j]].append(j)
    tops=[]
    for x in order:
        for j in positions[x]:
            k=bisect_left(tops,j)
            if k==len(tops):
                tops.append(j)
            else:
                tops[k]=j
    return len(tops)


def matches(order, c):
    candidates = {'odd': c[::2], 'even': c[1::2], 'first': c[:N], 'last': c[N:]}
    hit = {mode:[i for i,(a,b) in enumerate(zip(order,part),1) if a==b]
           for mode,part in candidates.items()}
    hit['either'] = sorted(set(hit['odd']+hit['even']))
    return hit


def check_transfer(w, c, saved, mapping):
    absent={s:w.count(s)-c.count(s) for s in set(w) if w.count(s)>c.count(s)}
    assert saved['missing']==absent and saved['unordered_ceiling']==N-sum(absent.values())
    hist=defaultdict(Counter)
    pin, = [p for p in mapping.values() if (p[4],p[11])==TARGET]
    hit = matches([w[i] for i in pin],c)
    assert saved['fixed']==dict(stations=[i+1 for i in pin],
        odd=hit['odd'],even=hit['even'],either=hit['either'],
        odd_except_pins=[i for i in hit['odd'] if i not in (5,12)])
    for path in mapping.values():
        order = [w[j] for j in path]
        for mode, witness in matches(order,c).items():
            hist[mode][len(witness)]+=1
        hist['subsequence'][subseq_length(order,c)]+=1
    assert set(saved['maximum'])==set(hist)
    for mode, tally in hist.items():
        record=saved['maximum'][mode]
        best=max(tally)
        assert sum(tally.values())==272 and best==record['score'] and tally[best]==record['ties']
        found=[w[j] for j in mapping[record['start'],record['step']]]
        assert found==record['order']
        witness=record['witness']
        assert len(witness)==best
        if mode=='subsequence':
            a=b=0
            for i,j in witness:
                assert a<i<=N and b<j<=2*N and found[i-1]==c[j-1]
                a,b=i,j
        else:
            assert witness==matches(found,c)[mode]


def equalities(seq):
    index=defaultdict(list)
    for i,v in enumerate(seq,1):
        index[v].append(i)
    return {q for positions in index.values() for q in combinations(positions,2)}


def code_test(w, pairs, layout, anchor, mapping):
    ij=layouts(list(range(34)))[layout]
    j,k = [next(i for i,row in enumerate(ij) if mark in row) for mark in anchor]
    repeated=equalities(pairs)
    valid=[]
    pinned=[]
    histogram=Counter()
    for (start,step),path in mapping.items():
        # L'existence d'un code injectif équivaut à la coïncidence de toutes
        # les classes d'égalité, même si une classe compte plus de deux rangs.
        expected=equalities([w[i] for i in path])
        conflicts=expected ^ repeated
        histogram[str(len(conflicts))]+=1
        record=dict(first_station=start,step=step,pins_sent_to=[path[j]+1,path[k]+1])
        if not conflicts:
            valid.append(record)
        if (path[j],path[k])==TARGET:
            pinned.append(dict(**record,equality_errors=[list(t) for t in sorted(conflicts)]))
    assert len(pinned)==1 and sum(histogram.values())==272
    return dict(type=layout,pair_repeats=sorted(map(list,repeated)),
                wheel_repeats=sorted(map(list,equalities(w))),
                n_valid_maps=len(valid),n_distinct_pairs=len(set(pairs)),first_maps=valid[:3],
                n_maps_with_pins=int(not pinned[0]['equality_errors']),
                pinned=pinned,error_histogram=dict(histogram))


def audit_walks(study, parts, quarters):
    folder=study/'resultats'
    mapping=walks()
    normal={'p':'f','e':'c','I':'c','[d:j]':'d','@169;v':'@169;'}
    def pooled(seq):
        return [normal.get(t,t) for t in seq]
    w=pooled(quarters[0])
    alt=w[:11]+['s']+w[12:]
    c=parts['ZL'][15:]
    it=[t if t!='?' else f'u{i}' for i,t in enumerate(parts['IT'][15:])]
    col=pooled(c)
    versions={f'literal_Q{i}':(v,c) for i,v in enumerate(quarters,1)}
    versions['pooled']=w,col
    versions['s_in_12']=alt,col
    versions['more_permissive']=alt,['@172;' if t=='@195;' else t for t in col]
    results=read_json(folder/'transfer.json')
    assert set(versions)==set(results)
    for name,(wheel,column) in versions.items():
        check_transfer(wheel,column,results[name],mapping)
    fixed=results['pooled']['fixed']
    records=rows(folder/'positions.csv')
    assert len(records)==17
    for j,r in enumerate(records):
        i=mapping[6,1][j]
        assert r==dict(pair=str(j+1),station=str(i+1),wheel=w[i],odd_locus=f'f66r.{16+2*j}',
                   odd=c[2*j],even=c[2*j+1],pin=str(int(j in PINS)),hit_odd=str(int(col[2*j]==w[i])),
                   hit_either=str(int(w[i] in col[2*j:2*j+2])))
    saved=read_json(folder/'pairs.json')
    models={'ZL_r':(w,c,22),'ZL_s':(alt,c,22),
            'alternative_second_mark':(w,c,26),
            'IT_column_literal_uncertainties_distinct':(w,it,22)}
    assert set(saved)==set(models)
    for name,(src,dst,second) in models.items():
        calculated=[code_test(src,pairs,key,(8,second),mapping) for key,pairs in layouts(dst).items()]
        assert calculated==saved[name],name
    ctrl=read_json(folder/'controls.json')
    checks=[]
    for i,j in permutations(range(4),2):
        q,r=quarters[i],quarters[j]
        checks.append(dict(source=i+1,target=j+1,literal=sum(a==b for a,b in zip(q,r)),
                           pooled=sum(a==b for a,b in zip(pooled(q),pooled(r)))))
    assert checks==ctrl['real_quarters'] and all(t['pooled']==N and t['literal']>=13 for t in checks)
    rnd=Random(980139)
    truth=[w[j] for j in mapping[6,1]]
    injected=[s for x in truth for s in (x,rnd.choice(w))]
    unseen=[i for i in matches(truth,injected)['odd'] if i not in (5,12)]
    assert unseen==ctrl['injected_unseen_positions'] and len(unseen)==15 and subseq_length(truth,injected)==N
    for j in (0,8,13,14):
        injected[2*j:2*j+2]=reversed(injected[2*j:2*j+2])
    assert len(matches(truth,injected)['either'])==ctrl['reversed_inside_four_pairs']==N
    # Un renommage injectif ne dessine aucune collision supplémentaire.
    coded=[(i,0) for i in (w.index(t) for t in truth)]
    assert code_test(w,coded,'pairs',(8,22),mapping)==ctrl['positive_pairs']
    distinct=list(range(N))
    assert code_test(distinct,[(i,0) for i in distinct],'pairs',(8,22),mapping)==ctrl['no_collisions']
    pair_counts=Counter(tuple(sorted((p.index(3),p.index(11)))) for p in mapping.values())
    assert len(pair_counts)==136 and {str(k):v for k,v in Counter(pair_counts.values()).items()}==ctrl['one_collision_maps']
    return w,dict(walks=len(mapping),transfer_versions=len(results),comparison_modes=6,
                  code_layouts=sum(len(v) for v in saved.values()),unseen_hits=len(fixed['odd_except_pins']),
                  ceilings={name:r['unordered_ceiling'] for name,r in results.items()},
                  longest={name:r['maximum']['subsequence']['score'] for name,r in results.items()})


def blind_key(j):
    rnd=Random(981733+j)
    labels='ABCDEFGHIJKLMNOPQ'
    stations=list(range(1,18))
    rnd.shuffle(stations)
    mapping=dict(zip(labels,stations))
    targets=[]
    for n in stations:
        copies=list(range(1,5))
        rnd.shuffle(copies)
        targets.append(f'R{copies[-1]}.{n:02d}')
    targets.extend(f'C{i:02d}' for i in range(1,35))
    rnd.shuffle(targets)
    mapping.update({f'{k:02d}':t for k,t in enumerate(targets,1)})
    return mapping


def audit_readers(study,place,parts,w,deck=None):
    file=study/'resultats/lectures'
    scores=read_json(file/'scores.json')
    truth_ids=[1,2,5,6,7,10,12,14,17,18,19,24,25,26,30,31,34]
    truth_values='y o y d o x d y y o d x t o t o d'.split()
    assert [parts['ZL'][14+i] for i in truth_ids]==truth_values
    assert all(w.count(s)==1 for s in truth_values)
    truth={f'C{i:02d}':w.index(s)+1 for i,s in zip(truth_ids,truth_values)}
    rare={'C09':10,'C23':17,'C27':17}
    saved=rows(file/'positions.csv')
    assert len(saved)==102
    ledger={(int(r['reader']),r['id']):r for r in saved}
    summary={}
    if deck is None:
        deck=place/'deck98'
    else:
        assert deck.is_dir(), deck
    scanned=0
    for name in ('1006187.jpg','f57v_prstence.tsv','f66r_sloupce.tsv'):
        p=place/name
        if p.exists():
            check_hash(p)
            if p.suffix=='.tsv':
                subset=[r for r in rows(p) if r.get('prstenec')=='2' or r.get('druh')=='znak']
                assert [int(t['poradi']) for t in subset]==list(range(1,69 if '57v' in name else 35))
    for j in (1,2):
        key=blind_key(j)
        assert key==read_json(file/f'key{j}.json')
        votes=rows(study/f'lectures/avis{j}.csv')
        assert [r['id'] for r in votes]==[f'{n:02d}' for n in range(1,52)]
        score=scores[str(j)]
        if deck.is_dir():
            assert read_json(deck/f'key{j}.json')==key
            if (deck/f'avis{j}.csv').exists():
                assert votes==rows(deck/f'avis{j}.csv')
            labels={f'{kind}{j}{i}.png' for kind in ('bank','target') for i in (1,2,3)}
            assert set(score['image_sha256'])==labels
            for name in labels:
                check_hash(deck/name,score['image_sha256'][name])
                scanned+=1
        votes_by_target={}
        hits=Counter()
        wheel_ok={}
        for v in votes:
            ident=v['id']
            t=key[ident]
            first=key[v['first']]
            second='' if v['second']=='-' else key[v['second']]
            assert first!=second and v['note'].strip() and None not in v
            fit=int(v['fit'])
            assert fit in (0,1,2)
            votes_by_target[t]=(first,second,fit)
            if t.startswith('R'):
                expected=int(t.split('.')[1])
                task='wheel'
                wheel_ok[expected]=first
            elif t in truth:
                expected,task=truth[t],'column'
            elif t in rare:
                expected,task=rare[t],'query'
            else:
                expected,task='','other'
            correct=int(first==expected) if expected!='' else ''
            if task in ('wheel','column'):
                hits[task]+=correct
            compare=dict(reader=j,target=t,id=ident,task=task,expected=expected,
                         first=first,second=second,fit=fit,correct=correct)
            assert ledger.pop((j,ident))=={k:str(x) for k,x in compare.items()}
        assert len(wheel_ok)==len(truth)==17 and hits==score['n']
        usable=hits['wheel']>=13 and hits['column']>=12
        assert usable==score['usable']
        marks={}
        for t,station in rare.items():
            first,second,fit=votes_by_target[t]
            ok=usable and first==station==wheel_ok[station] and fit>=1
            others=[u for u,val in votes_by_target.items() if u!=t and u.startswith('C') and val[0]==station]
            record=dict(test_ok=ok,wheel_first=wheel_ok[station],first=first,second=second,
                        fit=fit,elsewhere=others)
            assert record==score['queries'][str(int(t[1:]))]
            marks[t]=[first,second,fit,ok]
        summary[str(j)]={**hits,'rare':marks}
    assert not ledger
    return dict(readers=summary,files_verified=scanned)


def run():
    if not __debug__:
        raise RuntimeError('Relancer sans -O pour conserver les contrôles.')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('study',nargs='?',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--place',type=Path,default=os.environ.get('PLACE_91'))
    parser.add_argument('--deck',type=Path,help='Vérifier également les douze planches régénérées par cartes98.py.')
    parser.add_argument('--z3',action='store_true',help='Valider aussi les équations entières avec z3 -in.')
    args=parser.parse_args()
    if args.place is None:
        parser.error("Fournir PLACE_91 ou --place pour les deux textes GC2a-n et FG2a-n.")
    study=args.study.resolve()
    place=args.place.resolve()
    data,quarters=load_inputs(study,place)
    wheel,transfer=audit_walks(study,data,quarters)
    ratings=audit_readers(study,place,data,wheel,args.deck)
    numbers,smt=audit_numbers(study,data,args.z3)
    print(json.dumps(dict(numbers=numbers,z3=smt,transfer=transfer,ratings=ratings),
                     indent=2,sort_keys=True,ensure_ascii=False))


if __name__=='__main__':
    run()
