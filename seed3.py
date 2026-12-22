"""Generate a standalone, restricted compiler generator from specimen 000002."""
import ast
import json
import sys
from pathlib import Path

def emit_generator(policy, parent_source):
    if not isinstance(policy, dict) or set(policy) != {"primitives"}:
        raise ValueError("invalid policy")
    names = policy["primitives"]
    allowed = {"add": "+", "sub": "-", "mul": "*"}
    if not isinstance(names,list) or not names or any(not isinstance(n,str) or n not in allowed for n in names):
        raise ValueError("invalid primitives")
    tree = ast.parse(parent_source)
    matches = [n for n in tree.body if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id=="PRIMITIVES"]
    if len(matches)!=1:
        raise ValueError("parent shape mismatch")
    matches[0].value = ast.parse(repr({n:allowed[n] for n in sorted(set(names))}),mode="eval").body
    return "# Generated restricted compiler generator\n"+ast.unparse(tree)+"\n"

if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("usage: python seed3.py policy.json generator.py")
    parent=Path(__file__).with_name("seed2.py").read_text(encoding="utf-8")
    result=emit_generator(json.loads(Path(sys.argv[1]).read_text()),parent)
    with Path(sys.argv[2]).open("x",encoding="utf-8") as f:
        f.write(result)
