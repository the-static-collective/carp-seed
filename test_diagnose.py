import unittest
from diagnose import classify
class Diagnosis(unittest.TestCase):
    def test_classification(self):
        self.assertEqual(classify("AssertionError",1),"behavior")
        self.assertEqual(classify("SyntaxError",1),"syntax")
        self.assertEqual(classify("unknown",1),"unresolved")
        self.assertEqual(classify("AssertionError",0),"passed")
