"""Rebuild studies 91–101 into a fresh directory. All source access is offline.

The slower visual comparison in study 90 has its own replay90.py.
Run with assertions. The recorded votes are measured input, not generated here.
"""
from pathlib import Path
from hashlib import sha256
import argparse,sys,os,platform,subprocess,json
import numpy as np
import PIL,cv2
PARENT=Path(__file__).resolve().parents[1]
ALL={
    "90": "2026-12-14-manuscrits-apparentes",
    "91": "2026-12-14-place-du-mot",
    "92": "2026-12-14-autour-des-tiges",
    "93": "2026-12-14-reperes-du-copiste",
    "94": "2026-12-14-trous-du-parchemin",
    "95": "2026-12-14-memoire-du-feuillet",
    "96": "2026-12-14-mots-entre-deux-livres",
    "97": "2026-12-14-deux-bits",
    "98": "2026-12-14-roue-et-colonne",
    "99": "2026-12-14-petite-note-f66r",
    "100": "2026-12-14-quart-de-tour",
    "101": "2026-12-14-alphabet-de-ligne"
}
DIR={int(k):PARENT/v for k,v in ALL.items()}
ENV=os.environ.copy()
ENV.update(PYTHONDONTWRITEBYTECODE="1",VECLIB_MAXIMUM_THREADS="1",OPENBLAS_NUM_THREADS="1")

def replay(stage,work,z3=False):
    src=DIR[stage]
    top=work/str(stage)
    top.mkdir(parents=True)
    out=top/"resultats"
    def proc(*args,write=None,python=True):
        cmd=([sys.executable,"-B"] if python else [])+list(map(str,args))
        print(stage,*cmd[2:],flush=True)
        with (top/"commands.log").open("ab") as log:
            if write is None:
                subprocess.run(cmd,check=True,cwd=src,env=ENV,stdout=log)
            else:
                with write.open("xb") as f:
                    subprocess.run(cmd,check=True,cwd=src,env=ENV,stdout=f)
    if stage==91:
        proc("replay91.py",top/"copy","--images",ENV["YALE_91"],"--fragment",Path(ENV["PLACE_91"])/"favre.gt.zipfrag")
        out=top/"copy"/"resultats"
    elif stage==92:
        proc("tests92.py")
        proc("tauber92.py",write=top/"TAUBER.json")
        assert (top/"TAUBER.json").read_bytes()==(src/"TAUBER.json").read_bytes()
        proc("latin92.py",out/"01-latin")
        proc("calibration92.py",out/"02-calibration")
        proc("targets92.py",out/"03-sites")
    elif stage==93:
        proc("layout93.py",out/"01-layout")
        proc("photos93.py",out/"02-controle")
        proc("bench93.py",out/"03-calibration")
        proc("compare93.py",out/"04-compare")
        proc("pressure93.py","calibrate",out/"05-power")
        proc("pressure93.py","observe",out/"06-pressure")
        proc("extremes93.py",out/"06-pressure/windows.csv")
        proc("ink93.py",out/"07-encre",top/"plates")
        proc("audit93.py","sensitivity",out/"08-audit")
        proc("audit93.py","ink",out/"09-lectures")
        proc("switch93.py","control",out/"10-echange")
        proc("switch93.py","observe",out/"11-echange")
    elif stage==94:
        proc("aperture94.py","control",out/"01-controle")
        proc("aperture94.py","observe",out/"02-observe",out/"01-controle")
        proc("second94.py",out/"03-voyager")
    elif stage==95:
        for g in ("A","B"):
            proc("memory95.py",out/("01-"+g),g)
        proc("observe95.py",out/"02-observe",out)
        proc("possible95.py",out/"03-calibration")
        proc("historical95.py",out/"04-possibles")
        proc("verification95.py",PARENT.parent,"--compare",write=out/"04-possibles/verification.json")
        proc("budget95.py","controls",out/"05-masques")
        proc("budget95.py","observe",out/"06-cout")
        proc("exact95.py",out/"07-exact")
        proc("certificate95.py",out/"07-exact/certificate.csv",write=out/"07-exact/check.json")
        proc("verifier206.py",PARENT.parent)
    elif stage==96:
        proc("conditions96.py",out/"01-controle")
        proc("lines96.py",out/"02-resultats",out/"01-controle")
        proc("evidence96.py",out/"03-traces")
        proc("pages96.py",write=top/"PAGES.json")
        assert (top/"PAGES.json").read_bytes()==(src/"PAGES.json").read_bytes()
    elif stage==97:
        proc("bits97.py",out/"01-bits")
        proc("paths97.py",out/"02-tables")
        proc("transfer97.py",out/"03-test",out/"02-tables")
        proc("witness97.py",out/"04-temoins")
        proc("verifier97.py",PARENT.parent)
    elif stage==98:
        proc("anneau98.py",out)
        proc("cartes98.py",top/"deck")
        proc("lectures98.py",out/"lectures",top/"deck")
        proc("serie98.py",out/"serie")
        proc("verifier98.py","--deck",top/"deck",*(["--z3"] if z3 else []),write=top/"proof.json")
        if z3:
            assert (top/"proof.json").read_bytes()==(src/"CONTROLE.json").read_bytes()
    elif stage==99:
        proc("corpus99.py",top/"index")
        for f in ("sources.csv","cards.csv"):
            assert (top/"index"/f).read_bytes()==(src/f).read_bytes()
        proc("blind99.py",top/"deck")
        proc("audit99.py",out)
    elif stage==100:
        out.mkdir()
        for script,folder in [("angle","01-temoins"),("result","02-yale"),("zones","03-regulier"),
                              ("holdout","04-masque"),("photo","05-photo"),("spaces","06-espaces")]:
            proc(script+"100.py",out/folder)
        proc("verifier100.py",write=top/"proof.json")
        assert (top/"proof.json").read_bytes()==(src/"CONTROLE.json").read_bytes()
    elif stage==101:
        cmd=ENV.get("CXX","c++")
        exe=top/"assignment"
        proc(cmd,"-O3","-std=c++17",src/"assignment.cpp","-o",exe,python=False)
        proc("trial101.py",out/"01-calibration",exe)
        proc("bound101.py",out/"02-bornes",exe)
        proc("verify101.py",write=top/"proof.json")
        assert (top/"proof.json").read_bytes()==(src/"VERIFICATION.json").read_bytes()
    def hashes(path):
        return {str(p.relative_to(path)):sha256(p.read_bytes()).hexdigest()
                for p in sorted(path.rglob("*")) if p.is_file() and not p.name.startswith(".")}
    old,new=hashes(src/"resultats"),hashes(out)
    diff=[p for p in sorted(set(old)|set(new))if old.get(p)!=new.get(p)]
    summary=dict(study=stage,differences=diff,observed=new,passed=bool(old) and not diff)
    (top/"receipt.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(stage,"verified",len(new),"differences",diff,flush=True)
    if not summary["passed"]:
        raise ValueError("Unexpected files or values. Compare files before interpreting.")
    return summary

def run():
    if not __debug__:
        raise SystemExit("Assertions required")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("work",type=Path,help="new directory outside repository")
    p.add_argument("studies",type=int,nargs="*",help="one or more numbers, default 91 to 101")
    p.add_argument("--z3",action="store_true",help="also run z3 on the serial number certificates")
    a=p.parse_args()
    work=a.work.resolve()
    work.mkdir(parents=True,exist_ok=False)
    ids=a.studies or list(range(91,102))
    assert all(91<=i<=101 for i in ids)
    for v in ("YALE_91","PLACE_91","VOYNICH_90"):
        if v in ENV:
            ENV[v]=str(Path(ENV[v]).resolve())
    result=dict(python=platform.python_version(),numpy=np.__version__,pillow=PIL.__version__,opencv=cv2.__version__,
                z3=bool(a.z3 and 98 in ids),studies=[replay(i,work,a.z3) for i in ids])
    (work/"REPLAY.json").write_text(json.dumps(result,indent=2)+"\n")

if __name__=="__main__":
    run()
