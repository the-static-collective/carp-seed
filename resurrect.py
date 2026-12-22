"""Portable recipe replay. Trusted local source and compiler required."""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

def sha(data):
    return hashlib.sha256(data).hexdigest()

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":")).encode()

def construct(seed,recipe,work,cc):
    if set(recipe)!={"ops","operation","left","right"}:
        raise ValueError("recipe fields")
    ops=recipe["ops"]
    if not isinstance(ops,list) or not ops or any(x not in ("add","sub","mul") for x in ops) or ops!=sorted(set(ops)):
        raise ValueError("operation profile")
    op=recipe["operation"]
    if op not in ops:
        raise ValueError("operation not admitted")
    def operand(x,a,b):
        if x=="a": return a
        if x=="b": return b
        if type(x) is int and abs(x)<=1000000: return x
        raise ValueError("operand")
    left,right=recipe["left"],recipe["right"]
    operand(left,0,0); operand(right,0,0)
    def build(source,target):
        subprocess.run([cc,str(source),"-o",str(target)],check=True,timeout=60,cwd=work)
    def run(exe,*args):
        return subprocess.check_output([str(exe),*map(str,args)],timeout=10,cwd=work)
    build(seed/"germinate.c",work/"generator")
    constructor=run(work/"generator",seed/"inhabit.c",*ops)
    (work/"constructor.c").write_bytes(constructor)
    build(work/"constructor.c",work/"constructor")
    child=run(work/"constructor",op,left,right)
    (work/"child.c").write_bytes(child)
    build(work/"child.c",work/"child")
    fixtures=[]
    for a,b in [(-1000000,1000000),(0,0),(4,7),(1000000,-1000000)]:
        x,y=operand(left,a,b),operand(right,a,b)
        expected={"add":x+y,"sub":x-y,"mul":x*y}[op]
        actual=int(run(work/"child",a,b))
        if actual!=expected: raise ValueError("behavior mismatch")
        fixtures.append({"a":a,"b":b,"expected":expected})
    for forbidden in set(("add","sub","mul"))-set(ops):
        p=subprocess.run([str(work/"constructor"),forbidden,"a","b"],capture_output=True,timeout=10,cwd=work)
        if p.returncode!=2 or p.stdout: raise ValueError("profile violation")
    return {"constructor":sha(constructor),"child":sha(child),"fixtures":fixtures}

def seed_hashes(seed):
    return {n:sha((seed/n).read_bytes()) for n in ("germinate.c","inhabit.c")}

def create(seed,recipe,packet,cc="cc"):
    seed=Path(seed).resolve()
    hashes=seed_hashes(seed)
    with tempfile.TemporaryDirectory() as d:
        result=construct(seed,recipe,Path(d),cc)
    if seed_hashes(seed)!=hashes: raise ValueError("seed changed")
    record={"schema":"carp.resurrect/1","seed":hashes,"recipe":recipe,"expected":result}
    with Path(packet).open("xb") as f: f.write(canonical(record)+b"\n")
    return record

def replay(seed,packet,destination,trusted,cc="cc"):
    seed=Path(seed).resolve()
    destination=Path(destination).resolve()
    if destination.exists(): raise FileExistsError(destination)
    raw=Path(packet).read_bytes()
    if len(raw)>65536: raise ValueError("packet size")
    record=json.loads(raw)
    if set(record)!={"schema","seed","recipe","expected"} or record["schema"]!="carp.resurrect/1":
        raise ValueError("packet schema")
    if seed_hashes(seed)!=trusted or record["seed"]!=trusted:
        raise ValueError("trusted seed mismatch")
    with tempfile.TemporaryDirectory() as d:
        work=Path(d)
        actual=construct(seed,record["recipe"],work,cc)
        if actual!=record["expected"] or seed_hashes(seed)!=trusted:
            raise ValueError("replay mismatch")
        destination.mkdir()
        for n in ("constructor.c","child.c","constructor","child"):
            import shutil
            shutil.copy2(work/n,destination/n)
        receipt={"schema":"carp.resurrection.receipt/1","packet_sha256":sha(raw),"seed":trusted,"actual":actual,"status":"matched","authority":"none"}
        (destination/"receipt.json").write_bytes(canonical(receipt)+b"\n")
    return receipt

if __name__=="__main__":
    cc=os.environ.get("CARP_CC","cc")
    if len(sys.argv)==5 and sys.argv[1]=="create":
        create(sys.argv[2],json.loads(Path(sys.argv[3]).read_text()),sys.argv[4],cc)
    elif len(sys.argv)==6 and sys.argv[1]=="replay":
        replay(sys.argv[2],sys.argv[3],sys.argv[4],json.loads(Path(sys.argv[5]).read_text()),cc)
    else:
        raise SystemExit("create SEED RECIPE PACKET | replay SEED PACKET DEST TRUSTED_HASHES")
