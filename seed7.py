"""Deterministic bounded capability planning with explicit evidence."""
from itertools import combinations
from seed6 import CAPABILITIES, differentiate

def plan(requirements, offers, budget):
    if type(budget) is not int or budget<0:
        raise ValueError("invalid budget")
    if not isinstance(requirements,list) or any(not isinstance(x,str) for x in requirements):
        raise ValueError("invalid requirements")
    if not isinstance(offers,dict) or any(k not in CAPABILITIES for k in offers):
        raise ValueError("invalid offers")
    for offer in offers.values():
        if set(offer)!={"cost","provides"} or type(offer["cost"]) is not int or offer["cost"]<0 or not isinstance(offer["provides"],list) or any(not isinstance(x,str) for x in offer["provides"]):
            raise ValueError("invalid offer")
    needed=set(requirements)
    candidates=[]
    for n in range(1,len(offers)+1):
        for profile in combinations(sorted(offers),n):
            cost=sum(offers[k]["cost"] for k in profile)
            covered=set().union(*(set(offers[k]["provides"]) for k in profile))
            if needed<=covered and cost<=budget:
                candidates.append((cost,n,profile))
    if not candidates:
        return {"status":"unresolved","requirements":sorted(needed)}
    cost,_,profile=min(candidates)
    source,receipt=differentiate(list(profile))
    return {"status":"candidate","cost":cost,"profile":list(profile),"source":source,"receipt":receipt,"evidence":"declared offers only; behavior unverified"}
