"""Bounded repair proposals; never modify ancestor or test files."""
import ast
import hashlib
import json

def digest(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def propose(source, filename, limit=8):
    if filename not in {"seed.py", *("seed%d.py"%i for i in range(2,9))}:
        raise ValueError("not an admitted source file")
    if type(limit) is not int or not 0<=limit<=8 or len(source)>65536:
        raise ValueError("invalid budget")
    candidates=[]
    # Only whitespace repairs for syntax failures; no semantic guessing.
    try:
        ast.parse(source)
        return []
    except SyntaxError:
        pass
    for rule,child in (("expand-tabs",source.expandtabs(4)),("strip-bom",source.lstrip("\ufeff")),("normalize-newlines",source.replace("\r\n","\n").replace("\r","\n"))):
        if child==source or any(c["source"]==child for c in candidates):
            continue
        try:
            ast.parse(child)
        except SyntaxError:
            continue
        candidates.append({"schema":"carp.repair/1","file":filename,"rule":rule,"parent_sha256":digest(source),"child_sha256":digest(child),"source":child,"verification":"syntax only","authority":"none"})
    return candidates[:limit]
