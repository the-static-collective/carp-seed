/* Bounded native semantic vocabulary. No dynamic source evaluation. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
static int number(const char *s,long long *v){
 char *e; errno=0; *v=strtoll(s,&e,10);
 return !errno && e!=s && !*e && *v>=-1000000LL && *v<=1000000LL;
}
int main(int argc,char **argv){
 long long a,b,c,d,result;
 if(argc<4 || !number(argv[2],&a)||!number(argv[3],&b)) return 2;
 if(argc==4){
  if(!strcmp(argv[1],"eq")) result=a==b;
  else if(!strcmp(argv[1],"lt")) result=a<b;
  else if(!strcmp(argv[1],"and") && (a==0||a==1) && (b==0||b==1)) result=a&&b;
  else if(!strcmp(argv[1],"or") && (a==0||a==1) && (b==0||b==1)) result=a||b;
  else if(!strcmp(argv[1],"min")) result=a<b?a:b;
  else if(!strcmp(argv[1],"max")) result=a>b?a:b;
  else return 2;
 } else if(argc==6 && !strcmp(argv[1],"if-lt") && number(argv[4],&c) && number(argv[5],&d)) result=a<b?c:d;
 else return 2;
 printf("%lld\n",result);
 return 0;
}
