"""Contrôle autonome de l'étude 100. Les mesures archivées sont les données d'entrée.

Depuis le dossier de l'étude, PLACE_91=/chemin/des/sources python3 -B verifier100.py
Le dossier de l'étude peut aussi être donné en argument. Aucune optimisation
n'est relancée et aucun fichier n'est écrit. Bibliothèque standard seulement.
"""
import argparse
import cmath
import csv
from collections import Counter
from decimal import Decimal
from hashlib import sha256
import json
from fractions import Fraction as F
from itertools import combinations
from math import radians, degrees, factorial, floor, ceil
import os
from pathlib import Path

BASE = 1728+1459j
REF = {'flower':1741+1444j, 'tsv':BASE, 'phase41':1740+1460j}
DEG = 1j*radians(1)
ALL = (0,1,2,3)
TOL = 1e-9
SAFETY = 1e-3  # px² de marge extérieure pour les produits vectoriels


def read(path, sep=','):
    with path.open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f,delimiter=sep))


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def close(x,y,eps=5e-9):
    assert abs(float(x)-float(y))<=eps, (x,y)


def endpoints(place,extra):
    path=place/'f57v_prstence.tsv'
    assert sha256(path.read_bytes()).hexdigest()=='088b918df8a0a8dd312e17e47ab0fc564da99734042d6eb13bf8487f9fce3220'
    rows=[r for r in read(path,'\t') if r['prstenec']=='2']
    assert [int(r['poradi']) for r in rows]==list(range(1,69))
    centers=[]
    for r in rows:
        a=Decimal(r['uhel_zacatku'])
        b=Decimal(r['uhel_konce'])
        z=(a+b+(360 if b<a else 0))/2
        while centers and z<centers[-1]:
            z+=360
        centers.append(z)
    wrapped=[centers[-1]-360]+centers+[centers[0]+360]
    adjust=Decimal(str(extra))
    intervals=[((a+b)/2-adjust,b,(b+c)/2+adjust)
               for a,b,c in zip(wrapped,wrapped[1:],wrapped[2:])]
    assert all(a<b<c for a,b,c in intervals)
    return intervals


def points(place,extra):
    intervals=endpoints(place,extra)
    # Coordonnées de la photographie autour du centre RemoteFox.
    return [[tuple(-925j*cmath.exp(DEG*float(t)) for t in v) for v in intervals[k:k+17]]
             for k in range(0,68,17)]


def sectors(arcs,pivot):
    # Repère tourné de -q quarts et angles dans une fenêtre centrée sur 360°.
    # Le choix de branche se vérifie sur toute la zone par la borne ci-dessous.
    v=pivot-BASE
    out=[[tuple(360+degrees(cmath.phase((z-v)*(-1j)**q*1j)) for z in row)
          for row in quarter] for q,quarter in enumerate(arcs)]
    assert all(275<a<b<c<435 for t in out for a,b,c in t)
    return out


def quadratics(arcs,quarters,target,opposed=False):
    """Contrainte nécessaire de largeur target degrés, en coordonnées locales.

    Pour les extrémités basse A du quart q et haute B du quart r, on impose
      Im(conj(A-X) c (B-X)) >= 0, c = i^(q-r) exp(-i target).
    Les différences d'angles restent très inférieures à 180° en valeur
    absolue sur le carré de 300 px. Les points obtenus pour q-r = 2 et
    target = 0 donnent de simples contraintes linéaires.
    """
    ans=[]
    for j in range(17):
        for q in quarters:
            for r in quarters:
                if opposed and abs(q-r)!=2:
                    continue
                a,b=arcs[q][j][0],arcs[r][j][2]
                c=(1j)**((q-r)%4)*cmath.exp(-DEG*target)
                u=a.conjugate()
                ans.append(((u*c*b).imag, (-c*(u+b)).imag,
                            (-1j*c*(u-b)).imag, c.imag, (j+1,q+1,r+1)))
    return ans


def clip(poly,a,b,c):
    """Intersection du polygone avec a + b*x + c*y >= 0."""
    out=[]
    u=poly[-1]
    left=a+b*u.real+c*u.imag
    for v in poly:
        right=a+b*v.real+c*v.imag
        if (left<0)!=(right<0):
            out.append(u+(v-u)*(left/(left-right)))
        if right>=0:
            out.append(v)
        u,left=v,right
    return out


def box(poly):
    x=[p.real for p in poly]
    y=[p.imag for p in poly]
    return min(x),max(x),min(y),max(y)


def outer(bounds,domain=(-150,150,-150,150),rounds=25):
    # Q(X)=Q(M)+grad Q(M).(X-M)+d|X-M|². Dans un rectangle centré
    # en M et de demi-diagonale R, le dernier terme est <= max(d,0) R².
    # Avec cette majoration chaque découpe conserve TOUS les pivots possibles.
    xl,xh,yl,yh=domain
    poly=[complex(x,y) for x,y in ((xl,yl),(xh,yl),(xh,yh),(xl,yh))]
    for _ in range(rounds):
        xl,xh,yl,yh=box(poly)
        x=(xl+xh)/2
        y=(yl+yh)/2
        r2=((xh-xl)**2+(yh-yl)**2)/4
        for a,b,c,d,_ in bounds:
            upper=a-d*(x*x+y*y)+max(d,0)*r2+SAFETY
            poly=clip(poly,upper,b+2*d*x,c+2*d*y)
            if not poly:
                return []
        after=box(poly)
        if max(abs(u-v) for u,v in zip((xl,xh,yl,yh),after))<1e-8:
            break
    return poly


def physical(v):
    x0,x1,y0,y1=box(v)
    return [x0+BASE.real,x1+BASE.real,y0+BASE.imag,y1+BASE.imag]


def common(angles,qs=ALL):
    lo=[max(angles[q][j][0] for q in qs) for j in range(17)]
    hi=[min(angles[q][j][2] for q in qs) for j in range(17)]
    return lo,hi


def fit(angles,qs=ALL):
    lo,hi=common(angles,qs)
    return min(y-x for x,y in zip(lo,hi))


def masked(arcs,hidden):
    # Partir exclusivement des centres qui restent visibles. Au bord, viser
    # le reflet angulaire de la demi-distance jusqu'au voisin encore connu.
    live={q*17+j:row[1] for q in ALL if q!=hidden for j,row in enumerate(arcs[q])}
    ans=[]
    for q in ALL:
        part=[]
        if q!=hidden:
            for j in range(17):
                i=q*17+j
                m=live[i]
                a=live.get((i-1)%68)
                b=live.get((i+1)%68)
                if a is None:
                    a=m*m/b
                if b is None:
                    b=m*m/a
                part.append((925*(m+a)/abs(m+a),m,925*(m+b)/abs(m+b)))
        ans.append(part)
    return ans


def validate_margin(arcs,qs,pivot,lower,upper):
    assert abs((pivot-BASE).real)<=150 and abs((pivot-BASE).imag)<=150
    angles=sectors(arcs,pivot)
    close(lower,fit(angles,qs))
    assert lower<=upper
    # Pour que le minimum atteigne la borne haute, toutes les inégalités
    # entre limite basse et haute seraient nécessaires. Leur domaine est vide.
    assert not outer(quadratics(arcs,qs,upper)), (lower,upper,qs)
    return angles


def check_hidden(study,arcs,old):
    data=study/'resultats/04-masque'
    recorded=read(data/'sights.csv')
    assert len(recorded)==68
    table={(int(t['held'])-1,int(t['station'])-1):t for t in recorded}
    details=[]
    seen_borders=[]
    original=[]
    for h in ALL:
        train=tuple(q for q in ALL if q!=h)
        r=old[h]
        assert r['held']==h+1
        a=validate_margin(arcs,train,complex(*r['pivot']),r['score_lower'],r['score_upper'])
        lo,hi=common(a,train)
        if abs(lo[0]-a[(h+1)%4][0][0])<TOL:
            seen_borders.append([h+1,1])
        if abs(hi[16]-a[(h-1)%4][16][2])<TOL:
            seen_borders.append([h+1,17])
        assert all(x<=y for x,y in zip(lo,hi))
        fail=[j+1 for j,(x,y) in enumerate(zip(lo,hi))
              if not a[h][j][0]-TOL <= (x+y)/2 <= a[h][j][2]+TOL]
        assert fail==r['failures'] and r['trainable']==17
        assert 17-len(fail)==r['hits']==r['trained_hits']
        original.append(r['hits'])
        v=table[h,0]
        pivot=complex(float(v['x']),float(v['y']))
        lower,upper=float(v['fit_lower']),float(v['fit_upper'])
        training=masked(arcs,h)
        b=validate_margin(training,train,pivot,lower,upper)
        low,high=common(b,train)
        target=sectors(arcs,pivot)[h]
        out=Counter()
        for j,(left,middle,right) in enumerate(target):
            t=table[h,j]
            pred=(low[j]+high[j])/2
            for k,truth in dict(x=pivot.real,y=pivot.imag,fit_lower=lower,fit_upper=upper,
                              fit_slack=high[j]-low[j],aim=pred,left=left,centre=middle,right=right).items():
                close(t[k],truth)
            valid=high[j]+TOL>=low[j]
            inside=left-TOL<=pred<=right+TOL
            assertions=dict(inner=0<j<16,trainable=valid,forced=inside,hit=valid and inside)
            assert all(int(t[k])==truth for k,truth in assertions.items())
            out.update(trainable=int(valid),forced=int(inside),hits=int(valid and inside),
                       inner=int(valid and inside and 0<j<16))
        details.append(dict(out))
    aggregate={k:sum(d[k] for d in details) for k in details[0]}
    assert load(data/'holdout.json')==dict(total=aggregate,detail=details)
    ctrl=read(data/'controls.csv')
    assert [int(r['index']) for r in ctrl]==list(range(100))
    assert all(int(r['trainable'])==68 and r['forced']==r['hits'] and int(r['inner'])==60 for r in ctrl)
    return dict(original=original,leaking_active=seen_borders,corrected=details,total=aggregate,
                synthetic_histogram=dict(Counter(int(r['hits']) for r in ctrl)))


def offsets(skip):
    if not skip:
        return {j:90*j/17 for j in range(17)}
    return {j:5*(j+int(j>=skip)) for j in range(17) if j+1!=skip}


def uniform(angles,skip,verify=None):
    lo,hi=common(angles)
    intervals=[(lo[j]-x,hi[j]-x) for j,x in offsets(skip).items()]
    gap=max(x for x,y in intervals)-min(y for x,y in intervals)
    # Le premier maximum se produit à une ouverture d'intervalle.
    peak=max(sum(x-TOL<=z<=y+TOL for x,y in intervals) for z,_ in intervals)
    if verify is not None:
        close(gap,verify['gap'])
        assert skip==verify['doubled'] and peak==verify['score']
        phase=verify['phase']
        assert sum(x-TOL<=phase<=y+TOL for x,y in intervals)==peak
    return peak,gap


def audit_fixed(data,arcs,summary):
    sections=read(data/'intersections.csv')
    rays=read(data/'sights.csv')
    assert (len(sections),len(rays))==(5*17,5*204)
    ix={(r['pivot'],int(r['station'])-1):r for r in sections}
    tx={(r['pivot'],int(r['station'])-1,int(r['origin'])-1,int(r['to'])-1):r for r in rays}
    expected={**REF,'max_count':complex(summary['maximum']['x'],summary['maximum']['y']),
              'max_margin':complex(summary['margin']['x'],summary['margin']['y'])}
    checks={}
    for name,pivot in expected.items():
        item=summary['pivots'][name]
        assert complex(*item['pivot'])==pivot
        angle=sectors(arcs,pivot)
        lo,hi=common(angle)
        centers={(q,j):arcs[q][j][1]+BASE-pivot for q in ALL for j in range(17)}
        unit={k:v/abs(v) for k,v in centers.items()}
        total=0
        mismatches=0
        for j in range(17):
            z=ix.pop((name,j))
            close(z['common_start'],lo[j])
            close(z['common_end'],hi[j])
            close(z['slack'],hi[j]-lo[j])
            close(angle[int(z['start_limiter'])-1][j][0],lo[j])
            close(angle[int(z['end_limiter'])-1][j][2],hi[j])
            assert int(z['overlap'])==(lo[j]<=hi[j]+TOL)
            hits=0
            for p in ALL:
                for q in ALL:
                    if p==q:
                        continue
                    record=tx.pop((name,j,p,q))
                    direction=unit[p,j]*(1j)**((q-p)%4)
                    closest=min(unit,key=lambda k:abs(unit[k]-direction))
                    assert closest==(int(record['nearest_quarter'])-1,int(record['nearest'])-1)
                    close(record['difference'],angle[q][j][1]-angle[p][j][1])
                    left,middle,right=angle[q][j]
                    ok=left-TOL<=angle[p][j][1]<=right+TOL
                    assert ok==int(record['ok'])
                    hits+=ok
                    mismatches+=ok!=(closest==(q,j))
            assert hits==int(z['n_hits'])
            total+=hits
        quality=item['quality']
        close(quality['least_slack'],fit(angle))
        k=quality['tightest']-1
        close(hi[k]-lo[k],fit(angle))
        assert quality['teeth']==sum(x<=y+TOL for x,y in zip(lo,hi))
        assert quality['comparisons']==204 and quality['through_centroids']==total
        uniform(angle,0,item['uniform17'])
        assert len(item['uniform18'])==17
        assert max(uniform(angle,j,t)[0] for j,t in enumerate(item['uniform18'],1))==item['uniform18_best']
        checks[name]=dict(compatible=quality['teeth'],rays=total,not_same_as_nearest=mismatches)
    assert not tx and not ix
    for field,name in [('maximum','max_count'),('margin','max_margin')]:
        assert summary[field]['desc']==summary['pivots'][name]['quality']
    assert summary['maximum']['lower']==summary['maximum']['upper']==checks['max_count']['compatible']==17
    m=summary['margin']
    validate_margin(arcs,ALL,expected['max_margin'],m['lower'],m['upper'])
    return checks


def decimal_point(deg):
    """Coordonnées rationnelles à moins de 10^-8 px par composante."""
    turn=round(F(deg)/90)
    angle=F(deg)-90*turn
    assert abs(angle)<=45
    # |pi-3,141592653589793| < 10^-15. Dans |x| < 1, les restes de
    # Taylor d'ordre 15 pour sin et cos sont majorés par 1/16!.
    # À 925 px l'erreur avant arrondi reste inférieure à 5*10^-11 px.
    x=angle*F(3141592653589793,10**15)/180
    trig=[sum((-1)**(k//2)*x**k/factorial(k) for k in range(parity,16,2))
          for parity in (0,1)]
    u,v=925*trig[1],-925*trig[0]
    for _ in range(turn%4):
        u,v=-v,u
    return (round(u,8),round(v,8))


def four_disks(place):
    # Avec des quarts adjacents, les produits vectoriels réorientés
    # deviennent des produits scalaires signés. Un disque et trois
    # extérieurs de disques suffisent. Origine locale au centre du TSV.
    cuts=endpoints(place,0)
    limits=[]
    for j,q,r in ((7,3,4),(7,1,4),(11,3,2),(12,3,2)):
        u,v=decimal_point(cuts[(q-1)*17+j-1][0])
        w,z=decimal_point(cuts[(r-1)*17+j-1][2])
        sign=1 if (q-r)%4==1 else -1
        limits.append((sign*(u*w+v*z),-sign*(u+w),-sign*(v+z),sign))
    # Chaque différence de coordonnées a module <= 1075. La perturbation
    # du produit scalaire est < 4,4*10^-5 px². La marge 1/1000 px² couvre
    # également la tolérance angulaire de 10^-9 degré. Calcul exact ensuite.
    bounds=tuple(map(F,(-150,150,-150,150)))
    for _ in range(24):
        x0,x1,y0,y1=bounds
        x,y=(x0+x1)/2,(y0+y1)/2
        radius2=((x1-x0)**2+(y1-y0)**2)/4
        lines=[(-x0,1,0),(x1,-1,0),(-y0,0,1),(y1,0,-1)]
        for a,b,c,d in limits:
            lines.append((a-d*(x*x+y*y)+max(d,0)*radius2+F(1,1000),b+2*d*x,c+2*d*y))
        vertices=[]
        for (a,b,c),(d,e,f) in combinations(lines,2):
            det=b*f-c*e
            if det:
                u,v=(c*d-a*f)/det,(a*e-b*d)/det
                if all(A+B*u+C*v>=0 for A,B,C in lines):
                    vertices.append((u,v))
        assert vertices
        xs,ys=zip(*vertices)
        # Cet arrondi extérieur évite de faire croître les dénominateurs.
        updated=tuple(F(fn(t*10**6),10**6) for t,fn in
                      [(min(xs),floor),(max(xs),ceil),(min(ys),floor),(max(ys),ceil)])
        if updated==bounds:
            break
        bounds=updated
    out=[a+b for a,b in zip(bounds,(1728,1728,1459,1459))]
    assert F('1710.46')<out[0]<=out[1]<F('1712.90')
    assert F('1536.18')<out[2]<=out[3]<F('1538.76')
    return list(map(float,out))


def regular_constraints(arcs,skip,gap):
    # Sur un cadran à phase globale, toute borne basse corrigée de son
    # rang doit rester au plus à "gap" de TOUTE borne haute corrigée.
    off=offsets(skip)
    cuts=[(q,j,angle) for q in ALL for j,angle in off.items()]
    result=[]
    for q,j,t in cuts:
        a=arcs[q][j][0].conjugate()
        for r,k,w in cuts:
            b=arcs[r][k][2]
            c=(1j)**((q-r)%4)*cmath.exp(DEG*(t-w+gap))
            result.append(((a*c*b).imag,(-c*(a+b)).imag,(-1j*c*(a-b)).imag,c.imag,None))
    return result


def audit_regular(folder,arcs):
    rr=read(folder/'regular.csv')
    ds=read(folder/'distances.csv')
    assert {(float(r['extra']),int(r['doubled'])) for r in rr}=={(e,s) for e in arcs for s in range(18)}
    assert len(rr)==54 and len(ds)==3
    assert {float(r['extra']) for r in ds}==set(arcs)
    for r in rr:
        a=arcs[float(r['extra'])]
        skip=int(r['doubled'])
        pivot=complex(float(r['x']),float(r['y']))
        assert abs((pivot-BASE).real)<=150 and abs((pivot-BASE).imag)<=150
        score,actual=uniform(sectors(a,pivot),skip)
        close(r['upper'],actual)
        lower=float(r['lower'])
        assert lower<=actual and int(r['maximum_at_witness'])==score
        assert not outer(regular_constraints(a,skip,lower)), (r['extra'],skip)
    mark=REF['flower']-BASE
    for r in ds:
        a=arcs[float(r['extra'])]
        v=complex(float(r['verified_x']),float(r['verified_y']))
        assert abs((v-BASE).real)<=150 and abs((v-BASE).imag)<=150
        close(abs(v-REF['flower']),r['upper'])
        assert fit(sectors(a,v))>=-TOL
        low=float(r['lower'])
        assert low<=float(r['upper'])
        # Le disque fermé de rayon low autour de la fleur doit être exclu.
        disk=(low**2-abs(mark)**2,2*mark.real,2*mark.imag,-1,None)
        assert not outer(quadratics(a,ALL,0)+[disk]),r['extra']
    return dict(regular_intervals=len(rr),distance_intervals=len(ds))


def audit_lambeth(folder,place):
    photo=place/'instruments/lambeth2.jpg'
    assert sha256(photo.read_bytes()).hexdigest()=='ba9048d74e5255635425da0a35fbbde74520955cd7954f96d187918e4992af83'
    coords=read(folder/'LPL.csv')
    ticks={int(t['tick']):complex(float(t['x']),float(t['y']))-(359+516.5j) for t in coords}
    assert len(ticks)==len(coords)==41 and set(ticks)==set(range(48))-{23,*range(34,40)}
    unit={i:v/abs(v) for i,v in ticks.items()}
    rows=read(folder/'sights.csv')
    lookup={(r['scale'],int(r['origin']),int(r['quarters'])):r for r in rows}
    assert len(lookup)==len(rows)
    counts={}
    for name,step in [('hour',2),('half',1)]:
        available={i for i in ticks if i%step==0}
        tested=correct=0
        for dest in sorted(available):
            if not {(dest-step)%48,(dest+step)%48}<=available:
                continue
            for turns in (1,2,3):
                i=(dest-12*turns)%48
                if i not in available:
                    continue
                target=(1j)**turns*unit[i]
                result=min(available,key=lambda k:abs(unit[k]-target))
                rec=lookup.pop((name,i,turns))
                close(rec['difference'],degrees(cmath.phase(unit[dest]/target)))
                assert int(rec['expected'])==dest and int(rec['winner'])==result
                assert int(rec['ok'])==(result==dest)
                tested+=1
                correct+=result==dest
        counts[name]=[correct,tested]
    assert not lookup
    return counts


def audit_controls(study,place):
    from math import asin,cos,floor
    folder=study/'resultats/01-temoins'
    rates=audit_lambeth(folder,place)
    rows=read(folder/'synthetic.csv')
    assert [int(r['index']) for r in rows]==list(range(100))
    # Sans redessiner les 100 jeux, preuve commune aux valeurs du protocole.
    # Positifs : les deux bords sont à au moins (1/2-0,24) pas du rayon
    # théorique, au pivot véritable. Son carré de tirage est inclus dans la zone.
    step=360/68
    positive_slack=2*(.5-.24)*step
    assert positive_slack>0
    # Négatifs : pour un même rang, additionner les deux vecteurs opposés
    # réorientés par demi-tour élimine le pivot. La direction de la somme
    # est la moyenne des deux angles corrigés (même rayon). Il faut que
    # les deux intervalles de ces moyennes, obtenus en opposant 1 et 3,
    # puis 2 et 4, se rencontrent. Pour l'écart de plume de 0,06 pas,
    # 14 |cos(2 phi)| cos²(pas) <= (1+2*0,06) pas est nécessaire.
    threshold=1.12*step/(14*cos(radians(step))**2)
    band=degrees(asin(threshold))  # longueur de la zone en phi modulo 90°
    negative_cap=1+floor(band/step)
    assert negative_cap==5
    histogram=Counter()
    for row in rows:
        assert max(abs(float(row[k])) for k in ('offset_x','offset_y'))<=110
        assert int(row['verified'])==17 and 0<=float(row['distance_to_a_solution'])<=300*2**.5
        low,high=int(row['distorted_lower']),int(row['distorted_upper'])
        assert 0<=low<=high<=negative_cap
        histogram[f'{low}-{high}']+=1
    archive=load(folder/'controls.json')
    assert archive==dict(real=rates,positive_all=100,rejected_all=100)
    return dict(lambeth=rates,minimum_positive_slack=positive_slack,maximum_negative_teeth=negative_cap,
                synthetic_intervals=dict(histogram))


def run():
    if not __debug__:
        raise SystemExit('Réexécuter sans -O pour activer les contrôles.')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('study',nargs='?',type=Path,default=Path(__file__).resolve().parent)
    p.add_argument('--place',type=Path,default=os.environ.get('PLACE_91'))
    args=p.parse_args()
    if args.place is None:
        p.error('Indiquer PLACE_91 ou --place pour le TSV et la photo de Lambeth.')
    study=args.study.resolve()
    result=study/'resultats'
    place=args.place.resolve()
    certificate=four_disks(place)
    controls=audit_controls(study,place)
    geometry={d:points(place,d) for d in (0,.5,1)}
    fixed={}
    for d,arcs in geometry.items():
        data=result/f'02-yale/degrees-{int(d*10):02d}'
        summary=load(data/'geometry.json')
        assert summary['expansion']==d
        fixed[d]=audit_fixed(data,arcs,summary)
        if not d:
            holdout=check_hidden(study,arcs,summary['leave_one'])
            zone=outer(quadratics(arcs,ALL,0))
            extent=physical(zone)
            x0,x1,y0,y1=extent
            assert 1710.46<x0<=x1<1712.90 and 1536.18<y0<=y1<1538.76
            m=summary['margin']
            assert x0<=m['x']<=x1 and y0<=m['y']<=y1
    extra=audit_regular(result/'03-regulier',geometry)
    print(json.dumps(dict(controls=controls,four_disks_xmin_xmax_ymin_ymax=certificate,
                          outer_xmin_xmax_ymin_ymax=extent,
                          fixed=fixed,holdout=holdout,additional=extra),indent=2,ensure_ascii=False))


if __name__=='__main__':
    run()
