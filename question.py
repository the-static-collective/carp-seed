"""QUESTION: original Question Box plus finite experiment selection."""
import json, subprocess, hashlib, itertools
from pathlib import Path
from aperture import inspect, digest
PIN="28fbf9b10d003f7c577143550d17cc17f8109cb1"
BLOB="83574ed0a927fdefe1a53b3ece0960f011b875d0"
ENGINE="tools/question-box/engine.mjs"

def native(root, record):
    root=Path(root).resolve()
    def git(*args):
        return subprocess.check_output(["git","-C",str(root),*args],timeout=10,text=True).strip()
    if git("rev-parse","HEAD")!=PIN or git("status","--porcelain"):
        raise ValueError("donor checkout mismatch")
    p=root/ENGINE
    if p.is_symlink() or not p.resolve().is_relative_to(root):
        raise ValueError("invalid engine path")
    raw=p.read_bytes()
    if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=BLOB:
        raise ValueError("engine blob mismatch")
    js='import fs from "node:fs"; import {buildQuestionFrontier} from "./tools/question-box/engine.mjs"; console.log(JSON.stringify(buildQuestionFrontier(JSON.parse(fs.readFileSync(0,"utf8")))));'
    result=json.loads(subprocess.check_output(["node","--input-type=module","--eval",js],cwd=root,input=json.dumps(record),text=True,timeout=15))
    if result.get("schema")!="national-treasure.question-receipt/v0" or result.get("kind")!="question_frontier" or not result.get("question") or "answer" in result or "conclusion" in result:
        raise ValueError("unexpected donor receipt")
    return result

def discriminate(models, experiments):
    if not isinstance(models,list) or not 2<=len(models)<=8 or any(not isinstance(m,str) or not m for m in models) or len(set(models))!=len(models):
        raise ValueError("invalid models")
    if not isinstance(experiments,list) or len(experiments)>12:
        raise ValueError("invalid experiments")
    ids=set()
    for e in experiments:
        if not isinstance(e,dict) or set(e)!={"id","cost","predictions"} or not isinstance(e["id"],str) or not e["id"] or e["id"] in ids or type(e["cost"]) is not int or not 1<=e["cost"]<=100 or not isinstance(e["predictions"],dict) or set(e["predictions"])!=set(models) or any(not isinstance(v,str) or not v for v in e["predictions"].values()):
            raise ValueError("invalid experiment")
        ids.add(e["id"])
    experiments=sorted(experiments,key=lambda e:e["id"])
    best=None
    for n in range(1,len(experiments)+1):
        for group in itertools.combinations(experiments,n):
            signatures={tuple(e["predictions"][m] for e in group) for m in models}
            if len(signatures)==len(models):
                key=(sum(e["cost"] for e in group),n,tuple(e["id"] for e in group))
                if best is None or key<best: best=key
    return {"status":"SEPARATING_PLAN_CANDIDATE" if best else "UNRESOLVED_DISCRIMINATOR","cost":best[0] if best else None,"experiments":list(best[2]) if best else [],"predictions_witnessed":False}

def construct(root, inventory, start, goal, complete, record, models, experiments):
    gap=inspect(inventory,start,goal,complete)
    if gap["status"] not in ("MISSING_IN_DECLARED_VOCABULARY","UNRESOLVED_INVENTORY"):
        raise ValueError("no unresolved capability gap")
    question=native(root,record)
    plan=discriminate(models,experiments)
    body={"schema":"carp.question/1","gap":gap,"question":question,"donor":{"commit":PIN,"blob":BLOB},"models":models,"candidate_experiments":experiments,"plan":plan,"authority":"none","execution_verified":False,"relevance_verified":False}
    return dict(body,receipt_sha256=digest(body))
