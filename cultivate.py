"""Finite offline recovery cycle over a staged, trusted specimen."""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from choose import select

def cultivate(root, destination, budget=8):
    root=Path(root).resolve()
    destination=Path(destination).resolve()
    if destination.exists() or type(budget) is not int or not 1<=budget<=8:
        raise ValueError("invalid destination or budget")
    names=["seed.py"]+["seed%d.py"%i for i in range(2,9)]
    inputs=names+["test_seed%d.py"%i for i in range(2,9)]+["recipe4.json","coalesce.py"]
    snapshot={n:(root/n).read_bytes() for n in inputs}
    trace=[]
    with tempfile.TemporaryDirectory() as d:
        stage=Path(d)
        for n,v in snapshot.items():
            (stage/n).write_bytes(v)
        for name in names[:budget]:
            result=select(stage,name)
            trace.append({"file":name,"selection":result})
            if result["status"]=="candidate_passed":
                (stage/name).write_text(result["selected"]["candidate"]["source"],encoding="utf-8")
                break
            if result["status"]=="baseline_passed":
                break
        run=subprocess.run([sys.executable,str(stage/"coalesce.py"),str(stage/"assembled")],cwd=d,capture_output=True,text=True,timeout=240)
        receipt={"schema":"carp.cultivation/1","authority":"none","inputs":{n:hashlib.sha256(v).hexdigest() for n,v in snapshot.items()},"trace":trace,"assembly":{"exit":run.returncode,"stdout":run.stdout,"stderr":run.stderr},"status":"unresolved"}
        if run.returncode==0:
            receipt["status"]="candidate_passed"
        destination.mkdir(exist_ok=False)
        if receipt["status"]=="candidate_passed":
            shutil.copytree(stage/"assembled",destination/"descendant")
        (destination/"cultivation.json").write_text(json.dumps(receipt,sort_keys=True,indent=2),encoding="utf-8")
        return receipt

if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("usage: python cultivate.py SOURCE_ROOT NEW_OUTPUT_DIRECTORY")
    result=cultivate(sys.argv[1],sys.argv[2])
    print(result["status"])
    raise SystemExit(0 if result["status"]=="candidate_passed" else 1)
