import unittest
from seed7 import plan

class Planning(unittest.TestCase):
    def test_minimum(self):
        offers={"LOGIC":{"cost":2,"provides":["infer"]},"WITNESS":{"cost":1,"provides":["compare"]},"SEED":{"cost":5,"provides":["infer","compare"]}}
        result=plan(["infer","compare"],offers,3)
        self.assertEqual(result["profile"],["LOGIC","WITNESS"])
        self.assertEqual(result["cost"],3)
        self.assertEqual(plan(["infer","compare"],offers,2)["status"],"unresolved")
        self.assertEqual(plan(["infer","compare"],dict(reversed(list(offers.items()))),3),result)
        self.assertEqual(plan(["unknown"],offers,99)["status"],"unresolved")
