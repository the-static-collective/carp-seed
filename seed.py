"""Original, dependency-free bounded compiler construction specimen."""
import json, operator
OPS={'add':operator.add,'sub':operator.sub,'mul':operator.mul}

def validate(spec):
    if not isinstance(spec,dict) or not spec or any(not isinstance(k,str) or v not in OPS for k,v in spec.items()): raise ValueError('unsupported language')
    return dict(sorted(spec.items()))

def interpret(spec,tree,x):
    if type(tree) is int:return tree
    if tree=='x':return x
    op,a,b=tree
    return OPS[spec[op]](interpret(spec,a,x),interpret(spec,b,x))

def compiler(spec):
    spec=validate(spec)
    def compile_tree(tree):
        if type(tree) is int:return [('const',tree)]
        if tree=='x':return [('arg',None)]
        op,a,b=tree
        return compile_tree(a)+compile_tree(b)+[(spec[op],None)]
    return compile_tree

def run(code,x):
    stack=[]
    for op,v in code:
        if op=='const':stack.append(v)
        elif op=='arg':stack.append(x)
        else:
            b,a=stack.pop(),stack.pop();stack.append(OPS[op](a,b))
    if len(stack)!=1:raise ValueError('invalid stack')
    return stack[0]

def compile_generator(description):
    # Compile a bounded generator description into a callable generator.
    allowed=tuple(description['allowed'])
    if not allowed or any(op not in OPS for op in allowed):raise ValueError('unsupported generator')
    def generate(spec):
        spec=validate(spec)
        if not set(spec.values())<=set(allowed):raise ValueError('outside generator contract')
        return compiler(spec)
    return generate

def construct(description):
    # Compile a constructor description into a generator-producing instrument.
    ceiling=frozenset(description['ceiling'])
    if not ceiling<=OPS.keys():raise ValueError('unsupported constructor')
    def make_generator(desc):
        if not set(desc['allowed'])<=ceiling:raise ValueError('outside constructor contract')
        return compile_generator(desc)
    return make_generator

if __name__=='__main__':
    constructor=construct({'ceiling':['add','sub','mul']})
    generator=constructor({'allowed':['add','mul']})
    spec={'combine':'add','scale':'mul'}
    tree=['combine',['scale','x',3],2]
    code=generator(spec)(tree)
    checks=[{'x':x,'actual':run(code,x),'expected':3*x+2} for x in range(-20,21)]
    assert all(c['actual']==c['expected']==interpret(spec,tree,c['x']) for c in checks)
    try:generator({'bad':'sub'})
    except ValueError:pass
    else:raise AssertionError('contract escaped')
    print(json.dumps({'language':spec,'bytecode':code,'checks':len(checks),'status':'PASS'},indent=2))
