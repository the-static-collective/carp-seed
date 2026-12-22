import os
import subprocess
import tempfile
import unittest
from pathlib import Path

class Germinate(unittest.TestCase):
    def test_lineage(self):
        cc=os.environ.get("CARP_CC","cc")
        root=Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            def build(src,out):
                subprocess.run([cc,str(src),"-o",str(out)],check=True,timeout=30)
            build(root/"germinate.c",p/"seed")
            for name,ops,op,expected in [("A",["add"],"add",11),("B",["mul"],"mul",28)]:
                source=subprocess.check_output([str(p/"seed"),str(root/"inhabit.c"),*ops],timeout=5)
                (p/(name+".c")).write_bytes(source)
                build(p/(name+".c"),p/name)
                bad=subprocess.run([str(p/name),"sub","a","b"],capture_output=True,timeout=5)
                self.assertEqual((bad.returncode,bad.stdout),(2,b""))
                child=subprocess.check_output([str(p/name),op,"a","b"],timeout=5)
                (p/"child.c").write_bytes(child)
                build(p/"child.c",p/"child")
                self.assertEqual(int(subprocess.check_output([str(p/"child"),"4","7"],timeout=5)),expected)
