"""Evaluate bounded repair candidates against unchanged trusted fixtures."""
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path
from mend import propose

def select(root, filename):
    root=Path(root)
    if filename not in {"seed.py", *("seed%d.py"%i for i in range(2,9))}:
        raise ValueError("not admitted")
    names=["seed.py"]+["seed%d.py"%i for i in range(2,9)]+["test_seed%d.py"%i for i in range(2,9)]+["recipe4.json"]
    snapshot={n:(root/n).read_bytes() for n in names}
    parent=snapshot[filename].decode("utf-8")
    candidates=propose(parent,filename)
    records=[]
    def evaluate(data):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            for n,v in data.items():
                (p/n).write_bytes(v)
            results=[]
            for args in (["seed.py"],["-m","unittest","-v",*["test_seed%d"%i for i in range(2,9)]]):
                try:
                    run=subprocess.run([sys.executable,*args],cwd=d,capture_output=True,text=True,timeout=180)
                    results.append({"args":args,"exit":run.returncode,"stdout":run.stdout,"stderr":run.stderr})
                except subprocess.TimeoutExpired:
                    results.append({"args":args,"exit":None,"status":"timeout"})
            unchanged=all((p/n).is_file() and (p/n).read_bytes()==v for n,v in data.items())
            return {"passed":unchanged and all(x["exit"]==0 for x in results),"results":results,"snapshot_unchanged":unchanged}
    baseline=evaluate(snapshot)
    if not baseline["passed"]:
        for candidate in candidates:
            child=dict(snapshot)
            child[filename]=candidate["source"].encode("utf-8")
            records.append({"candidate":candidate,"evaluation":evaluate(child)})
    passing=[r for r in records if r["evaluation"]["passed"]]
    winner=min(passing,key=lambda r:(abs(len(r["candidate"]["source"])-len(parent)),r["candidate"]["child_sha256"])) if passing else None
    return {"schema":"carp.selection/1","inputs":{n:hashlib.sha256(v).hexdigest() for n,v in snapshot.items()},"baseline":baseline,"trials":records,"selected":winner,"status":"baseline_passed" if baseline["passed"] else "candidate_passed" if winner else "unresolved","authority":"none"}
