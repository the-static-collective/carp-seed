/* Native replay of trusted canonical ancestry. POSIX host; no shell. */
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/wait.h>
#include <sys/stat.h>
static int digest(const char*s){return strlen(s)==64&&strspn(s,"0123456789abcdef")==64;}
static int field(FILE*f,const char*k,char*v,size_t n){
 char line[160];size_t l=strlen(k),z;
 if(!fgets(line,sizeof line,f)||strncmp(line,k,l)||line[l]!='=')return 0;
 z=strlen(line);if(z<=l+1||line[z-1]!='\n'||z-l-2>=n)return 0;
 line[z-1]=0;strcpy(v,line+l+1);return 1;
}
static int run(char *const args[],const char*out){
 pid_t p=fork();int s;
 if(p<0)return 0;
 if(!p){if(out){int fd=open(out,O_WRONLY|O_CREAT|O_EXCL,0600);if(fd<0||dup2(fd,1)<0)_exit(125);close(fd);}execv(args[0],args);_exit(126);}
 return waitpid(p,&s,0)==p&&WIFEXITED(s)&&WEXITSTATUS(s)==0;
}
static int hash(const char*tool,const char*path,char*out){
 int fd[2],s;pid_t p;char buf[4096];size_t n=0;ssize_t got;
 if(pipe(fd))return 0;
 p=fork();if(p<0){close(fd[0]);close(fd[1]);return 0;}
 if(!p){close(fd[0]);if(dup2(fd[1],1)<0)_exit(125);close(fd[1]);execl(tool,tool,path,(char*)0);_exit(126);}
 close(fd[1]);while((got=read(fd[0],buf+n,sizeof buf-n))>0){n+=(size_t)got;if(n==sizeof buf)break;}
 close(fd[0]);if(waitpid(p,&s,0)!=p||!WIFEXITED(s)||WEXITSTATUS(s)||n<66||buf[64]!=' ')return 0;
 memcpy(out,buf,64);out[64]=0;return digest(out);
}
static int contract(const char*op,const char*in,const char*out){
 if(!strcmp(op,"and")||!strcmp(op,"or"))return !strcmp(in,"bool")&&!strcmp(out,"bool");
 if(!strcmp(op,"eq")||!strcmp(op,"lt"))return !strcmp(in,"int")&&!strcmp(out,"bool");
 return (!strcmp(op,"add")||!strcmp(op,"sub")||!strcmp(op,"mul")||!strcmp(op,"min")||!strcmp(op,"max"))&&!strcmp(in,"int")&&!strcmp(out,"int");
}
int main(int argc,char**v){
 char op[16],in[16],out[16],parent[65],ctor[65],source[65],obs[65],auth[16],actual[65],header[32];FILE*f;
 /* record, trusted parent digest, trusted constructor digest, constructor path, hash tool, compiler, new directory */
 if(argc!=8||!digest(v[2])||!digest(v[3])||v[4][0]!='/'||v[5][0]!='/'||v[6][0]!='/')return 2;
 f=fopen(v[1],"rb");if(!f)return 2;
 int ok=fgets(header,sizeof header,f)&&!strcmp(header,"CARP-ANCESTRY/1\n")&&field(f,"operation",op,sizeof op)&&field(f,"input",in,sizeof in)&&field(f,"output",out,sizeof out)&&field(f,"parent",parent,sizeof parent)&&field(f,"constructor",ctor,sizeof ctor)&&field(f,"source",source,sizeof source)&&field(f,"observation",obs,sizeof obs)&&field(f,"authority",auth,sizeof auth)&&fgetc(f)==EOF&&!ferror(f);
 fclose(f);
 if(!ok||!contract(op,in,out)||!digest(parent)||!digest(ctor)||!digest(source)||!digest(obs)||strcmp(auth,"none")||strcmp(parent,v[2])||strcmp(ctor,v[3]))return 2;
 if(!hash(v[5],v[4],actual)||strcmp(actual,ctor))return 3;
 if(mkdir(v[7],0700)||chdir(v[7]))return 3;
 char *gen[]={v[4],op,in,out,0};
 char *cc[]={v[6],"child.c","-o","child",0};
 if(!run(gen,"child.c")||!hash(v[5],"child.c",actual)||strcmp(actual,source)||!run(cc,0))return 3;
 puts("CARP REPLAY SOURCE MATCHED; BEHAVIOR UNVERIFIED");
 return 0;
}
