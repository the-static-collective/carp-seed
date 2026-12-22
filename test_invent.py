import unittest
from aperture import digest
from invent import synthesize
def contract(fixtures):
    c={"schema":"carp.contract/1","authority":"none","specification":{"input":"int","output":"int","fixtures":[{"input":x,"expected":y} for x,y in fixtures],"max_steps":8,"max_bytes":1000}}
    c["contract_sha256"]=digest(c)
    return c
class Invent(unittest.TestCase):
    def test_synthesis(self):
        c=contract([(-3,10),(0,1),(2,5)])
        r=synthesize(c,c["contract_sha256"])
        self.assertEqual(r["status"],"FIXTURE_MATCH_CANDIDATE")
        self.assertEqual(r["winner"]["program"]["ops"],["square","inc"])
        self.assertEqual(r,synthesize(c,c["contract_sha256"]))
        self.assertEqual(synthesize(c,c["contract_sha256"],max_depth=0)["status"],"NO_MATCH_WITHIN_GRAMMAR")
        self.assertEqual(synthesize(c,c["contract_sha256"],max_candidates=1)["status"],"SEARCH_BUDGET_EXHAUSTED")
        with self.assertRaises(ValueError): synthesize(c,"wrong")
if __name__=="__main__": unittest.main()
