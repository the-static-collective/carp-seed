"""Finite typed expression synthesis. No eval, external execution or authority."""
import json
from aperture import digest
from contract import assess

GRAMMAR="carp.invent.unary/1"
OPS=(("neg","int","int"),("abs","int","int"),("inc","int","int"),("dec","int","int"),("square","int","int"),("zero","int","bool"),("positive","int","bool"),("even","int","bool"),("not","bool","bool"),("as-int","bool","int"))

def apply(op,x):
    if op=="neg": y=-x
    elif op=="abs": y=abs(x)
    elif op=="inc": y=x+1
    elif op=="dec": y=x-1
    elif op=="square": y=x*x
    elif op=="zero": y=x==0
    elif op=="positive": y=x>0
    elif op=="even": y=x%2==0
    elif op=="not": y=not x
    elif op=="as-int": y=int(x)
    else: raise ValueError("unknown opcode")
    if type(y) is int and abs(y)>1000000: raise OverflowError("bounded domain")
    return y

def synthesize(contract, trusted_digest, max_depth=4, max_candidates=4096):
    if contract.get("contract_sha256")!=trusted_digest or digest({k:v for k,v in contract.items() if k!="contract_sha256"})!=trusted_digest or contract.get("schema")!="carp.contract/1" or contract.get("authority")!="none":
        raise ValueError("untrusted contract")
    if type(max_depth) is not int or not 0<=max_depth<=8 or type(max_candidates) is not int or not 1<=max_candidates<=100000:
        raise ValueError("invalid search budget")
    s=contract["specification"]
    fixtures=s["fixtures"]
    values=tuple(f["input"] for f in fixtures)
    expected=tuple(f["expected"] for f in fixtures)
    frontier=[((),s["input"],values)]
    count=0
    winner=None
    status="NO_MATCH_WITHIN_GRAMMAR"
    for depth in range(max_depth+1):
        following=[]
        for path,t,outputs in frontier:
            if count>=max_candidates:
                status="SEARCH_BUDGET_EXHAUSTED"
                break
            count+=1
            if t==s["output"] and all(type(a) is type(b) and a==b for a,b in zip(outputs,expected)):
                program={"grammar":GRAMMAR,"input":s["input"],"output":t,"ops":list(path)}
                size=len(json.dumps(program,sort_keys=True,separators=(",",":")).encode())
                if len(path)<=s["max_steps"] and size<=s["max_bytes"]:
                    observations=[{"input":f["input"],"actual":v} for f,v in zip(fixtures,outputs)]
                    winner={"program":program,"program_sha256":digest(program),"assessment":assess(contract,observations)}
                    status="FIXTURE_MATCH_CANDIDATE"
                    break
            if depth<max_depth and len(path)<s["max_steps"]:
                for op,source,target in OPS:
                    if source!=t: continue
                    try: next_values=tuple(apply(op,v) for v in outputs)
                    except OverflowError: continue
                    following.append((path+(op,),target,next_values))
                    if len(following)>=max_candidates: break
                if len(following)>=max_candidates:
                    # Do not silently truncate a search and claim exhaustion.
                    status="SEARCH_BUDGET_EXHAUSTED"
                    break
        if winner or status=="SEARCH_BUDGET_EXHAUSTED": break
        frontier=following
    body={"schema":"carp.invent/1","grammar":GRAMMAR,"contract_sha256":trusted_digest,"status":status,"candidates_examined":count,"max_depth":max_depth,"max_candidates":max_candidates,"winner":winner,"authority":"none","generalization_verified":False}
    return dict(body,receipt_sha256=digest(body))
