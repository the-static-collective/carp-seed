"""Two-generation reconstruction trial with externally trusted local sources."""
import hashlib,json,os,shutil,subprocess,tempfile,sys
from pathlib import Path

FILES=("closure.c","construct.c","remember.c","replay.c","closure26.recipe")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def trial(root,output,cc="cc"):
 root=Path(root).resolve();output=Path(output).resolve()
 cc=shutil.which(cc);hash_tool=shutil.which("sha256sum")
 if not cc or not hash_tool:raise RuntimeError("compiler and sha256sum required")
 if output.exists():raise FileExistsError(output)
 inputs={n:sha(root/n) for n in FILES}
 observations=[]
 with tempfile.TemporaryDirectory() as d:
  p=Path(d);seed=p/"seed";seed.mkdir()
  for n in FILES:shutil.copy2(root/n,seed/n)
  if {n:sha(seed/n) for n in FILES}!=inputs:raise ValueError("snapshot mismatch")
  def run(args):return subprocess.check_output([str(x) for x in args],timeout=60)
  for generation in (1,2):
   w=p/("generation%d"%generation);w.mkdir()
   run([cc,seed/"closure.c","-o",w/"closure"])
   built=w/"built"
   run([w/"closure",seed/"closure26.recipe",seed,cc,built])
   ctor=built/"construct"
   source=run([ctor,"lt","int","bool"])
   parent=hashlib.sha256(json.dumps(inputs,sort_keys=True).encode()).hexdigest()
   # Independent expected observations, not a claim that execution already happened.
   expected=b"4 7 true\n7 4 false\n0 0 false\n"
   record=run([built/"remember","lt","int","bool",parent,sha(ctor),hashlib.sha256(source).hexdigest(),hashlib.sha256(expected).hexdigest()])
   (w/"record").write_bytes(record)
   run([built/"replay",w/"record",parent,sha(ctor),ctor,hash_tool,cc,w/"restored"])
   actual=b"".join(("%d %d "%(a,b)).encode()+run([w/"restored"/"child",a,b]) for a,b in [(4,7),(7,4),(0,0)])
   if actual!=expected or (w/"restored"/"child.c").read_bytes()!=source:raise ValueError("witness mismatch")
   observations.append({"generation":generation,"source":hashlib.sha256(source).hexdigest(),"observations":hashlib.sha256(actual).hexdigest(),"record":record.decode(),"authority":"none"})
   shutil.rmtree(w)
  if any(observations[0][k]!=observations[1][k] for k in ("source","observations")):raise ValueError("generation mismatch")
  if {n:sha(seed/n) for n in FILES}!=inputs or {n:sha(root/n) for n in FILES}!=inputs:raise ValueError("seed changed")
 receipt={"schema":"carp.autogenesis/1","inputs":inputs,"generations":observations,"status":"matched","authority":"none","scope":"host-side bounded native tool assembly"}
 with output.open("x",encoding="utf-8") as f:json.dump(receipt,f,sort_keys=True,indent=2)
 return receipt
if __name__=="__main__":
 if len(sys.argv)!=3:raise SystemExit("usage: python autogenesis.py SEED NEW_RECEIPT")
 trial(sys.argv[1],sys.argv[2],os.environ.get("CARP_CC","cc"))
