"""Transcribe the public plots used for the BPE cross-check. No BPE fitting."""
from pathlib import Path
from hashlib import sha256
import json,os
root=Path(os.environ['PLACE_91'])/'tauber'
hashes={'curves':'63f4f25315e4dda53537ec9f22d2a948b9489cc39dce1692529c03bd382f4e99',
        'merge_counts':'d6b4c9206d907d251e8809417015954f0e094b459bb5d05743dd1d617cfb28d7',
        'slot_merges':'df336ebac95c4e12e6139fb2826164b1d97ee4c584506ae841c450919a8b967a'}
def load(name):
    b=(root/(name+'.json')).read_bytes()
    assert sha256(b).hexdigest()==hashes[name]
    return json.loads(b)
curves=load('curves')
counts=load('merge_counts')
v=curves['Voynich']
s=load('slot_merges')['Voynich']['merges']
x,=[r for r in counts['highlighted'] if r['name']=='*** VOYNICH ***']
a,b=x['counts'],counts['percentiles']['p95']
assert len(v)==200 and v[-1]==x['ratio']
assert [r['step'] for r in s]==list(range(1,31))
assert [r['count'] for r in s]==a[:30]
print(json.dumps(dict(sha256=hashes,
    ratio={label:{i:y[i-1] for i in (1,50,154,200)}for label,y in curves.items()},
    first_below_035=next(i for i,w in enumerate(v,1) if w<.35),
    steps_above_p95=[i for i,(l,r)in enumerate(zip(a,b,strict=True),1)if l>r],
    counts_and_p95={i:[a[i-1],b[i-1]] for i in (1,16,17,50)},
    first_natural_group_size=len(counts['languages']),
    first_pairs=[r['pair'] for r in s[:9]]),indent=2))
