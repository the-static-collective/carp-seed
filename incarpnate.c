/* Dedicated CARP guest PID 1; fixed commands, no shell. */
#include <stdio.h>
#include <unistd.h>
#include <sys/wait.h>
#include <fcntl.h>
static int run(char **args,const char *output){
 int status;pid_t p=fork();
 if(p<0)return 0;
 if(!p){
  if(output){int fd=open(output,O_WRONLY|O_CREAT|O_EXCL,0600);if(fd<0||dup2(fd,1)<0)_exit(125);close(fd);}
  execv(args[0],args);_exit(126);
 }
 return waitpid(p,&status,0)==p&&WIFEXITED(status)&&WEXITSTATUS(status)==0;
}
static int compile(char *src,char *out){
 char *args[]={"./cc","-Wl,-dynamic-linker=./lib/libc.so","-nostdlib","-nostdinc","-Iinclude","-B.","-o",out,"crt1.o","crti.o",src,"support.c","args.c","lib/libc.so","crtn.o",0};
 return run(args,0);
}
int main(void){
 char *generate[]={"./construct","lt","int","bool",0};
 char *first[]={"./child","4","7",0},*second[]={"./child","7","4",0};
 if(chdir("/")||!compile("construct.c","construct")||!run(generate,"child.c")||!compile("child.c","child"))goto fail;
 puts("CARP CASE 4 7");fflush(stdout);
 if(!run(first,0))goto fail;
 puts("CARP CASE 7 4");fflush(stdout);
 if(!run(second,0))goto fail;
 puts("CARP COMPLETE");fflush(stdout);
 for(;;)pause();
 fail:puts("CARP FAILURE");fflush(stdout);for(;;)pause();
}
