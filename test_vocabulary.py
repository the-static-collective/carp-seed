import os,subprocess,tempfile,unittest
from pathlib import Path
class Vocabulary(unittest.TestCase):
 def test_native(self):
  with tempfile.TemporaryDirectory() as d:
   exe=Path(d)/"vocab"
   subprocess.run([os.environ.get("CARP_CC","cc"),str(Path(__file__).with_name("vocabulary.c")),"-o",str(exe)],check=True,timeout=30)
   for a in (-1000000,0,1,1000000):
    for b in (-1000000,0,1,1000000):
     for op,expected in [("eq",int(a==b)),("lt",int(a<b)),("min",min(a,b)),("max",max(a,b)),("if-lt",7 if a<b else -3)]:
      args=[str(exe),op,str(a),str(b)]+(["7","-3"] if op=="if-lt" else [])
      self.assertEqual(int(subprocess.check_output(args,timeout=5)),expected)
   for a in (0,1):
    for b in (0,1):
     for op,expected in [("and",a&b),("or",a|b)]:
      self.assertEqual(int(subprocess.check_output([str(exe),op,str(a),str(b)],timeout=5)),expected)
   self.assertEqual(subprocess.run([str(exe),"and","2","1"],timeout=5).returncode,2)
