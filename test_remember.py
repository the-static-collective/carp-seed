import os,subprocess,tempfile,unittest
from pathlib import Path
class Remember(unittest.TestCase):
 def test_record(self):
  with tempfile.TemporaryDirectory() as d:
   exe=Path(d)/"remember"
   subprocess.run([os.environ.get("CARP_CC","cc"),str(Path(__file__).with_name("remember.c")),"-o",str(exe)],check=True,timeout=30)
   hashes=[c*64 for c in "abcd"]
   args=[str(exe),"lt","int","bool",*hashes]
   expected=("CARP-ANCESTRY/1\noperation=lt\ninput=int\noutput=bool\n"+"".join(k+"="+v+"\n" for k,v in zip(("parent","constructor","source","observation"),hashes))+"authority=none\n").encode()
   self.assertEqual(subprocess.check_output(args,timeout=5),expected)
   self.assertEqual(subprocess.check_output(args,timeout=5),expected)
   for index,value in [(1,"unknown"),(2,"bool"),(3,"int"),(4,"A"*64),(5,"a"*63),(6,"g"*64),(7,"a"*64+"\nextra")]:
    bad=args.copy();bad[index]=value
    p=subprocess.run(bad,capture_output=True,timeout=5)
    self.assertEqual((p.returncode,p.stdout),(2,b""))
