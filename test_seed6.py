import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from seed6 import differentiate

class Differentiation(unittest.TestCase):
    def test_profiles(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"child.py"
            source,receipt=differentiate(["LOGIC","WITNESS"])
            self.assertEqual((source,receipt),differentiate(["WITNESS","LOGIC"]))
            p.write_text(source+"\nassert logic([('true','b'),('false','c')]) == ['b']\nassert witness([3,3])\nassert not witness([3,4])\n")
            subprocess.run([sys.executable,"-I",str(p)],check=True,timeout=10)
            source,_=differentiate(["LEX","HEARTH","FORGE","SEED"])
            p.write_text(source+"\nassert lex(['HELLO']) == ['hello']\nassert hearth({'water':1,'flour':2})['product']=='dough'\nassert forge('add').startswith('def calculate')\nassert seed(['b','a','b'])==['a','b']\n")
            subprocess.run([sys.executable,"-I",str(p)],check=True,timeout=10)
        with self.assertRaises(ValueError):
            differentiate(["UNKNOWN"])
