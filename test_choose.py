import tempfile
import unittest
from pathlib import Path
from choose import select

class Selection(unittest.TestCase):
    def test_repair(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            (p/"seed.py").write_text("assert True\n")
            for i in range(2,9):
                (p/("seed%d.py"%i)).write_text("x=1\n")
                (p/("test_seed%d.py"%i)).write_text("import unittest\nimport seed%d\nclass T(unittest.TestCase):\n def test_value(self): self.assertEqual(seed%d.x,1)\n"%(i,i))
            (p/"recipe4.json").write_text("[]")
            # Python accepts a UTF-8 BOM in files; use a mixed-indentation failure.
            bad="if True:\n\tx=1\n    y=2\n"
            (p/"seed2.py").write_text(bad)
            result=select(p,"seed2.py")
            self.assertEqual(result["status"],"candidate_passed")
            self.assertEqual((p/"seed2.py").read_text(),bad)
            self.assertEqual(result["authority"],"none")
