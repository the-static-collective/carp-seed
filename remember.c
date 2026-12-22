/* Canonical ancestry record. Digests are supplied claims, not computed here. */
#include <stdio.h>
#include <string.h>
static int digest(const char*s){
 if(strlen(s)!=64)return 0;
 for(;*s;s++)if(!strchr("0123456789abcdef",*s))return 0;
 return 1;
}
static int contract(const char*op,const char*in,const char*out){
 if(!strcmp(op,"and")||!strcmp(op,"or"))return !strcmp(in,"bool")&&!strcmp(out,"bool");
 if(!strcmp(op,"eq")||!strcmp(op,"lt"))return !strcmp(in,"int")&&!strcmp(out,"bool");
 if(!strcmp(op,"add")||!strcmp(op,"sub")||!strcmp(op,"mul")||!strcmp(op,"min")||!strcmp(op,"max"))return !strcmp(in,"int")&&!strcmp(out,"int");
 return 0;
}
int main(int argc,char**v){
 if(argc!=8||!contract(v[1],v[2],v[3]))return 2;
 for(int i=4;i<8;i++)if(!digest(v[i]))return 2;
 printf("CARP-ANCESTRY/1\noperation=%s\ninput=%s\noutput=%s\nparent=%s\nconstructor=%s\nsource=%s\nobservation=%s\nauthority=none\n",v[1],v[2],v[3],v[4],v[5],v[6],v[7]);
 return fflush(stdout)||ferror(stdout)?3:0;
}
