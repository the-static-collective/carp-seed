import os,tempfile,unittest
from pathlib import Path
from autogenesis import trial
class Autogenesis(unittest.TestCase):
 def test_two_generations(self):
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/"receipt.json"
   result=trial(Path(__file__).resolve().parent,out,os.environ.get("CARP_CC","cc"))
   self.assertEqual(result["status"],"matched")
   self.assertEqual(len(result["generations"]),2)
   self.assertEqual(result["authority"],"none")
   self.assertTrue(out.is_file())
   with self.assertRaises(FileExistsError):
    trial(Path(__file__).resolve().parent,out)
