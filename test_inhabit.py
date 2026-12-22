import os
import subprocess
import tempfile
import unittest
from pathlib import Path

class Inhabit(unittest.TestCase):
    def test_native_constructor(self):
        cc=os.environ.get("CARP_CC","cc")
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            constructor=p/"constructor"
            subprocess.run([cc,str(Path(__file__).with_name("inhabit.c")), "-o",str(constructor)],check=True,timeout=30)
            for op,left,right,expected in [("add","a","b",lambda a,b:a+b),("sub","b","a",lambda a,b:b-a),("mul","a","-3",lambda a,b:-3*a)]:
                source=subprocess.check_output([str(constructor),op,left,right],timeout=5)
                (p/"child.c").write_bytes(source)
                subprocess.run([cc,str(p/"child.c"),"-o",str(p/"child")],check=True,timeout=30)
                for a,b in [(-1000000,1000000),(0,0),(4,7),(1000000,-1000000)]:
                    self.assertEqual(int(subprocess.check_output([str(p/"child"),str(a),str(b)],timeout=5)),expected(a,b))
            bad=subprocess.run([str(constructor),"add","a;bad","b"],capture_output=True,timeout=5)
            self.assertEqual(bad.returncode,2)
            self.assertEqual(bad.stdout,b"")
