import unittest
from datetime import date
from claim_flags import flag

def c(i, code="X", fils=100, day=1, provider="A", member="M"):
    return {"id": i, "member": member, "provider": provider, "day": date(2026, 1, day), "code": code, "fils": fils}

def rules(claims): return [f[1] for f in flag(claims)]

class Tests(unittest.TestCase):
    def test_duplicate(self): self.assertEqual(rules([c(1), c(2)]), ["duplicate"])
    def test_other_member_is_not_duplicate(self): self.assertEqual(rules([c(1), c(2, member="N")]), [])
    def test_unbundled(self):
        self.assertEqual(rules([c(1, "LAB-CHOL", 4000), c(2, "LAB-HDL", 4000), c(3, "LAB-TRIG", 4000)]), ["unbundled"])
    def test_too_soon(self):
        self.assertEqual(rules([c(1, "LAB-HBA1C"), c(2, "LAB-HBA1C", day=10)]), ["too_soon"])
    def test_price_outlier(self):
        lines = [c(i, fils=500, provider="A", member=str(i)) for i in range(3)]
        lines += [c(i, fils=100, provider="B", member=str(i)) for i in range(3, 6)]
        self.assertEqual(rules(lines), ["price_outlier"])

if __name__ == "__main__": unittest.main()
