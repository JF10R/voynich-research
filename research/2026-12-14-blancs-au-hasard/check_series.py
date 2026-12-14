"""Verify the published outputs of studies 102–108. Standard Python, offline."""
from pathlib import Path
import sys, csv, hashlib
from collections import Counter
import json

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
REGISTRY=HERE/'RESULTATS.csv'
NAMES=('rotation-des-signes','rose-des-vents','codes-et-passages','calendrier-syllabique',
       'tables-inconnues','messages-en-double','blancs-au-hasard')


def entries():
    for n,title in enumerate(NAMES,102):
        path=BASE/('2026-12-14-'+title)
        for item in sorted((path/'resultats').rglob('*')):
            if item.is_file():
                yield str(n),item
        if n==105:
            yield str(n),path/'ordre.svg'


def records():
    for study,f in entries():
        yield dict(study=study,path=f.relative_to(BASE).as_posix(),bytes=str(f.stat().st_size),
                   sha256=hashlib.sha256(f.read_bytes()).hexdigest())


def verify():
    with REGISTRY.open(encoding='utf8') as fh:
        previous=list(csv.DictReader(fh))
    new=list(records())
    counts=Counter(r['study'] for r in new)
    if previous!=new:
        before={r['path']:r for r in previous}
        after={r['path']:r for r in new}
        for p in sorted(set(before)|set(after)):
            if before.get(p)!=after.get(p):
                print('Changed:',p,file=sys.stderr)
        raise SystemExit('Manifest mismatch')
    if len(counts)!=len(NAMES):
        raise SystemExit('Missing study')
    print(json.dumps(dict(files=len(new),by_study=counts,scope='output integrity only'),indent=2))


if __name__=='__main__':
    verify()
