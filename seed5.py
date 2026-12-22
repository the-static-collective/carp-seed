"""Structural self-reconstruction experiment, not a self-hosted compiler."""
import ast
import hashlib
import json
import sys
from pathlib import Path

def encode(node):
    if isinstance(node, ast.AST):
        return {"node":type(node).__name__,"fields":{k:encode(v) for k,v in ast.iter_fields(node)}}
    if isinstance(node,list):
        return [encode(v) for v in node]
    if node is None or type(node) in (str,int,bool):
        return node
    raise ValueError("unsupported AST value")

def decode(value):
    if isinstance(value,list):
        return [decode(v) for v in value]
    if isinstance(value,dict):
        if set(value)!={"node","fields"}:
            raise ValueError("invalid node")
        cls=getattr(ast,value["node"],None)
        if not isinstance(cls,type) or not issubclass(cls,ast.AST):
            raise ValueError("invalid AST type")
        fields=value["fields"]
        if set(fields)!=set(cls._fields):
            raise ValueError("invalid fields")
        return cls(**{k:decode(fields[k]) for k in cls._fields})
    if value is None or type(value) in (str,int,bool):
        return value
    raise ValueError("invalid value")

def canonical(ir):
    return json.dumps(ir,sort_keys=True,separators=(",",":"),ensure_ascii=True)

def reconstruct(source):
    ir=encode(ast.parse(source))
    rebuilt=ast.unparse(ast.fix_missing_locations(decode(ir)))+"\n"
    if canonical(ir)!=canonical(encode(ast.parse(rebuilt))):
        raise ValueError("structural fixed point failed")
    return rebuilt,{"representation_sha256":hashlib.sha256(canonical(ir).encode()).hexdigest(),"source_sha256":hashlib.sha256(rebuilt.encode()).hexdigest(),"verification":"AST round trip only"}

if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("usage: python seed5.py descendant.py")
    source=Path(__file__).read_text(encoding="utf-8")
    rebuilt,receipt=reconstruct(source)
    with Path(sys.argv[1]).open("x",encoding="utf-8") as f:
        f.write(rebuilt)
    print(json.dumps(receipt,sort_keys=True))
