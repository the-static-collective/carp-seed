/* Native bounded recipe constructor. Input: add|sub|mul, operands a|b|integer. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
static int operand(const char *s, char *out, size_t n) {
    char *end;
    long v;
    if (!strcmp(s,"a") || !strcmp(s,"b")) { snprintf(out,n,"%s",s); return 1; }
    errno=0;
    v=strtol(s,&end,10);
    if(errno || end==s || *end || v < -1000000L || v > 1000000L) return 0;
    snprintf(out,n,"%ldLL",v);
    return 1;
}
int main(int argc,char **argv) {
    char left[32],right[32],op;
    if(argc!=4) return 2;
    if(!strcmp(argv[1],"add")) op='+';
    else if(!strcmp(argv[1],"sub")) op='-';
    else if(!strcmp(argv[1],"mul")) op='*';
    else return 2;
    if(!operand(argv[2],left,sizeof left)||!operand(argv[3],right,sizeof right)) return 2;
    printf("#include <stdio.h>\n#include <stdlib.h>\n#include <errno.h>\n");
    printf("static int arg(const char*s,long long*v){char*e;errno=0;*v=strtoll(s,&e,10);return !errno&&e!=s&&!*e&&*v>=-1000000LL&&*v<=1000000LL;}\n");
    printf("int main(int argc,char**argv){long long a,b;if(argc!=3||!arg(argv[1],&a)||!arg(argv[2],&b))return 2;printf(\"%%lld\\n\",(%s)%c(%s));return 0;}\n",left,op,right);
    return ferror(stdout)?3:0;
}
