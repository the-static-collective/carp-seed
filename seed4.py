"""CARP construction IR v1: bounded, deterministic, no dynamic execution."""
import ast
import hashlib
import json
from pathlib import Path
from seed3 import emit_generator

def digest(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def construct(recipe, parent):
    if not isinstance(recipe,list) or not 1 <= len(recipe) <= 64:
        raise ValueError("invalid recipe")
    env = {}
    trace = []
    output = None
    for step in recipe:
        if not isinstance(step,dict):
            raise ValueError("invalid step")
        op = step.get("op")
        if op == "DECLARE" and set(step)=={"op","name","primitives"}:
            name=step["name"]
            values=step["primitives"]
            if not isinstance(name,str) or not name.isidentifier() or name in env:
                raise ValueError("invalid binding")
            if not isinstance(values,list) or not values or any(not isinstance(v,str) or v not in {"add","sub","mul"} for v in values):
                raise ValueError("invalid primitives")
            env[name]=("policy",sorted(set(values)))
        elif op == "COMPOSE" and set(step)=={"op","name","left","right"}:
            name=step["name"]
            if not isinstance(name,str) or not name.isidentifier() or name in env:
                raise ValueError("invalid binding")
            a,b=env[step["left"]],env[step["right"]]
            if a[0]!= "policy" or b[0]!= "policy":
                raise ValueError("expected policies")
            env[name]=("policy",sorted(set(a[1]) & set(b[1])))
        elif op == "SPECIALIZE" and set(step)=={"op","name","policy"}:
            name=step["name"]
            if not isinstance(name,str) or not name.isidentifier() or name in env:
                raise ValueError("invalid binding")
            kind,values=env[step["policy"]]
            if kind!="policy":
                raise ValueError("expected policy")
            env[name]=("source",emit_generator({"primitives":values},parent))
        elif op == "VERIFY" and set(step)=={"op","source"}:
            kind,source=env[step["source"]]
            if kind!="source":
                raise ValueError("expected source")
            ast.parse(source)
            env[step["source"]]=("syntax_checked",source)
        elif op == "EMIT" and set(step)=={"op","source"}:
            kind,source=env[step["source"]]
            if kind!="syntax_checked" or output is not None:
                raise ValueError("emit requires one syntax-checked source")
            output=source
        else:
            raise ValueError("unsupported construction instruction")
        trace.append({"step":len(trace),"op":op})
    if output is None:
        raise ValueError("no output")
    return output,{"ir":1,"parent_sha256":digest(parent),"recipe_sha256":digest(json.dumps(recipe,sort_keys=True,separators=(",",":"))),"output_sha256":digest(output),"trace":trace,"verification":"syntax only"}

if __name__=="__main__":
    import sys
    if len(sys.argv)!=3:
        raise SystemExit("usage: python seed4.py recipe.json generator.py")
    parent=Path(__file__).with_name("seed2.py").read_text(encoding="utf-8")
    source,receipt=construct(json.loads(Path(sys.argv[1]).read_text()),parent)
    with Path(sys.argv[2]).open("x",encoding="utf-8") as f:
        f.write(source)
    print(json.dumps(receipt,sort_keys=True))
