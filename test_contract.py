import unittest
from aperture import digest
from question import discriminate
from contract import freeze,assess
class Contract(unittest.TestCase):
    def test_contract(self):
        models=["a","b"]
        e=[{"id":"x","cost":1,"predictions":{"a":"0","b":"1"}}]
        q={"schema":"carp.question/1","authority":"none","models":models,"candidate_experiments":e,"plan":discriminate(models,e)}
        q["receipt_sha256"]=digest(q)
        s={"input":"int","output":"bool","fixtures":[{"input":0,"expected":False},{"input":1,"expected":True}],"max_steps":100,"max_bytes":1000,"witness":"synthetic independent oracle proposal"}
        c=freeze(q,s)
        self.assertEqual(assess(c,[{"input":0,"actual":False},{"input":1,"actual":True}])["status"],"DECLARED_FIXTURES_MATCH")
        self.assertEqual(assess(c,[{"input":0,"actual":0},{"input":1,"actual":True}])["status"],"COUNTEREXAMPLE")
        s["fixtures"][0]["expected"]=True
        self.assertFalse(c["specification"]["fixtures"][0]["expected"])
        c["specification"]["fixtures"][0]["expected"]=True
        with self.assertRaises(ValueError): assess(c,[])
if __name__=="__main__": unittest.main()
