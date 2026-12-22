import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from seed5 import reconstruct,encode,canonical
import ast

class SelfTrials(unittest.TestCase):
    def test_three_generations(self):
        original=Path(__file__).with_name("seed5.py").read_text()
        expected=canonical(encode(ast.parse(original)))
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            current=p/"g0.py"
            current.write_text(original)
            receipts=[]
            for i in range(1,4):
                child=p/("g"+str(i)+".py")
                result=subprocess.run([sys.executable,"-I",str(current),str(child)],cwd=d,capture_output=True,text=True,check=True,timeout=10)
                receipts.append(json.loads(result.stdout))
                self.assertEqual(canonical(encode(ast.parse(child.read_text()))),expected)
                current.unlink()
                current=child
            self.assertEqual(receipts[0],receipts[1])
            self.assertEqual(receipts[1],receipts[2])
    def test_constructor_representation(self):
        source=Path(__file__).with_name("seed4.py").read_text()
        rebuilt,receipt=reconstruct(source)
        self.assertEqual(canonical(encode(ast.parse(source))),canonical(encode(ast.parse(rebuilt))))

if __name__=="__main__":
    unittest.main()
