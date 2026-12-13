"""Inputs common to the last study, with no model fit or manuscript analysis at import."""
from pathlib import Path
from collections import Counter
from itertools import product
import sys

HERE=Path(__file__).resolve().parent
PREVIOUS=HERE.parent/"2026-12-13-signes-aux-espaces"
sys.path.insert(0,str(PREVIOUS))
from channels import (BASE, FRESH, MORE, LETTRES, ROOT, mark, digest, normaliser, read_csv, rows,
                      save, results, check_pin, plans, select, clean)

MODES=("free","prefix","suffix")
ATOMS=("ch","sh","ckh","cth","cfh","cph","ee","eee","ii","iii","qo","or")
FIXED=("a","t","y","l","o","ch","r","d","p")
BOOKS={
    "falcandus":("latin","falcandus.txt","37ab64f107799d8588224e87e29d3079c47e9d84018af1241c3d084863011d05"),
    "falcone":("latin","falcone.txt","c4dda4f5b749a4ea3630b7b377dd88e7a59360d0ffaf68ad97ca363bb910bb79"),
    "villani":("italien","pg69898.txt","a5e31c4a5013263f405d023d4fd8a3fcdf0c733d379d2ef3b9fc38605f6c629d"),
    "graf2":("italien","pg61542.txt","b37a7cab9d342cb0d8432f91fa3c510eaa6240d54954e4bd554f23dffa5269aa"),
}


def packetize(lines):
    return [line[i:i+10] for line in lines for i in range(0,len(line),10)]


def units(parts, code):
    return [tuple(x for w in block for x in (code[w] or ("?",))) for block in parts]
