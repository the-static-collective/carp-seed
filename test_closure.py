import hashlib,os,shutil,subprocess,tempfile,unittest
from pathlib import Path
class Closure(unittest.TestCase):
 def test_assembly(self):
  cc=shutil.which(os.environ.get("CARP_CC","cc")); sha=shutil.which("sha256sum")
  self.assertTrue(cc and sha)
  root=Path(__file__).resolve().parent
  with tempfile.TemporaryDirectory() as d:
   p=Path(d); exe=p/"closure"
   subprocess.run([cc,str(root/"closure.c"),"-o",str(exe)],check=True,timeout=30)
   out=p/"built"
   subprocess.run([str(exe),str(root/"closure26.recipe"),str(root),cc,str(out)],check=True,timeout=90)
   digest=lambda b:hashlib.sha256(b).hexdigest()
   ctor=digest((out/"construct").read_bytes())
   source=subprocess.check_output([str(out/"construct"),"lt","int","bool"],timeout=5)
   record=subprocess.check_output([str(out/"remember"),"lt","int","bool","a"*64,ctor,digest(source),"b"*64],timeout=5)
   (p/"record").write_bytes(record)
   subprocess.run([str(out/"replay"),str(p/"record"),"a"*64,ctor,str(out/"construct"),sha,cc,str(p/"restored")],check=True,timeout=30)
   self.assertEqual((p/"restored"/"child.c").read_bytes(),source)
   for a,b in [(4,7),(7,4),(0,0)]:
    self.assertEqual(subprocess.check_output([str(p/"restored"/"child"),str(a),str(b)],text=True,timeout=5).strip(),str(a<b).lower())
   (p/"bad").write_text("CARP-CLOSURE/1\nBUILD unknown\n")
   self.assertEqual(subprocess.run([str(exe),str(p/"bad"),str(root),cc,str(p/"rejected")],timeout=5).returncode,2)
   self.assertFalse((p/"rejected").exists())
