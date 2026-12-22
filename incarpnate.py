"""Dedicated offline MoonKarp CARP boot specimen; does not change original seed."""
import argparse,hashlib,importlib.util,json,shutil,stat,subprocess,time
from pathlib import Path

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def archive(root,out):
 with out.open("xb") as f:
  def entry(name,mode,data,ino,major=0,minor=0):
   n=name.encode()+b"\0"
   fields=[ino,mode,0,0,1,0,len(data),0,0,major,minor,len(n),0]
   f.write(b"070701"+b"".join(("%08x"%x).encode() for x in fields)+n)
   f.write(b"\0"*((-f.tell())%4));f.write(data);f.write(b"\0"*((-f.tell())%4))
  entry("dev",0o40755,b"",1)
  entry("dev/console",0o20600,b"",2,5,1)
  for i,p in enumerate(sorted(root.rglob("*")),3):
   if p.is_symlink():raise ValueError("symlink in staging")
   entry(p.relative_to(root).as_posix(),(0o40755 if p.is_dir() else 0o100755),b"" if p.is_dir() else p.read_bytes(),i)
  entry("TRAILER!!!",0,b"",999999)
def main(osroot,seed,musl,out):
 osroot,seed,musl,out=map(lambda p:Path(p).resolve(),(osroot,seed,musl,out))
 pin="3a694c3cc1ffc38386aa4d503b686636412ab235"
 if subprocess.check_output(["git","-C",str(osroot),"rev-parse","HEAD"],text=True).strip()!=pin:raise ValueError("MoonKarp revision mismatch")
 subprocess.run(["git","-C",str(osroot),"diff","--quiet","HEAD","--"],check=True)
 spec=importlib.util.spec_from_file_location("moon",osroot/"scripts/static-resurrection.py")
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 manifest=m.verify(seed)
 if not {"lib/libc.so","vmlinuz","parts.c"}<=set(manifest["files"]):raise ValueError("musl MoonKarp seed required")
 if sha(musl/"lib/libc.so")!=manifest["files"]["lib/libc.so"]:raise ValueError("runtime mismatch")
 if "," in str(out):raise ValueError("comma in output path")
 out.mkdir()
 w=out/"stage";w.mkdir()
 for n in ("cc","crt1.o","crti.o","crtn.o","support.c","args.c","lib/libc.so"):
  (w/n).parent.mkdir(exist_ok=True);shutil.copy2(seed/n,w/n)
 shutil.copytree(musl/"include",w/"include",symlinks=False)
 for n in ("construct.c","incarpnate.c"):shutil.copy2(Path(__file__).with_name(n),w/n)
 subprocess.run(["./cc","-Wl,-dynamic-linker=./lib/libc.so","-nostdlib","-nostdinc","-Iinclude","-B.","-o","init","crt1.o","crti.o","incarpnate.c","support.c","args.c","lib/libc.so","crtn.o"],cwd=w,check=True,timeout=60)
 root=out/"carp.cpio";archive(w,root)
 log=out/"guest.log"
 cmd=m.qemu(seed/"vmlinuz",root,512,1)+["-serial","file:"+str(log),"-append","console=ttyS0,115200 quiet rdinit=/init"]
 with subprocess.Popen(cmd,stdin=subprocess.DEVNULL) as vm:
  try:
   deadline=time.monotonic()+180
   while time.monotonic()<deadline and vm.poll() is None:
    trace=log.read_text(errors="replace") if log.exists() else ""
    if "CARP COMPLETE" in trace or "CARP FAILURE" in trace:break
    time.sleep(.2)
  finally:
   if vm.poll() is None:
    vm.terminate()
    try:vm.wait(timeout=5)
    except subprocess.TimeoutExpired:vm.kill();vm.wait()
 trace=log.read_text(errors="replace") if log.exists() else ""
 lines=trace.splitlines()
 expected=["CARP CASE 4 7","true","CARP CASE 7 4","false","CARP COMPLETE"]
 passed=any(lines[i:i+len(expected)]==expected for i in range(len(lines))) and "CARP FAILURE" not in trace
 receipt={"schema":"carp.incarpnate/1","moonkarp":pin,"seed":sha(seed/"origin.json"),"image":sha(root),"log":sha(log) if log.exists() else None,"inputs":{p.relative_to(w).as_posix():sha(p) for p in sorted(w.rglob("*")) if p.is_file()},"status":"matched" if passed else "unresolved","authority":"none"}
 (out/"receipt.json").write_text(json.dumps(receipt,sort_keys=True,indent=2))
 if not passed:raise RuntimeError("guest observations did not match")
if __name__=="__main__":
 p=argparse.ArgumentParser()
 for n in ("osroot","seed","musl","out"):p.add_argument(n)
 a=p.parse_args();main(a.osroot,a.seed,a.musl,a.out)
