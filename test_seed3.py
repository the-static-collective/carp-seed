import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from seed3 import emit_generator

class GeneratorTrials(unittest.TestCase):
    def test_isolated_chain(self):
        parent=Path(__file__).with_name("seed2.py").read_text()
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            source=emit_generator({"primitives":["mul","add"]},parent)
            self.assertEqual(source,emit_generator({"primitives":["add","mul"]},parent))
            (p/"generator.py").write_text(source)
            (p/"language.json").write_text(json.dumps({"newword":["add",["mul","a","a"],"b"]}))
            def call(*args,**kwargs):
                return subprocess.run([sys.executable,"-I",*args],cwd=d,text=True,capture_output=True,timeout=10,**kwargs)
            self.assertEqual(call("generator.py","language.json","compiler.py").returncode,0)
            (p/"generator.py").unlink()
            for x in range(-20,21):
                result=call("compiler.py",input=json.dumps({"tree":["newword","x",7],"x":x}))
                self.assertEqual(result.returncode,0,result.stderr)
                self.assertEqual(json.loads(result.stdout),x*x+7)
            (p/"generator.py").write_text(source)
            (p/"bad.json").write_text(json.dumps({"bad":["sub","a","b"]}))
            self.assertNotEqual(call("generator.py","bad.json","bad.py").returncode,0)
            self.assertFalse((p/"bad.py").exists())

if __name__=="__main__":
    unittest.main()
