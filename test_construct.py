import os,subprocess,tempfile,unittest
from pathlib import Path
class Construct(unittest.TestCase):
 def test_construct(self):
  cc=os.environ.get("CARP_CC","cc")
  with tempfile.TemporaryDirectory() as d:
   p=Path(d); exe=p/"construct"
   def build(s,t):subprocess.run([cc,str(s),"-o",str(t)],check=True,timeout=30)
   build(Path(__file__).with_name("construct.c"),exe)
   specs=[("add","int","int",lambda a,b:a+b),("sub","int","int",lambda a,b:a-b),("mul","int","int",lambda a,b:a*b),("eq","int","bool",lambda a,b:a==b),("lt","int","bool",lambda a,b:a<b),("and","bool","bool",lambda a,b:bool(a and b)),("or","bool","bool",lambda a,b:bool(a or b)),("min","int","int",min),("max","int","int",max)]
   for op,inp,out,fn in specs:
    args=[str(exe),op,inp,out]
    source=subprocess.check_output(args,timeout=5)
    self.assertEqual(source,subprocess.check_output(args,timeout=5))
    (p/"child.c").write_bytes(source);build(p/"child.c",p/"child")
    values=(0,1) if inp=="bool" else (-4,0,7)
    for a in values:
     for b in values:
      self.assertEqual(subprocess.check_output([str(p/"child"),str(a),str(b)],text=True,timeout=5).strip(),str(fn(a,b)).lower())
    if inp=="bool":self.assertEqual(subprocess.run([str(p/"child"),"2","1"],timeout=5).returncode,2)
    if op=="mul":self.assertEqual(subprocess.run([str(p/"child"),"1000000","1000000"],timeout=5).returncode,2)
   for args in [("add","bool","int"),("lt","int","int"),("unknown","int","int")]:
    run=subprocess.run([str(exe),*args],capture_output=True,timeout=5)
    self.assertEqual((run.returncode,run.stdout),(2,b""))
