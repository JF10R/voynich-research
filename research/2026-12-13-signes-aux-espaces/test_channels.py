"""Pre-transfer controls including detection of broken certificates."""
import unittest
import copy
from itertools import product
from random import Random

from channels import (PAIRS, V_RULES, BITS, bits, counts_v, errors, joint, vcode, select, plans,
                      mark, take, to_units, packets, lengths, eligible, verify_groups)
from cuts import certificate, exhaustive, toy_checks, cut_count
from fixtures import carry_joint, carry_bits, hide, shuffle
from verify import verify
from reader import compare
from calibrate import decide


class Verification(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(joint(tuple(to_units(x, "ZL") for x in ("dar","qokedy","chedy"))),
                         ("r|q", "y|C"))
        self.assertEqual(bits(tuple(to_units(x, "ZL") for x in ("ckhcthk","ds","chsh"))),
                         tuple("kdsCS"))
        self.assertEqual(vcode(tuple("kdsCSt"), (0, "L", 0)), (5,))
        self.assertEqual(vcode(tuple("kdsCSt"), (0, "R", 1)), (20,))
        self.assertEqual(vcode(tuple("kdsCSt"), (1, "L", 0)), (21,))

    def test_writing(self):
        for a in ("l|k", "y|q", "r|o"):
            for b in ("k|k", "y|o"):
                written, n = carry_joint(("a","o","e"), (a, b))
                self.assertEqual(n, int(a[-1] != b[0]))
                self.assertEqual(joint(written), (a, b))
        for rule in V_RULES:
            for value in range(32):
                ws = ("kay","odCtyS","dtsokdyS")
                n = (len(bits(ws))-rule[2])//5
                new, _ = carry_bits(ws, [value]*n, rule)
                self.assertEqual(vcode(bits(new), rule), (value,)*n)
                self.assertEqual(tuple(map(len, ws)), tuple(map(len, new)))

    def test_compound_edges(self):
        ws, longer = carry_joint(("ooo", "ab", "ooo"), ("y|e", "e|q"))
        self.assertEqual(ws[1], "eae")
        self.assertEqual(longer, 1)
        self.assertEqual(joint(ws), ("y|e", "e|q"))
        self.assertTrue(verify_groups(ws))

    def test_capacity(self):
        for n in (22, 26, 32):
            items = [list(range(n-1)), list(range(n))]
            self.assertEqual(errors(counts_v(items), n), 0)
            self.assertEqual(errors(counts_v(items), n-1), 1)
        self.assertEqual(errors([2]*32), 20)

    def test_proof(self):
        self.assertEqual(toy_checks()["n"], 67)
        rng = Random(871)
        for n in range(1, 13):
            s = [[rng.randrange(n) for _ in range(rng.randint(0, 14))] for j in range(6)]
            cert = certificate(s)
            ub = verify(s, cert)
            self.assertLessEqual(exhaustive(s), ub)
            self.assertLessEqual(cert["changes"], exhaustive(s))
        broken = copy.deepcopy(cert)
        broken["diagonal"][0] -= 1
        with self.assertRaises(AssertionError):
            verify(s, broken)
        broken = copy.deepcopy(cert)
        broken["upper"] -= 1
        with self.assertRaises(AssertionError):
            verify(s, broken)

    def test_contradiction(self):
        # The first synthetic joint must map to both a vowel and a nonvowel.
        seq = [joint(("ay", "qay", "qa"))]
        self.assertLess(verify(seq, certificate(seq)), cut_count(["ba"], set("a")))

    def test_deletion(self):
        for small in product("ab", repeat=6):
            original = cut_count([small], set("a"))
            for mask in product((0, 1), repeat=6):
                w = "".join(c for c, m in zip(small, mask) if m)
                self.assertLessEqual(cut_count([w], set("a")), original)

    def test_unknowns(self):
        r = compare([["a","b"],["z"],[]], {"a":"a","b":"b"}, ["ab","d","ee"])
        self.assertEqual(r["correct"], 2)
        self.assertEqual(r["at_risk"], 5)
        self.assertEqual(r["whole"], 0)
        self.assertEqual(r["intact_rows"], 1)

    def test_gate(self):
        p = dict(plan="IT-A", lang="latin", mode="J", width=48, calls=1, accuracy=.90)
        n = dict(plan="*", lang="latin", mode="J", calls=0)
        self.assertEqual(decide([p,p],[n],{})[0]["passed"], 1)
        self.assertEqual(decide([p,p],[n],{"J-IT-A-copy-short":1})[0]["passed"], 0)
        self.assertEqual(decide([p,p],[dict(n, calls=1)],{})[0]["passed"], 0)
        self.assertEqual(decide([p,dict(p,accuracy=.8999)],[n],{})[0]["passed"], 0)


if __name__ == "__main__":
    unittest.main()
