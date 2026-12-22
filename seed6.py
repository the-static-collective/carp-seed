"""Differentiated standalone descendants from a bounded capability catalog."""
import ast
import hashlib
import json

CAPABILITIES = {
    "LOGIC": "def operate(facts):\n    return sorted({b for a,b in facts if a == 'true'})\n",
    "LEX": "def operate(words):\n    return [word.casefold() for word in words]\n",
    "HEARTH": "def operate(state):\n    return {'water': state['water'], 'flour': state['flour'], 'product': 'dough'} if state['water'] > 0 and state['flour'] > 0 else None\n",
    "WITNESS": "def operate(pair):\n    return pair[0] == pair[1]\n",
    "FORGE": "def operate(spec):\n    return 'def calculate(a,b):\\n    return a+b\\n' if spec == 'add' else None\n",
    "SEED": "def operate(spec):\n    return sorted(set(spec))\n",
}

def differentiate(profile):
    if not isinstance(profile,list) or not profile or any(not isinstance(x,str) or x not in CAPABILITIES for x in profile):
        raise ValueError("unknown capability")
    names=sorted(set(profile))
    parts=[]
    for name in names:
        tree=ast.parse(CAPABILITIES[name])
        tree.body[0].name=name.lower()
        parts.append(ast.unparse(tree))
    source="\n\n".join(parts)+"\n"
    ast.parse(source)
    return source, {"profile":names,"sha256":hashlib.sha256(source.encode()).hexdigest(),"verification":"syntax only"}
