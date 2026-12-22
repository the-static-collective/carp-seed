import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from embody import emit

class Embody(unittest.TestCase):
    def test_native(self):
        cc=os.environ.get("CARP_CC","cc")
        if not shutil.which(cc):
            self.fail("native compiler required for acceptance")
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            (p/"child.c").write_text(emit({"expression":["add",["mul","a",2],"b"]}))
            subprocess.run([cc,str(p/"child.c"),"-o",str(p/"child")],check=True,timeout=30)
            for a in (-1000000,-20,0,20,1000000):
                for b in (-1000000,0,1000000):
                    result=subprocess.check_output([str(p/"child"),str(a),str(b)],text=True,timeout=5)
                    self.assertEqual(int(result),2*a+b)
            self.assertEqual(subprocess.run([str(p/"child"),"1000001","0"],timeout=5).returncode,2)
    def test_bounds(self):
        with self.assertRaises(ValueError):
            emit({"expression":["mul",["mul","a","b"],["mul","a","b"]]})
        with self.assertRaises(ValueError):
            emit({"expression":["exec","a","b"]})
