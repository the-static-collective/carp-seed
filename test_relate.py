import os,subprocess,tempfile,unittest
from pathlib import Path
class Relate(unittest.TestCase):
 def test_relation(self):
  with tempfile.TemporaryDirectory() as d:
   exe=Path(d)/"relate"
   subprocess.run([os.environ.get("CARP_CC","cc"),str(Path(__file__).with_name("relate.c")),"-o",str(exe)],check=True,timeout=30)
   edges=[(0,1),(1,2),(2,0),(2,3),(5,6)]
   flat=[str(x) for pair in edges for x in pair]
   for a in range(7):
    seen=set(); pending=[b for x,b in edges if x==a]
    while pending:
     n=pending.pop()
     if n in seen:continue
     seen.add(n);pending.extend(y for x,y in edges if x==n)
    for b in range(7):
     for op,expected in [("edge",(a,b) in edges),("reach",b in seen)]:
      self.assertEqual(subprocess.check_output([str(exe),op,str(a),str(b),*flat],text=True,timeout=5).strip(),str(expected).lower())
   for args in [["reach","64","0"],["reach","0","1","2"],["bad","0","1"]]:
    self.assertEqual(subprocess.run([str(exe),*args],capture_output=True,timeout=5).returncode,2)
