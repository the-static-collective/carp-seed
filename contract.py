"""Freeze a finite construction contract before candidate generation."""
from aperture import digest
from question import discriminate
import json

def freeze(question, specification):
    if not isinstance(question,dict) or question.get("schema")!="carp.question/1" or question.get("authority")!="none":
        raise ValueError("invalid question")
    if question.get("receipt_sha256")!=digest({k:v for k,v in question.items() if k!="receipt_sha256"}):
        raise ValueError("question digest mismatch")
    plan=discriminate(question["models"],question["candidate_experiments"])
    if plan!=question["plan"] or plan["status"]!="SEPARATING_PLAN_CANDIDATE":
        raise ValueError("unresolved or inconsistent experiment plan")
    if not isinstance(specification,dict) or set(specification)!={"input","output","fixtures","max_steps","max_bytes","witness"}:
        raise ValueError("invalid specification")
    s=specification
    if s["input"] not in ("int","bool") or s["output"] not in ("int","bool"):
        raise ValueError("unsupported port")
    if any(type(s[k]) is not int or not 1<=s[k]<=1000000 for k in ("max_steps","max_bytes")):
        raise ValueError("invalid resource declaration")
    if not isinstance(s["witness"],str) or not 1<=len(s["witness"])<=512:
        raise ValueError("missing witness locator")
    def valid(v,t):
        return type(v) is bool if t=="bool" else type(v) is int and abs(v)<=1000000
    if not isinstance(s["fixtures"],list) or not 2<=len(s["fixtures"])<=128:
        raise ValueError("invalid fixtures")
    seen=set()
    for f in s["fixtures"]:
        if not isinstance(f,dict) or set(f)!={"input","expected"} or not valid(f["input"],s["input"]) or not valid(f["expected"],s["output"]) or f["input"] in seen:
            raise ValueError("invalid or duplicate fixture")
        seen.add(f["input"])
    body={"schema":"carp.contract/1","question_sha256":question["receipt_sha256"],"experiment_ids":plan["experiments"],"specification":json.loads(json.dumps(s)),"authority":"none","status":"FROZEN_PROPOSAL","witness_authenticated":False,"relevance_verified":False}
    return dict(body,contract_sha256=digest(body))

def assess(contract, observations):
    if not isinstance(contract,dict) or contract.get("schema")!="carp.contract/1" or contract.get("contract_sha256")!=digest({k:v for k,v in contract.items() if k!="contract_sha256"}):
        raise ValueError("contract digest mismatch")
    fixtures=contract["specification"]["fixtures"]
    if not isinstance(observations,list) or len(observations)!=len(fixtures):
        raise ValueError("incomplete observations")
    matches=[]
    for f,o in zip(fixtures,observations):
        if not isinstance(o,dict) or set(o)!={"input","actual"} or type(o["input"]) is not type(f["input"]) or o["input"]!=f["input"]:
            raise ValueError("observation input mismatch")
        matches.append(type(o["actual"]) is type(f["expected"]) and o["actual"]==f["expected"])
    body={"schema":"carp.contract.assessment/1","contract_sha256":contract["contract_sha256"],"observations_sha256":digest(observations),"matches":matches,"status":"DECLARED_FIXTURES_MATCH" if all(matches) else "COUNTEREXAMPLE","execution_verified":False,"resources_verified":False,"authority":"none"}
    return dict(body,receipt_sha256=digest(body))
