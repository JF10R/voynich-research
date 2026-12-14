"""Build a local, self-contained reading sheet from the checked IIIF responses."""
import argparse
from base64 import b64encode
from collections import defaultdict
import gzip
from hashlib import sha256
from html import escape
import json
from pathlib import Path

from sources89 import ROOT, DEFAULT, rows, verify

REPO = "https://github.com/alxbouchard/voynich-research/blob/main/"
LINK = REPO + "research/" + ROOT.name + "/"
YALE = "https://collections.library.yale.edu/catalog/2002046?child_oid="
REG = ROOT.parent / "2026-12-12-unites-de-lecture/references/allen-2026-11-22/register.json.gz"
PIN = "9db9364fcbf166c7720b25fcb2d1f9fde1e8709529d7fe3dbb989f1a3d61e5ab"


def link(url, text):
    return f'<a href="{escape(url)}" target="_blank" rel="noopener noreferrer">{escape(text)}</a>'


def image_marks(e, reg, anchors, points):
    """Map full-page ink bounds and, for two pairs, the measured intercepts to crop pixels."""
    x, y = int(e["x"]), int(e["y"])
    w, h = int(e["width"]), int(e["height"])
    if e["locus"] == "f68r1.13":
        matches = [("", "octhey", (x + 245, y + 96, x + 396, y + 206))]
    else:
        matches = sorted([(k, r["eva"], r["ink"]) for k, r in reg.items()
                          if k.startswith(e["locus"] + ".w") and r["eva"] in e["selection"].split(" · ")],
                         key=lambda item: item[2][0])
    if [word for _, word, _ in matches] != e["selection"].split(" · "):
        raise ValueError(e)
    out = []
    for key, word, (x0, y0, x1, y1) in matches:
        if not (x <= x0 < x1 <= x + w and y <= y0 < y1 <= y + h):
            raise ValueError((key, e))
        out.append(f'<rect x="{x0-x-2}" y="{y0-y-2}" width="{x1-x0+4}" height="{y1-y0+4}" rx="4"/>')
        if e["locus"].split(".")[0] not in {"f4r", "f27r"}:
            continue
        a, pt = anchors[key], points[key]
        scale = float(a["height"]) / 24
        dots = []
        for side in ("left", "right"):
            dx = float(pt[side]) * scale
            xx = float(a["cx"]) + dx - x
            yy = float(a["base"]) + float(a["slope"]) * dx - float(pt["mid"]) * scale - y
            if not (0 < xx < w and 0 < yy < h):
                raise ValueError((key, side))
            dots.append((xx, yy))
        (l, u), (r, v) = dots
        out.append(f'<line x1="{l:.2f}" y1="{u:.2f}" x2="{r:.2f}" y2="{v:.2f}"/>')
        for xx, yy in dots:
            out.append(f'<circle cx="{xx:.2f}" cy="{yy:.2f}" r="3.5"/>')
    return "".join(out)


def figures(folder):
    b = REG.read_bytes()
    if sha256(b).hexdigest() != PIN:
        raise ValueError(REG)
    reg = json.loads(gzip.decompress(b))[1]
    anchors = {a["id"]: a for a in rows("resultats/03-ancrages/anchors.csv")}
    points = {p["id"]: p for p in rows("resultats/06-mesures/points.csv") if p["variant"] == "base"}
    items = defaultdict(list)
    for e in rows("exemples.csv"):
        coord = ",".join(e[k] for k in ("x", "y", "width", "height"))
        url = f'https://collections.library.yale.edu/iiif/2/{e["oid"]}/{coord}/full/0/default.jpg'
        items[url].append(e)
    out = {}
    for row in rows("regions.csv"):
        name = row["file"]
        n = int(name[4:-4])
        if name != f"zone{n}.jpg" or n in out:
            raise ValueError(name)
        img = folder / "regions" / name
        verify(img, row)
        data = b64encode(img.read_bytes()).decode("ascii")
        es = items.pop(row["url"])
        e = es[0]
        title = " / ".join(f'{t["locus"]}  {t["selection"]}' for t in es)
        marks = "".join(image_marks(t, reg, anchors, points) for t in es)
        labels = []
        for t in es:
            labels.append(f'<b>{escape(t["locus"])}</b><code>{escape(t["selection"])}</code>')
        trans = []
        for t in es:
            for ed, file in [("ZL", "ZL3b-n"), ("IT", "IT2a-n")]:
                number = t[ed + "_line"]
                trans.append(link(REPO + f"voynich_20261028/data/{file}.txt#L{number}", f"{ed} {number}"))
        trans += [link(row["url"], "Détail"), link(YALE + e["oid"], "Feuillet")]
        w, h = int(e["width"]), int(e["height"])
        out[n] = f"""<figure id="z{n}">
        <div class="picture"><img alt="{escape(title)}" width="{w}" height="{h}"
        src="data:image/jpeg;base64,{data}"><svg viewBox="0 0 {w} {h}" aria-hidden="true">{marks}</svg></div>
        <figcaption><div>{'<br>'.join(labels)}</div><small>{' · '.join(trans)}</small></figcaption>
        </figure>"""
    if items or sorted(out) != list(range(18)):
        raise ValueError("Incomplete gallery")
    return out


def chart(edition):
    result = [f'<section class="chart {edition}"><h3>Transcription {edition}</h3>']
    for r in rows("resultats/23-limites/by_position.csv"):
        if r["edition"] != edition:
            continue
        pos = {"initial": "Au début du mot", "prefix": "Après un préfixe", "all": "Ensemble"}[r["position"]]
        result.append(f'<p>{pos} <small>· {r["n"]} groupes</small></p>')
        for t in ("t", "k"):
            a, b = int(r[t + "_overlap"]), int(r[t + "_total"])
            result.append(f"""<div class="row"><code>{t}</code><span aria-hidden="true">
            <i class="{t}" style="width:{100*a/b:.4f}%">&#8203;</i></span><b>{a} / {b}</b></div>""")
    return "".join(result) + "</section>"


def alternatives():
    parts = []
    for a in rows("resultats/23-limites/roundtrip.csv"):
        if a["distinct"] == "1":
            attrs = ' class="lit"' if a["eva"] == "octhey" else ""
            parts.append(f'<tr{attrs}><th scope="row">{escape(a["location"])}</th>' +
                         "".join(f'<td><code>{escape(a[k]).replace(" ", "·")}</code></td>'
                                 for k in ("table_I", "table_II")) + "</tr>")
    if len(parts) != 4:
        raise ValueError(parts)
    return "".join(parts)


def page(folder):
    g = figures(folder)
    return f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>Les gestes du scribe · Manuscrit de Voynich</title><style>{CSS}</style></head>
<body>
<header><div class="shell">
<div class="eyebrow">Beinecke MS 408 &nbsp; / &nbsp; Étude 89 &nbsp; / &nbsp; 14 décembre 2026</div>
<h1>Les gestes du scribe</h1>
<p>Quand deux formes se croisent sur le parchemin, combien de signes faut-il lire&nbsp;?
Voyons ce que permettent de conclure vingt passages du manuscrit de Voynich.</p>
<nav><a href="#debut">01 · La position</a><a href="#ecart">02 · Les montants</a>
<a href="#etoile">03 · L’étoile</a><a href="#autres">04 · Les autres clichés</a></nav></div></header>
<input type="checkbox" id="marks" checked aria-label="Afficher les repères sur les photos">
<div class="tools"><div class="shell"><label for="marks">Afficher les repères</label>
<a href="#sources">Sources et limites ↓</a></div></div>
<main class="shell">
<section id="debut">
<h2><em>01</em> Un même tracé, deux places</h2>
<p>Sur <b>f22r</b>, observez le premier et le troisième groupe encadrés. Dans <code>cthy</code>,
le petit trait horizontal traverse les deux montants. Dans <code>kchy</code>, il est à leur droite.
Au milieu, <code>okchy</code> commence par un signe de plus.</p>
<div class="pair front"><div>{g[1]}<p class="note">Les lettres latines servent à repérer les formes.
On appelle «&nbsp;potences&nbsp;» les formes hautes <code>t</code> et <code>k</code>,
et «&nbsp;banc&nbsp;» la forme basse <code>ch</code>. Aucun son ne leur est attribué.</p>
<p>Quand la combinaison est en tête du mot, la potence <code>t</code> partage très souvent
l’espace du banc. La potence <code>k</code> le fait beaucoup moins souvent.
Après un préfixe, les proportions sont proches dans cet échantillon.</p></div>
<div class="stats"><h3>Part des formes traversées</h3>
<fieldset><legend>Comparer les deux éditions</legend>
<input type="radio" name="edition" id="zl" checked><label for="zl">ZL</label>
<input type="radio" name="edition" id="it"><label for="it">IT</label>
{chart("ZL")}{chart("IT")}</fieldset></div></div>
<p class="note">On compare <code>cth</code> à <code>tch</code> et <code>ckh</code> à <code>kch</code>
dans les ensembles où l’on observe les deux potences et les deux dispositions. Même page, même main attribuée,
même section et groupe A/B, même reste du mot et même place dans le segment de ligne.
La séparation par position a été examinée après le test d’ensemble. ZL et IT transcrivent le même manuscrit.</p>
<h3>Un contre-exemple sur f114v</h3>
<div class="trio">{g[2]}{g[3]}{g[4]}</div>
<p>Entre <code>qo</code> et <code>ed</code>, c’est la potence <code>k</code> qui traverse le banc.
Les deux <code>t</code> se placent à côté. Il serait donc imprudent d’en faire une règle de lecture.</p>
</section>
<section id="ecart">
<h2><em>02</em> Deux mesures qui peuvent diverger</h2>
<p>Les points rouges montrent l’écartement mesuré en haut des montants.
Le cadre vert indique la largeur de l’encre du mot entier, avec une petite marge pour la visibilité.
Pour comparer la partie haute, on tient compte de la taille des petits signes voisins.</p>
<div class="pair">
<div>{g[5]}<h3>f4r · Montants plus écartés de 33,2&nbsp;%</h3>
<p>Avec la traverse en haut de la photo, le mot entier occupe 121 pixels, contre 160 pour celui du bas.</p></div>
<div>{g[6]}<h3>f27r · Montants plus proches de 36,9&nbsp;%</h3>
<p>Ici, le banc traversant est en bas de la photo. Le groupe occupe 183 pixels, contre 216 en haut.</p></div>
</div><p class="note">Sur 139 paires mesurables, l’écartement augmente de 11,1&nbsp;% en moyenne
géométrique à poids égal par bifeuillet. L’écart tombe à 4,2&nbsp;% sur les 66 paires concordantes
aux mêmes positions entre éditions. L’intervalle correspondant inclut zéro.
Ces exemples choisis illustrent les deux directions possibles.</p>
</section>
<section id="etoile">
<h2><em>03</em> Une étoile et deux lectures possibles</h2>
<div class="pair">{g[14]}{g[15]}</div>
<p>Les deux éditions lisent <code>octhey</code> à droite de l’étoile sur f68r1 et dans une ligne sur f48r.
La proximité de l’étoile ne donne pas le sens du groupe.</p>
<div class="table"><table><caption>Les quatre groupes dont la découpe change parmi les 43 reconstructions</caption>
<thead><tr><th>Emplacement</th><th>Table I</th><th>Table II</th></tr></thead>
<tbody>{alternatives()}</tbody></table></div>
<p>Chaque point médian sépare deux unités supposées. Les deux tables comptent chacune 19 unités
et reproduisent les 43 mêmes chaînes transcrites de 41 emplacements sur f68r.
L’une attribue cinq unités à <code>octhey</code>, l’autre quatre. Aucune ne prédit l’ordre des coups de plume.</p>
<aside><h3>Où je m’arrête</h3>
<p>Le lecteur censé retrouver l’ordre des signes a manqué l’un des seuils sur des textes connus.
Sur les abréviations médiévales, il s’est abstenu sur la seule série suffisamment bien alignée.
Je ne l’ai donc pas appliqué au manuscrit. Aucune traduction n’est établie.</p></aside>
</section>
<section id="autres"><h2><em>04</em> Les autres clichés</h2>
<p>Ouvrez ces quatre volets pour retrouver les dix autres détails de Yale.</p>
<details><summary>f52v · Le point de départ</summary><div class="solo">{g[0]}</div>
<p>Une juxtaposition puis deux superpositions. Cette ligne a servi au pilotage.</p></details>
<details><summary>f76v · La largeur du groupe</summary><div class="pair">{g[7]}{g[8]}</div>
<p>On mesure 154 pixels pour <code>cthedy</code> contre 184 pour <code>tchedy</code>.
La ligne de base manque en f76v.14 pour évaluer les montants.</p></details>
<details><summary>f30r et f49v · Que se passe-t-il devant un dessin&nbsp;?</summary>
<div class="pair">{g[9]}{g[10]}{g[11]}{g[12]}{g[13]}</div>
<p>Sur f30r.9, c’est le groupe avec traverse qui précède un dessin. Sur f49v.30, c’est la forme adjacente.
Deux cas ne permettent pas de conclure à une stratégie pour gagner de la place.</p></details>
<details><summary>f93r · Comparaison avec une seconde photographie</summary><div class="pair">{g[16]}{g[17]}</div>
<p>Les détails ci-dessus proviennent tous deux de Yale. En comparant à la prise de vue du projet Lazarus,
le rapport des écartements vaut 1,094 pour le premier et 1,116 pour le second.
Seul le premier respecte le seuil de 1,10. Les 23 comparaisons possibles viennent de cette page.</p></details>
</section>
<footer id="sources"><h3>Sources et limites</h3>
<p>Beinecke Rare Book &amp; Manuscript Library, Yale University, MS 408. Les 18 détails originaux sont intégrés
sans retouche. Les liens sous chaque photo permettent d’ouvrir les lignes des deux transcriptions,
le détail IIIF et le feuillet en ligne. Les repères sont superposés séparément.
Le cadre voisin de l’étoile est approximatif et manuel. Les autres proviennent des limites d’encre de
{link("https://ryanallen.com/voynich/", "Ryan Allen et ses collaborateurs")}
({link("https://creativecommons.org/licenses/by/4.0/", "CC BY 4.0")}), adaptées aux coordonnées locales.
Les points rouges proviennent de l’étude 89.</p>
<p>Comparaison photographique de f93r, Beinecke Rare Book &amp; Manuscript Library MS 408.
The Lazarus Project and The Chester F. Carlson Center for Imaging Science at Rochester Institute of Technology.</p>
<p>{link(LINK+"RAPPORT.md", "Bilan détaillé")} · {link(LINK+"EXEMPLES.md", "Index des clichés")} ·
{link(LINK+"SOURCES.md", "Crédits complets")} · {link(LINK+"REPRODUCTION.md", "Recalcul")}</p>
</footer></main></body></html>"""


def crosscheck(folder):
    """Compare the server's IIIF details with the corresponding full scan pixels."""
    import cv2
    import numpy as np
    manifest = {r["file"]: r for r in rows("sources.csv")}
    values = []
    for r in rows("regions.csv"):
        parts = r["url"].split("/")
        x, y, w, h = map(int, parts[-4].split(","))
        origin = parts[-5] + ".jpg"
        full = folder / origin
        verify(full, manifest[origin])
        crop = cv2.imread(str(full), cv2.IMREAD_GRAYSCALE)[y:y+h, x:x+w]
        region = cv2.imread(str(folder / "regions" / r["file"]), cv2.IMREAD_GRAYSCALE)
        if crop.shape != (h, w) or crop.shape != region.shape:
            raise ValueError((origin, "dimensions"))
        corr = float(np.corrcoef(crop.ravel(), region.ravel())[0, 1])
        if round(corr, 6) != float(r["gray_r"]):
            raise ValueError((origin, "correlation", corr))
        values.append(corr)
    print("Checked", len(values), "server details against scans. Min r =", round(min(values), 6))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sources", type=Path, default=DEFAULT)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--compare", action="store_true", help="Also check full scans with OpenCV and NumPy")
    args = p.parse_args()
    result = page(args.sources)
    if args.compare:
        crosscheck(args.sources)
    with args.out.open("x", encoding="utf-8", newline="") as f:
        f.write(result)
    print("18 details, 20 loci,", sha256(result.encode()).hexdigest())


CSS = """
:root{--ink:#182f31;--muted:#466163;--teal:#006357;--paper:#fbf8ef;--line:#cacdbf;--rust:#973d1e}
*{box-sizing:border-box}
html{scroll-padding-top:66px}
body{margin:0;font:17px/1.54 system-ui,sans-serif;color:var(--ink);background:var(--paper)}
.shell{max-width:1120px;margin:auto;padding-inline:clamp(16px,4vw,54px)}
header{padding:clamp(30px,5vw,60px) 0 30px;background:#103e3d;color:#fffaf0}
.eyebrow,nav,small,.tools,footer,.note{font-size:.84rem;line-height:1.6}
.eyebrow{letter-spacing:.12em;text-transform:uppercase;color:#efce96}
h1,h2,h3{font:normal 2rem/1.08 Georgia,serif;text-wrap:balance;letter-spacing:-.02em}
h1{font-size:clamp(2.7rem,7vw,5rem);margin:16px 0}
h2{font-size:clamp(1.8rem,4.3vw,3rem);margin:0 0 .56em}
em{font-size:.62em;color:var(--rust);margin-right:.24em}
h3{font-size:1.4rem;margin:24px 0 14px}
header p{max-width:44em;font-size:1.15rem;color:#eff1e8}
p{max-width:53em;margin:.8em 0 1.1em}
nav,.tools .shell{display:flex;align-items:center;flex-wrap:wrap;gap:8px 26px}
nav{margin-top:24px}
a{color:var(--teal);text-underline-offset:3px}
nav a{color:#faf7ed;text-decoration-color:#81aea8}a:hover{text-decoration-thickness:2px}
.tools{position:sticky;top:0;z-index:2;background:#f7f0db;border-bottom:1px solid var(--line)}
.tools .shell{justify-content:space-between;padding-block:12px}
.tools label,.stats label,summary{cursor:pointer;font-weight:600}
.tools label:before{display:inline-grid;place-items:center;border:1px solid var(--teal);
  width:18px;height:18px;line-height:1;margin-right:8px;content:"";vertical-align:middle;border-radius:3px}
#marks:checked~.tools label:before{content:"✓";color:white;background:var(--teal)}
#marks:not(:checked)~main svg{display:none}
input,legend,.chart h3{position:absolute;clip-path:inset(50%);width:1px;height:1px;overflow:hidden;white-space:nowrap}
input:focus-visible+label,#marks:focus-visible~.tools label{outline:3px solid var(--rust);outline-offset:3px}
main>section,footer{padding-block:clamp(26px,5vw,48px);border-bottom:1px solid var(--line)}
.trio,.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
.front{grid-template-columns:1.75fr 1fr;gap:clamp(20px,4vw,48px)}
.trio{grid-template-columns:repeat(3,minmax(0,1fr))}
.solo{max-width:740px}
figure{margin:0;break-inside:avoid}
.picture{position:relative}
img,svg{width:100%;height:auto;display:block}
svg{position:absolute;inset:0;height:100%;pointer-events:none}
rect{fill:none;stroke:#006251;stroke-width:1.8;vector-effect:non-scaling-stroke}
circle{fill:#ce2608;stroke:#fff;stroke-width:1.2}line{stroke:#ce2608;stroke-width:2}
figcaption{padding:10px 0 9px;font-size:.96rem}
figcaption b{margin-right:12px}
code{font:1em/1.4 ui-monospace,Menlo,monospace;color:#633317}
small,.note,footer{color:var(--muted)}
small a{white-space:nowrap}
.stats{border-left:1px solid var(--line);padding-left:24px}
.stats h3{margin-top:0}
fieldset{border:0;padding:0;margin:0;min-width:0}
.stats label{display:inline-block;border:1px solid var(--teal);padding:5px 20px;font-size:.88rem}
.stats input:checked+label{background:var(--teal);color:white}
.chart p{margin:16px 0 4px;font-size:.92rem;font-weight:650}
.chart p small{font-weight:400}
.row{display:grid;grid-template-columns:1em auto 4em;align-items:center;gap:10px;font-size:.94rem}
.row b{font-variant-numeric:tabular-nums;text-align:right}
.row span{background:#e5e5da}.row i{display:block;height:12px;background:var(--teal)}
.row .k{background:#ae552d}
.table{overflow-x:auto;margin:28px 0 12px}
table{width:100%;border-collapse:collapse;font-size:.96rem}
caption{text-align:left;font:1.24rem Georgia,serif;margin-bottom:14px}
td,th{text-align:left;padding:.6em;border-bottom:1px solid var(--line)}
.lit{background:#d8ebe2}
aside{border-left:4px solid var(--teal);padding:16px 22px;background:#ecf1e8;margin-top:26px}
aside h3{margin-top:0}aside p,section>p:last-child{margin-bottom:0}
details{padding:14px 0;border-top:1px solid var(--line)}
summary{color:var(--teal)}details[open] summary{margin-bottom:14px}
footer h3{margin-top:0}
@media screen{
#zl:checked~.IT,#it:checked~.ZL{display:none}
}
@media(max-width:820px){
.front,.trio{grid-template-columns:1fr}
.trio{max-width:480px}
.stats{border:0;padding:0}
.stats{max-width:510px}
}
@media(max-width:660px){
.pair{grid-template-columns:1fr}.tools,nav,.eyebrow{font-size:.75rem}
.tools .shell{column-gap:6px}.tools label:before{margin-right:4px}
body{font-size:16px}
td,th{padding:6px 4px;font-size:.8rem}
}
@media print{
@page{margin:14mm}
*{print-color-adjust:exact}
body{font-size:10pt;background:white}
header{padding:16px;color:var(--ink);background:none}
header p,.eyebrow{color:var(--ink)}
h1{font-size:30pt}
h2{font-size:20pt}
h3{font-size:14pt}
.tools,nav,fieldset label{display:none}
.chart h3{position:static;clip-path:none;width:auto;height:auto;margin:10px 0;font:600 12pt system-ui}
.chart p{margin:5px 0}
section,footer{padding:8px 0}
#ecart,#etoile,#autres{break-before:page}
figcaption,small,.note,.chart p,.row{font-size:8pt}
h2,h3,summary{break-after:avoid}
.pair,.trio,aside,.chart,table{break-inside:avoid}
}
"""


if __name__ == "__main__":
    main()
