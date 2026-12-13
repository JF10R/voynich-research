"""Exhaustive reference tests and adversaries on tiny alphabets with visible word breaks."""
from itertools import chain, combinations, product
import unittest

from extension import steps
from hull import hull, solution, candidate_unit, cutset
from inspect_code import check, decodable, instant


def strings(n):
    return ["".join(p) for k in range(1,n+1) for p in product("ab",repeat=k)]


def sets(words, k):
    return chain.from_iterable(combinations(words,j) for j in range(1,k+1))


def manual(code):
    """All nonempty products of length up to three, independently of segmentation code."""
    seq={}
    for size in (1,2,3):
        for v in product(code,repeat=size):
            s="".join(v)
            if len(s)>3:
                continue
            assert s not in seq
            seq[s]={len("".join(v[:i])) for i in range(1,len(v))}
    return seq


def exhaustive():
    universe=strings(3)
    tables=[]
    by_mode={"free":[],"prefix":[],"suffix":[]}
    for code in sets(universe,len(universe)):
        if decodable(code):
            parts=manual(code)
            by_mode["free"].append(parts)
            if instant(code):
                by_mode["prefix"].append(parts)
                tables.append((set(code),set(parts)))
            if instant(code,True):
                by_mode["suffix"].append(parts)
    # A longer code cannot occur in a word of this population.
    examples=samples=attempts=accepted=0
    for sample in sets(universe,3):
        for mode,index in by_mode.items():
            cert=hull(sample,mode)
            solution_=solution(cert["base"],sample)
            check(sample,cert,solution_)
            compatible=[r for r in index if all(w in r for w in sample)]
            assert compatible
            for w in sample:
                cuts=set.intersection(*(r[w] for r in compatible))
                assert cuts==cutset(solution_[w])
                examples+=1
            samples+=1
        selected=[book for book,ws in tables if all(w in ws for w in sample)]
        for fixed,denied in (((),()),(("ab",),()),(("aa","b"),()),((),("a",)),(("ba",),("ab",))):
            for capacity in (1,2,3):
                trial=steps(sample,fixed,forbid=denied,capacity=capacity)
                legit=[c for c in selected if len(c)<=capacity and c.issuperset(fixed) and c.isdisjoint(denied)]
                assert trial["status"]==("yes" if legit else "no")
                if legit:
                    assert set(trial["codes"]) in legit
                    accepted+=1
                attempts+=1
    return dict(sets={k:len(v) for k,v in by_mode.items()},samples=samples,words=examples,
                extensions=attempts,accepted=accepted)


class Tests(unittest.TestCase):
    def test_noninstant(self):
        code=["a","ab","bb","c","dc","dd"]
        self.assertTrue(decodable(code))
        for k in (True,False):
            self.assertFalse(instant(code,k))
        self.assertEqual(check(code,hull(code)),6)
        self.assertEqual(set(hull(["a","ab","bb"])["base"]),{"a","ab","bb"})
        self.assertFalse(decodable(["a","ab","bc","c"]))

    def test_delay_and_chain(self):
        q=["abc","a","bcd","de","e"]
        self.assertEqual(set(hull(q)["base"]),{"a","bc","d","e"})
        for m in ("free","prefix","suffix"):
            v=hull(q,m)
            self.assertEqual(check(q,v),4)
            self.assertEqual(solution(v["base"],["abe"])["abe"],None)
            self.assertEqual(candidate_unit(v["base"],"bc",m)[0],("bc",))
            self.assertEqual(candidate_unit(v["base"],"abc",m)[0],("a","bc"))

    def test_false_certificate(self):
        q=["a","ab","bc","c"]
        cert=hull(q)
        cert["steps"][0]["x"]=["w"]
        with self.assertRaises(AssertionError):
            check(q,cert)
        with self.assertRaises(AssertionError):
            check(q,dict(mode="free",steps=[],base=q))

    def test_extension(self):
        self.assertEqual(steps(["acac","aa"],["ac"])["status"],"yes")
        self.assertEqual(steps(["acac","a"],["ac"])["status"],"no")
        self.assertEqual(steps(["abbabb"],["a"],capacity=2)["status"],"yes")
        self.assertEqual(steps(["abbabb"],["a"],capacity=1)["status"],"no")
        self.assertEqual(steps(["abbabb"],["a"],budget=1)["status"],"unresolved")

    def test_extension_forced(self):
        self.assertEqual(steps(["abc"],["a"],forbid=("b","bc"))["status"],"no")
        self.assertEqual(steps(["abc"],["a"],required=("bc",),capacity=2)["status"],"yes")
        self.assertEqual(steps(["abc"],["a"],required=("ab",))["status"],"no")
        self.assertEqual(steps(["abc"],["a"],required=("b",),capacity=2)["status"],"no")

    def test_overlap(self):
        from hull import at_offset
        sample=["ai","ii","aiii"]
        code=hull(sample,"suffix")["base"]
        self.assertEqual(set(code),{"ai","ii"})
        self.assertEqual(solution(code,sample)["aiii"],("ai","ii"))
        self.assertEqual(candidate_unit(code,"ii","suffix")[0],("ii",))
        self.assertEqual(cutset(("ai","ii")),{2})
        self.assertTrue(at_offset(["abc"],"abc","b",1,"free"))
        self.assertFalse(at_offset(["aaa"],"aaa","aa",0,"free"))

    def test_bad_ambiguity(self):
        self.assertEqual(set(hull(["ab","ba"])["base"]),{"ab","ba"})
        self.assertEqual(set(hull(["aa","aaa"])["base"]),{"a"})
        self.assertEqual(set(hull(["aa","aaaa"])["base"]),{"aa"})
        self.assertEqual(set(hull(["a","ab","bc","c"])["base"]),{"a","b","c"})

    def test_tiny(self):
        x=exhaustive()
        self.assertEqual(x["samples"],1407)
        self.assertEqual(x["extensions"],7035)


if __name__=="__main__":
    unittest.main()
