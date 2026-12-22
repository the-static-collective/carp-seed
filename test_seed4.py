import json
import unittest
import tempfile
import subprocess
import sys
from pathlib import Path
from seed4 import construct

class ConstructionTrials(unittest.TestCase):
    def test_recipe(self):
        root=Path(__file__).parent
        recipe=json.loads((root/"recipe4.json").read_text())
        parent=(root/"seed2.py").read_text()
        source,receipt=construct(recipe,parent)
        self.assertEqual((source,receipt),construct(recipe,parent))
        self.assertEqual(receipt["verification"],"syntax only")
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            (p/"generator.py").write_text(source)
            (p/"language.json").write_text(json.dumps({"new":["add",["mul","a","b"],1]}))
            def call(*args,**kw):
                return subprocess.run([sys.executable,"-I",*args],cwd=d,text=True,capture_output=True,timeout=10,**kw)
            self.assertEqual(call("generator.py","language.json","compiler.py").returncode,0)
            for x in range(-20,21):
                result=call("compiler.py",input=json.dumps({"tree":["new","x",4],"x":x}))
                self.assertEqual(result.returncode,0,result.stderr)
                self.assertEqual(json.loads(result.stdout),4*x+1)
            (p/"bad.json").write_text(json.dumps({"bad":["sub","a","b"]}))
            self.assertNotEqual(call("generator.py","bad.json","bad.py").returncode,0)
        with self.assertRaises(ValueError):
            construct(recipe[:4]+recipe[5:],parent)
        with self.assertRaises(ValueError):
            construct([{"op":"EXEC"}],parent)

if __name__=="__main__":
    unittest.main()
