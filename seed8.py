"""External reasoning adapter boundary. No external code is loaded."""
import hashlib
import json

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)

def reachability(request):
    if set(request)!={"edges","start"} or not isinstance(request["start"],str):
        raise ValueError("invalid request")
    edges=request["edges"]
    if not isinstance(edges,list) or len(edges)>10000 or any(not isinstance(e,list) or len(e)!=2 or any(not isinstance(v,str) for v in e) for e in edges):
        raise ValueError("invalid edges")
    seen={request["start"]}
    while True:
        expanded=seen | {b for a,b in edges if a in seen}
        if expanded==seen:
            return sorted(seen)
        seen=expanded

def check_candidate(request, candidate):
    expected=reachability(request)
    valid=type(candidate) is list and candidate==expected
    return {"status":"matches_reference" if valid else "rejected","request_sha256":hashlib.sha256(canonical(request).encode()).hexdigest(),"candidate_sha256":hashlib.sha256(canonical(candidate).encode()).hexdigest(),"authority":"none"}

def integration_status(record):
    required={"project","revision","license","source_sha256","audit_receipt"}
    if not isinstance(record,dict) or not required<=record.keys() or any(not isinstance(record[k],str) or not record[k] for k in required):
        return "unresolved"
    return "review_required"
