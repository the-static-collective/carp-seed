/* Typed native instrument constructor; fixed audited emission vocabulary. */
#include <stdio.h>
#include <string.h>
struct operation {const char *name,*in,*out,*expr;};
static const struct operation ops[]={
 {"add","int","int","a+b"},{"sub","int","int","a-b"},
 {"mul","int","int","a*b"},{"eq","int","bool","a==b"},
 {"lt","int","bool","a<b"},{"and","bool","bool","a&&b"},
 {"or","bool","bool","a||b"},{"min","int","int","a<b?a:b"},
 {"max","int","int","a>b?a:b"}
};
int main(int argc,char **argv){
 unsigned i;const struct operation *o=0;
 if(argc!=4)return 2;
 for(i=0;i<sizeof ops/sizeof ops[0];i++)
  if(!strcmp(argv[1],ops[i].name)&&!strcmp(argv[2],ops[i].in)&&!strcmp(argv[3],ops[i].out))o=&ops[i];
 if(!o)return 2;
 puts("#include <stdio.h>\n#include <stdlib.h>\n#include <errno.h>");
 puts("static int read(const char*s,long long*v){char*e;errno=0;*v=strtoll(s,&e,10);return !errno&&e!=s&&!*e&&*v>=-1000000LL&&*v<=1000000LL;}");
 puts("int main(int argc,char**argv){long long a,b,v;if(argc!=3||!read(argv[1],&a)||!read(argv[2],&b))return 2;");
 if(!strcmp(o->in,"bool"))puts("if((a!=0&&a!=1)||(b!=0&&b!=1))return 2;");
 printf("v=(%s);\n",o->expr);
 if(!strcmp(o->out,"bool"))puts("puts(v?\"true\":\"false\");");
 else puts("if(v < -1000000LL || v > 1000000LL)return 2;printf(\"%lld\\n\",v);");
 puts("return 0;}");
 return ferror(stdout)?3:0;
}
