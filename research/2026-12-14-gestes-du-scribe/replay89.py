"""Offline byte-for-byte replay. Reuse the recorded anonymous votes, never the findings."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parent
REF=ROOT/"resultats"
PLAN=[
    "gestures.py background 00-pilote",
    "gestures.py evaluation 01-evaluation",
    "sample.py 02-inventaire",
    "anchors.py 03-ancrages",
    "evaluate89.py pilot 04-pilote",
    "evaluate89.py photographs 05-photos",
    "evaluate89.py measure 06-mesures",
    "evaluate89.py compare 07-contrastes 06-mesures",
    "visual.py cards-one 08-relecture",
    "audit.py 09-controle",
    "space.py control 10-etalon",
    "space.py actual 11-espace",
    "hints.py cards 12-espacement cards-two",
    "hints.py hints 13-amorces",
    "hints.py grade 14-votes",
    "strip.py 15-bande",
    "policy.py control 16-temoin",
    "policy.py actual 17-politique",
    "contexts.py development 18-ordre-pilote",
    "develop.py development 19-ordre-types",
    "develop.py held 20-ordre",
    "history89.py mask 21-historique",
    "history89.py verify 22-arbitrage 21-historique",
    "audit89.py 23-limites"
]
PREVIOUS=[
    "voynich_20261028/data/ZL3b-n.txt",
    "voynich_20261028/data/IT2a-n.txt",
    "research/2026-12-12-initiales-masquees/src",
    "research/2026-12-16-repertoire/RESULTATS.json",
    "research/2026-12-08-message-ou-generateur/commun.py",
    "research/2026-12-08-message-ou-generateur/SOURCES_LATIN.json",
    "research/2026-12-08-message-ou-generateur/SOURCES_ITALIEN.json",
    "research/2026-12-08-message-ou-generateur/modele_langue.py",
    "research/2026-12-12-initiales-masquees/resultats/01-inventaire/split.json",
    "research/2026-12-13-signes-aux-espaces/channels.py",
    "research/2026-12-12-unites-de-lecture/references/allen-2026-11-22/register.json.gz",
    "research/2026-12-13-coupures-obligatoires/manuscrit/labels.csv",
    "research/2026-12-13-coupures-obligatoires/manuscrit/extensions.csv"
]


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def files(path):
    return {str(f.relative_to(path)):digest(f) for f in sorted(path.rglob("*")) if f.is_file()}


def sandbox(temp):
    # Mirror the relative imports. No repository writes or links back to result folders.
    dst=temp/"research"/ROOT.name
    dst.mkdir(parents=True)
    for src in ROOT.glob("*.py"):
        shutil.copyfile(src,dst/src.name)
    shutil.copytree(ROOT/"votes",dst/"votes")
    for part in PREVIOUS:
        a,b=ROOT.parents[1]/part,temp/part
        b.parent.mkdir(exist_ok=True,parents=True)
        if a.is_dir():
            shutil.copytree(a,b,ignore=shutil.ignore_patterns("__pycache__"))
        else:
            shutil.copyfile(a,b)
    return dst


def compare(opts,temp):
    import cv2
    import numpy
    import PIL
    import polars
    dst=sandbox(temp)
    env=dict(os.environ,VOYNICH_89=str(opts.sources.resolve()),PYTHONDONTWRITEBYTECODE="1",
             VECLIB_MAXIMUM_THREADS="1",OPENBLAS_NUM_THREADS="1",POLARS_MAX_THREADS="2")
    report=[]
    for num,cmd in enumerate(PLAN):
        args=cmd.split()
        name=next(s for s in args if s.startswith(f"{num:02d}-"))
        print(f"[{num+1}/{len(PLAN)}]",name,flush=True)
        script,*params=args
        reused=opts.stored and num in (2,3)
        if reused:
            shutil.copytree(REF/name,dst/"resultats"/name)
        else:
            flags=["resultats/"+s if s[:2].isdigit() and s[2]=="-" else s for s in params]
            proc=subprocess.run([sys.executable,"-B",script,*flags],env=env,cwd=dst,
                                text=True,stdout=subprocess.PIPE)
            if proc.returncode or opts.verbose:
                print(proc.stdout)
            proc.check_returncode()
        old,new=files(REF/name),files(dst/"resultats"/name)
        if old!=new or not old:
            errors=[k for k in sorted(old.keys()|new.keys()) if old.get(k)!=new.get(k)]
            raise ValueError((name,errors))
        report.append(dict(folder=name,files=len(old),copied=reused))
    allfiles=files(dst/"resultats")
    assert allfiles==files(REF)
    return dict(mode="stored-roster" if opts.stored else "full",
                python=platform.python_version(),architecture=platform.machine(),numpy=numpy.__version__,
                opencv=cv2.__version__,pillow=PIL.__version__,polars=polars.__version__,
                identical=sum(r["files"]for r in report if not r["copied"]),
                reused=sum(r["files"]for r in report if r["copied"]),
                archived=len(allfiles),outputs=allfiles,steps=report,
                inputs="Same pinned files and recorded votes. No new visual ratings.")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sources",type=Path,default=Path(os.getenv("VOYNICH_89",
                   ROOT.parents[2]/"sources-gestes-2026-12-14")))
    p.add_argument("--stored",action="store_true",help="Use the published roster and anchors if the Allen ZIP changed")
    p.add_argument("--verbose",action="store_true")
    p.add_argument("--out",type=Path,help="New JSON file for a machine-readable receipt")
    opts=p.parse_args()
    with tempfile.TemporaryDirectory(prefix="replay-89-") as tmp:
        audit=compare(opts,Path(tmp))
        if opts.out:
            with opts.out.open("x") as f:
                json.dump(audit,f,ensure_ascii=False,indent=2,sort_keys=True)
                f.write("\n")
        print(audit["identical"],"reconstructed and identical,",audit["reused"],"copied.")
