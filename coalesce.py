"""Offline, evidence-gated integration of trusted CARP specimens."""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent
MODULES=("seed","seed2","seed3","seed4","seed5","seed6","seed7","seed8")
TESTS=tuple("test_seed"+str(i) for i in range(2,9))
FACADE="""import json
import sys
from seed4 import construct
from seed6 import differentiate
from seed7 import plan
from seed8 import check_candidate
from seed5 import reconstruct
def dispatch(request):
    op=request["op"]
    if op=="CONSTRUCT":
        return construct(request["recipe"],request["parent"])
    if op=="DIFFERENTIATE":
        return differentiate(request["profile"])
    if op=="PLAN":
        return plan(request["requirements"],request["offers"],request["budget"])
    if op=="CHECK":
        return check_candidate(request["request"],request["candidate"])
    if op=="RECONSTRUCT":
        return reconstruct(request["source"])
    raise ValueError("unsupported operation")
if __name__=="__main__":
    print(json.dumps(dispatch(json.load(sys.stdin)),sort_keys=True))
"""

def sha(data):
    return hashlib.sha256(data).hexdigest()

def run(args,cwd,input=None):
    result=subprocess.run([sys.executable,*args],cwd=cwd,input=input,text=True,capture_output=True,timeout=180)
    if result.returncode:
        raise RuntimeError("gate failed: "+repr(args)+"\n"+result.stdout+result.stderr)
    return {"args":args,"exit":result.returncode,"stdout":result.stdout,"stderr":result.stderr}

def coalesce(destination):
    destination=Path(destination).resolve()
    if destination.exists():
        raise FileExistsError(destination)
    names=[n+".py" for n in MODULES+TESTS]+["recipe4.json"]
    snapshot={n:(ROOT/n).read_bytes() for n in names}
    with tempfile.TemporaryDirectory() as tmp:
        stage=Path(tmp)
        for n,data in snapshot.items():
            (stage/n).write_bytes(data)
        gates=[run(["seed.py"],stage),run(["-m","unittest","-v",*TESTS],stage)]
        (stage/"carp.py").write_text(FACADE,encoding="utf-8")
        trials=[
            ({"op":"CHECK","request":{"edges":[["a","b"]],"start":"a"},"candidate":["a","b"]},"matches_reference"),
            ({"op":"PLAN","requirements":["missing"],"offers":{},"budget":0},"unresolved"),
        ]
        for request,expected in trials:
            result=run(["carp.py"],stage,json.dumps(request))
            if json.loads(result["stdout"])["status"]!=expected:
                raise RuntimeError("integration fixture failed")
            gates.append(result)
        artifacts={n:snapshot[n] for n in names}
        artifacts["carp.py"]=FACADE.encode()
        receipt={"status":"local_gates_passed","python":sys.version,"inputs":{n:sha(v) for n,v in snapshot.items()},"outputs":{n:sha(v) for n,v in artifacts.items()},"gates":gates,"authority":"none","scope":"trusted local specimens; finite tests"}
        # Stage beside destination, then publish without replacing existing files.
        destination.parent.mkdir(parents=True,exist_ok=True)
        destination.mkdir(exist_ok=False)
        try:
            for n,data in artifacts.items():
                (destination/n).write_bytes(data)
            (destination/"receipt.json").write_text(json.dumps(receipt,indent=2,sort_keys=True),encoding="utf-8")
        except BaseException:
            # No recursive deletion; incomplete output lacks a success receipt.
            raise
    return receipt

if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("usage: python coalesce.py NEW_OUTPUT_DIRECTORY")
    print(json.dumps(coalesce(sys.argv[1]),sort_keys=True))
