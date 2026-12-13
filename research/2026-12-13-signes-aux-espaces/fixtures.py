"""Fresh hidden-key problems, geometry controls, and adversaries. Not imported by fit solver."""
from __future__ import annotations

import random
from collections import Counter, defaultdict
from itertools import product

from channels import (
    AUTHORS, BITS, LETTRES, PAIRS, PLANS, V_RULES, bits, eligible, joint, lengths, mark,
    packets, plans, select, symbols, take, verify_groups, rule_id, vcode
)
from hidden import ref_index, find_ref

SEED = 13122608


def masks():
    data = {}
    for tr in ("ZL", "IT"):
        src = plans(tr)
        for g in "AB":
            for mode in ("J", "V", "R"):
                q = [packets(lines, mode) for lines in select(g, src)]
                data[mode, tr + "-" + g] = q
    return data


def availability(inputs):
    for (m, p), q in sorted(inputs.items()):
        for part, src in zip(("fit", "test"), q):
            for r in ([None] if m == "J" else [V_RULES[0], V_RULES[4]]):
                lens = lengths(src, r)
                yield dict(mode=m, plan=p, side=part, offset=r[2] if r else "",
                           count=sum(lens), support=sum(bool(n) for n in lens),
                           fifths=sum(max(0, n-4) for n in lens), digest=mark(lens),
                           reader=int(eligible((m, q))))


def allocate(inputs, docs, training):
    ref = [v for t in training.values() for v in t.values()]
    index = ref_index(ref)
    texts = {}
    records = []
    for lang, names in AUTHORS.items():
        for name in names:
            at = 2000
            text = docs[name]
            earlier = set()
            for mode in ("J", "R"):
                for p in PLANS:
                    sides = inputs[mode, p]
                    if not eligible((mode, sides)):
                        continue
                    packed = []
                    for side, part in zip(("fit", "test"), sides):
                        width = sum(lengths(part, None if mode == "J" else V_RULES[0]))
                        skipped = []
                        while True:
                            s = text[at:at+width]
                            if len(s) != width:
                                raise ValueError("Too short: " + name)
                            hit = find_ref(index, ref, s)
                            grains = {s[i:i+80] for i in range(len(s)-79)}
                            if hit is None and not grains & earlier:
                                break
                            skipped.append(at)
                            at += 1000
                        earlier.update(grains)
                        records.append(dict(lang=lang, book=name, mode=mode, plan=p, side=side,
                                            at=at, length=width, skipped=skipped, sha256=mark(s)))
                        packed.append(s)
                        at += width+500
                    texts[lang, name, mode, p] = packed
    return texts, records


def codebook(pool, width, training, rng):
    symbols_ = rng.sample(pool, width)
    counts = Counter(training)
    inventory = {c: [sym] for c, sym in zip(LETTRES, symbols_)}
    for value in symbols_[len(LETTRES):]:
        target = max(LETTRES, key=lambda c: counts[c]/len(inventory[c]))
        inventory[target].append(value)
    inverse = {x: c for c in inventory for x in inventory[c]}
    assert len(inverse) == width and set(inverse.values()) == set(LETTRES)
    return inventory, inverse


def carry_joint(ws, codes):
    """Between-group code. Lengthen singletons only when the two written ends disagree."""
    assert len(ws) == len(codes)+1 and len(codes)
    written, enlarged = [], 0
    for i, w in enumerate(ws):
        start = codes[i-1][-1] if i else codes[i][0]
        end = codes[i][0] if i < len(codes) else start
        if len(w) == 1 and start == end:
            written.append(start)
        else:
            enlarged += int(len(w) == 1)
            carrier = start + ("a" * max(len(w)-2, 0)) + end
            # Adjacent carrier edges such as e and e can merge into a compound.
            # Separate them with the same inert filler used inside long carriers.
            if not verify_groups((carrier,)):
                assert len(carrier) == 2
                carrier = start + "a" + end
                enlarged += int(len(w) >= 2)
            written.append(carrier)
    assert joint(written) == tuple(codes) and verify_groups(written)
    return tuple(written), enlarged


def carry_bits(ws, codes, rule):
    pol, side, shift = rule
    slots = [(i, j, BITS[x][0]) for i, w in enumerate(ws) for j, x in enumerate(w) if x in BITS]
    chosen = (slots if side == "L" else slots[::-1])[shift:]
    out = [list(w) for w in ws]
    assert len(codes) == len(chosen)//5
    for n, c in enumerate(codes):
        for k in range(5):
            i, j, family = chosen[n*5+k]
            b = ((c >> (4-k)) & 1) ^ ((pol >> family) & 1)
            out[i][j] = PAIRS[family][b]
    written = tuple("".join(row) for row in out)
    assert vcode(bits(written), rule) == tuple(codes) and verify_groups(written)
    return written, 0


def hide(parts, texts, mode, size, seed, rule):
    rng = random.Random(seed)
    pool = [a+"|"+b for a in "ylnrmosdka" for b in "oqdktapsyl"] if mode == "J" else list(range(32))
    inv, solution = codebook(pool, size, texts[0], rng)
    total = 0
    fabric, references, encoded, changed = [], [], [], []
    for part, text in zip(parts, texts, strict=True):
        plain = take(text, lengths(part, rule))
        constructed = []
        seq = []
        moves = 0
        for (loc, hand, ws), row in zip(part, plain, strict=True):
            c = tuple(rng.choice(inv[x]) for x in row)
            new, wider = carry_joint(ws, c) if mode == "J" else carry_bits(ws, c, rule)
            delta = sum(a != b for w, v in zip(ws, new) for a,b in zip(w, v)) + wider
            moves += delta
            constructed.append((loc, hand, new))
            total += wider
            seq.append(c)
        assert symbols(constructed, rule) == seq
        assert ["".join(solution[x] for x in ss) for ss in seq] == plain
        fabric.append(constructed)
        references.append(plain)
        encoded.append(seq)
        changed.append(moves)
    meta = dict(seed=seed, table=mark(solution), true_rule=rule_id(rule) if rule else "J",
                carrier=mark(fabric), longer=total, changed=changed, input_hash=mark(encoded),
                output_hash=mark(references))
    return fabric, references, encoded, solution, meta


def fixed_tests(texts, data):
    serial = 0
    for (lang, name, m, p), truth in sorted(texts.items()):
        sizes = [22, 48, 96] if m == "J" else [22, 32]
        for size in sizes:
            for n in range(1 if m == "J" else 2):
                serial += 1
                # The four carriers in a language deliberately cover the four polarities.
                pol = 2*AUTHORS[lang].index(name)+n
                shift = (2*PLANS.index(p)+pol+size) % 5
                rule = (pol, "LR"[n], shift) if m != "J" else None
                label = f"{m}-{p}-{name}-{size}-{n}"
                meta = dict(id=label, lang=lang, source=name, mode=m, plan=p, width=size, trial=n)
                a = hide(data[m, p], truth, m, size, SEED+serial, rule)
                yield meta, rule, a


def randomize_variants(data, rng):
    """Keep family, hand, and both original word-internal neighbors, including edge flags."""
    groups = defaultdict(list)
    changed = [[list(w) for w in ws] for _, _, ws in data]
    for i, (_, hand, ws) in enumerate(data):
        for j, w in enumerate(ws):
            for k, sign in enumerate(w):
                if sign not in BITS:
                    continue
                context = (hand, BITS[sign][0], w[k-1] if k else "^",
                           w[k+1] if k+1 < len(w) else "$")
                groups[context].append((i, j, k, sign))
    moved = 0
    for positions in groups.values():
        val = [q[-1] for q in positions]
        rng.shuffle(val)
        for (i, j, k, x), y in zip(positions, val, strict=True):
            changed[i][j][k] = y
            moved += int(x != y)
    return [(loc, h, tuple("".join(w) for w in ws))
            for (loc, h, _), ws in zip(data, changed, strict=True)], moved


def shuffle(seq, seed):
    rng = random.Random(seed)
    return [tuple(rng.sample(c, len(c))) for c in seq]
