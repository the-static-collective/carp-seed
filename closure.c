/* Bounded native assembly recipe. Trusted local tools and source tree only. */
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include <sys/wait.h>
#include <sys/stat.h>
static int run(char *const a[]){
 pid_t p=fork();int s;
 if(p<0)return 0;
 if(!p){execv(a[0],a);_exit(126);}
 return waitpid(p,&s,0)==p&&WIFEXITED(s)&&WEXITSTATUS(s)==0;
}
int main(int argc,char **v){
 static const char *names[]={"construct","remember","replay"};
 char line[128],expected[128],source[4096],target[4096];
 FILE*f;int i;
 /* recipe, trusted source directory, absolute compiler, new output directory */
 if(argc!=5||v[2][0]!='/'||v[3][0]!='/'||v[4][0]!='/')return 2;
 f=fopen(v[1],"rb");if(!f)return 2;
 if(!fgets(line,sizeof line,f)||strcmp(line,"CARP-CLOSURE/1\n")){fclose(f);return 2;}
 for(i=0;i<3;i++){
  snprintf(expected,sizeof expected,"BUILD %s\n",names[i]);
  if(!fgets(line,sizeof line,f)||strcmp(line,expected)){fclose(f);return 2;}
 }
 if(!fgets(line,sizeof line,f)||strcmp(line,"WITNESS external\n")||fgetc(f)!=EOF||ferror(f)){fclose(f);return 2;}
 fclose(f);
 if(mkdir(v[4],0700))return 3;
 for(i=0;i<3;i++){
  int a=snprintf(source,sizeof source,"%s/%s.c",v[2],names[i]);
  int b=snprintf(target,sizeof target,"%s/%s",v[4],names[i]);
  if(a<0||b<0||a>=sizeof source||b>=sizeof target)return 3;
  char *args[]={v[3],source,"-o",target,0};
  if(!run(args))return 3;
 }
 puts("CARP CLOSURE BUILT; EXTERNAL WITNESS REQUIRED");
 return 0;
}
