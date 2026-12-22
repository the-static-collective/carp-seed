import unittest
from mend import propose,digest

class Mend(unittest.TestCase):
    def test_bom(self):
        parent="\ufeffx = 1\n"
        candidates=propose(parent,"seed2.py")
        self.assertEqual(len(candidates),1)
        self.assertEqual(candidates[0]["source"],"x = 1\n")
        self.assertEqual(candidates[0]["parent_sha256"],digest(parent))
        self.assertEqual(propose(parent,"seed2.py",0),[])
    def test_boundaries(self):
        self.assertEqual(propose("x = 1\n","seed2.py"),[])
        self.assertEqual(propose("x = (","seed2.py"),[])
        with self.assertRaises(ValueError):
            propose("x = (","test_seed2.py")
