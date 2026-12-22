import hashlib,os,shutil,subprocess,tempfile,unittest
from pathlib import Path
class Replay(unittest.TestCase):
 def test_replay(self):
  cc=shutil.which(os.environ.get("CARP_CC","cc"));sha=shutil.which("sha256sum")
  self.assertTrue(cc and sha)
  root=Path(__file__).resolve().parent
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)
   for n in ("construct","remember","replay"):
    subprocess.run([cc,str(root/(n+".c")),"-o",str(p/n)],check=True,timeout=30)
   digest=lambda b:hashlib.sha256(b).hexdigest()
   ctor=digest((p/"construct").read_bytes());parent="a"*64
   source=subprocess.check_output([str(p/"construct"),"lt","int","bool"],timeout=5)
   record=subprocess.check_output([str(p/"remember"),"lt","int","bool",parent,ctor,digest(source),"b"*64],timeout=5)
   (p/"record").write_bytes(record)
   args=[str(p/"replay"),str(p/"record"),parent,ctor,str(p/"construct"),sha,cc]
   subprocess.run([*args,str(p/"restored")],check=True,timeout=30)
   self.assertEqual((p/"restored"/"child.c").read_bytes(),source)
   for a,b in [(4,7),(7,4),(0,0)]:
    self.assertEqual(subprocess.check_output([str(p/"restored"/"child"),str(a),str(b)],text=True,timeout=5).strip(),str(a<b).lower())
   (p/"record").write_bytes(record.replace(digest(source).encode(),b"0"*64))
   self.assertNotEqual(subprocess.run([*args,str(p/"rejected")],timeout=30).returncode,0)
   self.assertFalse((p/"rejected"/"child").exists())
