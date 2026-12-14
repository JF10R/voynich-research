"""Four endpoints in cyclic order, equally spaced for comparison, not a facsimile."""
from calendar105 import *
import math

r=table(OUT/'05-cercle/cyclic.csv')
d=table(OUT/'04-lectures/align.csv')
f=[p for p in d if p['locus'] in ('f72r2.9','f72r2.10','f72r2.11','f72r2.18')]
lab=[p['locus'].split('.')[-1] for p in f]
va=''.join({'okal':'A','okaly':'B'}[p['two']] for p in f)
panels=[('Voynich',va,lab)]
for row,name in zip(r,('Latin · 1430','Français · vers 1500'),strict=True):
    days=sorted(map(int,(row['days_A']+' '+row['days_B']).split()))
    panels.append((name,row['order'],[str(i) for i in days]))
assert panels[0][1]=='ABAB' and all(z[-2] in ('AABB','BBAA') for z in panels[1:])
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1050 466" width="1050" height="466" role="img" aria-labelledby="title desc">',
     '<title id="title">Un croisement absent des deux calendriers</title>',
     '<desc id="desc">Les inscriptions 9, 10, 11, 18 alternent A, B, A, B. Les dates de juin imposées avec août et décembre donnent B, B, A, A en latin et A, A, B, B en français.</desc>',
     '<rect width="1050" height="466" fill="#f9f6ed"/>',
     '<g font-family="Helvetica, Arial, sans-serif" text-anchor="middle" fill="#153145">']
def text(x,y,s,k,b=400,fg='#153145'):
    svg.append(f'<text x="{x}" y="{y}" font-size="{k}" font-weight="{b}" fill="{fg}">{s}</text>')


text(525,41,'Quatre inscriptions, deux paires',29,700)
text(525,76,'A = okal     ·     B = okaly     ·     Les intervalles ont été égalisés pour montrer l’ordre.',19)
colors={'A':'#005d70','B':'#a4401f'}
for ix,(title,kind,ids) in enumerate(panels):
    x0=175+350*ix
    y0=260
    text(x0,123,title,23,700)
    if ix:
        svg.append(f'<path d="M {ix*350} 105 v 299" stroke="#bdb8ad" stroke-width="1"/>')
    pts=[(x0-76,y0-76),(x0+76,y0-76),(x0+76,y0+76),(x0-76,y0+76)]
    svg.append(f'<circle cx="{x0}" cy="{y0}" r="{math.sqrt(2)*76:.2f}" fill="none" stroke="#a9a49b" stroke-width="2"/>')
    for letter,col in colors.items():
        a,b=[pts[i] for i,k in enumerate(kind) if k==letter]
        dash='' if letter=='A' else ' stroke-dasharray="11 7"'
        svg.append(f'<path d="M {a[0]} {a[1]} L {b[0]} {b[1]}" stroke="{col}" stroke-width="5"{dash}/>')
    for (x,y),w,n in zip(pts,kind,ids,strict=True):
        svg.append(f'<circle cx="{x}" cy="{y}" r="22" fill="{colors[w]}"/>')
        text(x,y+8,w,23,700,'#ffffff')
        text(x+(-47 if x<x0 else 47),y+7,n,21)
    text(x0,399,('Lignes de f72r2' if ix==0 else 'Jours de juin'),18)
text(525,442,'Les répétitions d’août et de décembre fixent les deux paires de dates de chaque témoin.',18)
svg.append('</g></svg>')
(HERE/'ordre.svg').write_text('\n'.join(svg)+'\n',encoding='utf8')
