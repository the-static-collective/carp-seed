"""Offline failure receipt and bounded diagnostic routing."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

def classify(text, code):
    if code==0:
        return "passed"
    for marker,kind in (("ModuleNotFoundError","dependency"),("ImportError","dependency"),("SyntaxError","syntax"),("IndentationError","syntax"),("AssertionError","behavior"),("MemoryError","resource"),("TypeError","interface")):
        if marker in text:
            return kind
    return "unresolved"

def review(root, output):
    root=Path(root).resolve()
    output=Path(output).resolve()
    if output.exists():
        raise FileExistsError(output)
    gates=[["seed.py"]]+[["-m","unittest","-v","test_seed"+str(i)] for i in range(2,9)]
    records=[]
    for args in gates:
        try:
            p=subprocess.run([sys.executable,*args],cwd=root,capture_output=True,text=True,timeout=180)
            records.append({"args":args,"exit":p.returncode,"stdout":p.stdout,"stderr":p.stderr,"hypothesis":classify(p.stdout+p.stderr,p.returncode)})
        except subprocess.TimeoutExpired:
            records.append({"args":args,"exit":None,"hypothesis":"timeout"})
    receipt={"schema":"carp.diagnosis/1","authority":"none","status":"passed" if all(r["exit"]==0 for r in records) else "unresolved","records":records,"source_hashes":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.glob("*.py"))}}
    with output.open("x",encoding="utf-8") as f:
        json.dump(receipt,f,sort_keys=True,indent=2)
    return receipt

if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("usage: python diagnose.py SOURCE_ROOT NEW_RECEIPT")
    result=review(sys.argv[1],sys.argv[2])
    print(result["status"])
    raise SystemExit(0 if result["status"]=="passed" else 1)
