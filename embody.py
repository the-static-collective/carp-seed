"""Emit bounded C arithmetic from CARP semantic trees."""
import json
import sys
from pathlib import Path

OPS={"add":"+","sub":"-","mul":"*"}
BOUND=1000000
MAX=9223372036854775807

def expression(node,depth=0):
    if depth>16:
        raise ValueError("depth")
    if type(node) is int and abs(node)<=BOUND:
        return str(node)+"LL",abs(node)
    if isinstance(node,str) and node in ("a","b"):
        return node,BOUND
    if isinstance(node,list) and len(node)==3 and isinstance(node[0],str) and node[0] in OPS:
        op,a,b=node
        left,l=expression(a,depth+1)
        right,r=expression(b,depth+1)
        bound=l*r if op=="mul" else l+r
        if bound>MAX:
            raise ValueError("possible overflow")
        return "("+left+OPS[op]+right+")",bound
    raise ValueError("invalid expression")

def emit(spec):
    if not isinstance(spec,dict) or set(spec)!={"expression"}:
        raise ValueError("invalid specification")
    expr,bound=expression(spec["expression"])
    return """#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
static int read_arg(const char *s, long long *v) {
    char *end;
    errno=0;
    *v=strtoll(s,&end,10);
    return !errno && end!=s && *end==0 && *v>=-1000000LL && *v<=1000000LL;
}
int main(int argc,char **argv) {
    long long a,b;
    if(argc!=3 || !read_arg(argv[1],&a) || !read_arg(argv[2],&b)) return 2;
    printf("%lld\\n", """+expr+""");
    return 0;
}
"""

if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("usage: python embody.py spec.json output.c")
    source=emit(json.loads(Path(sys.argv[1]).read_text()))
    with Path(sys.argv[2]).open("x",encoding="utf-8") as f:
        f.write(source)
