import os,subprocess,tempfile,unittest
from pathlib import Path
class Infer(unittest.TestCase):
 def test_fixed_point(self):
  with tempfile.TemporaryDirectory() as d:
   exe=Path(d)/"infer"
   subprocess.run([os.environ.get("CARP_CC","cc"),str(Path(__file__).with_name("infer.c")),"-o",str(exe)],check=True,timeout=30)
   facts={(0,0,1),(0,1,2),(0,2,3),(1,3,4)}
   rules=[(2,0,1),(2,0,2),(0,0,0)]
   expected=set(facts)
   while True:
    new={(h,x,z) for h,l,r in rules for p,x,y in expected for q,w,z in expected if p==l and q==r and y==w}
    if new<=expected:break
    expected|=new
   tokens=[str(x) for f in sorted(facts) for x in ("fact",*f)]+[str(x) for rule in rules for x in ("rule",*rule)]
   for p in range(3):
    for a in range(5):
     for b in range(5):
      actual=subprocess.check_output([str(exe),str(p),str(a),str(b),*tokens],text=True,timeout=5).strip()
      self.assertEqual(actual,str((p,a,b) in expected).lower())
   for bad in [["rule","8","0","0"],["fact","0","16","0"],["rule","0","0"],["unknown","0","0","0"]]:
    self.assertEqual(subprocess.run([str(exe),"0","0","0",*bad],capture_output=True,timeout=5).returncode,2)
