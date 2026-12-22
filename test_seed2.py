import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from seed2 import emit_compiler

class Independence(unittest.TestCase):
    def test_descendants(self):
        languages = [
            ({"blend": ["add", ["mul","a",2], "b"]}, ["blend","x",3], lambda x: 2*x+3),
            ({"delta": ["sub","b","a"]}, ["delta","x",7], lambda x: 7-x),
            ({"square_sum": ["mul",["add","a","b"],["add","a","b"]]}, ["square_sum","x",2], lambda x: (x+2)**2),
        ]
        with tempfile.TemporaryDirectory() as directory:
            for i,(spec,tree,expected) in enumerate(languages):
                path=Path(directory)/("compiler"+str(i)+".py")
                source=emit_compiler(spec)
                self.assertEqual(source,emit_compiler(dict(reversed(list(spec.items())))))
                path.write_text(source,encoding="utf-8")
                for x in range(-20,21):
                    result=subprocess.run([sys.executable,"-I",str(path)],input=json.dumps({"tree":tree,"x":x}),text=True,capture_output=True,check=True,timeout=5,cwd=directory)
                    self.assertEqual(json.loads(result.stdout),expected(x))
    def test_reject(self):
        for spec in ({"bad":["exec","a","b"]},{"bad":"__import__"}, {"x":"a"}, {"bad":True}):
            with self.assertRaises(ValueError):
                emit_compiler(spec)

if __name__ == "__main__":
    unittest.main()
