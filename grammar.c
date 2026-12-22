/* Typed prefix expressions: bounded depth, tokens and integer magnitude. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
typedef struct { long long n; int boolean; } Value;
static int pos,count;
static char **tokens;
static int parse(Value *out,int depth){
 const char *s; char *end; long long n; Value a,b,c;
 if(depth>16 || pos>=count) return 0;
 s=tokens[pos++];
 if(!strcmp(s,"true")||!strcmp(s,"false")){out->n=!strcmp(s,"true");out->boolean=1;return 1;}
 errno=0;n=strtoll(s,&end,10);
 if(!errno && end!=s && !*end && n>=-1000000 && n<=1000000){out->n=n;out->boolean=0;return 1;}
 if(strcmp(s,"add")&&strcmp(s,"sub")&&strcmp(s,"mul")&&strcmp(s,"eq")&&strcmp(s,"lt")&&strcmp(s,"and")&&strcmp(s,"or")&&strcmp(s,"if"))return 0;
 if(!parse(&a,depth+1)||!parse(&b,depth+1))return 0;
 if(!strcmp(s,"if")){
  if(!parse(&c,depth+1)||!a.boolean||b.boolean!=c.boolean)return 0;
  *out=a.n?b:c;return 1;
 }
 if(!strcmp(s,"and")||!strcmp(s,"or")){
  if(!a.boolean||!b.boolean)return 0;
  out->boolean=1;out->n=!strcmp(s,"and")?(a.n&&b.n):(a.n||b.n);return 1;
 }
 if(!strcmp(s,"eq")){
  if(a.boolean!=b.boolean)return 0;
  out->boolean=1;out->n=a.n==b.n;return 1;
 }
 if(a.boolean||b.boolean)return 0;
 if(!strcmp(s,"lt")){out->boolean=1;out->n=a.n<b.n;return 1;}
 out->boolean=0;
 if(!strcmp(s,"add"))out->n=a.n+b.n;
 else if(!strcmp(s,"sub"))out->n=a.n-b.n;
 else out->n=a.n*b.n;
 return out->n>=-1000000 && out->n<=1000000;
}
int main(int argc,char **argv){
 Value v;
 if(argc<2||argc>129)return 2;
 tokens=argv+1;count=argc-1;pos=0;
 if(!parse(&v,0)||pos!=count)return 2;
 if(v.boolean)puts(v.n?"true":"false");else printf("%lld\n",v.n);
 return 0;
}
