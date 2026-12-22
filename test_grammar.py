import os,subprocess,tempfile,unittest
from pathlib import Path
class Grammar(unittest.TestCase):
 def test_grammar(self):
  with tempfile.TemporaryDirectory() as d:
   exe=Path(d)/"grammar"
   subprocess.run([os.environ.get("CARP_CC","cc"),str(Path(__file__).with_name("grammar.c")),"-o",str(exe)],check=True,timeout=30)
   for expr,expected in [("if lt 4 7 mul 4 7 add 4 7","28"),("and eq 2 2 lt 3 4","true"),("if false 1 2","2"),("eq true false","false"),("sub 0 1000000","-1000000")]:
    self.assertEqual(subprocess.check_output([str(exe),*expr.split()],text=True,timeout=5).strip(),expected)
   for expr in ["add true 1","if 1 2 3","if true 1 false","mul 1000000 1000000","add 1","1 2","unknown 1 2","and 1 0"]:
    p=subprocess.run([str(exe),*expr.split()],capture_output=True,timeout=5)
    self.assertEqual((p.returncode,p.stdout),(2,b""))
