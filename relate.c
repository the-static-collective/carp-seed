/* Finite directed relation over identifiers 0..63. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
static unsigned char edges[64][64];
static int id(const char *s,int *out){
 char *e; long n; errno=0;n=strtol(s,&e,10);
 if(errno||e==s||*e||n<0||n>=64)return 0;
 *out=(int)n;return 1;
}
int main(int argc,char **argv){
 int a,b,x,y,i,j,k;
 if(argc<4||argc>8196||(argc-4)%2)return 2;
 if(strcmp(argv[1],"edge")&&strcmp(argv[1],"reach"))return 2;
 if(!id(argv[2],&a)||!id(argv[3],&b))return 2;
 for(i=4;i<argc;i+=2){
  if(!id(argv[i],&x)||!id(argv[i+1],&y))return 2;
  edges[x][y]=1;
 }
 if(!strcmp(argv[1],"reach"))
  for(k=0;k<64;k++)for(i=0;i<64;i++)for(j=0;j<64;j++)
   edges[i][j]|=edges[i][k]&edges[k][j];
 puts(edges[a][b]?"true":"false");
 return 0;
}
