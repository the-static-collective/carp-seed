/* Finite positive binary relational composition: H(x,z) :- L(x,y), R(y,z). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#define N 16
#define P 8
#define R 32
static unsigned char facts[P][N][N];
static int rules[R][3],nr;
static int num(const char*s,int max,int*out){
 char*e;long v;errno=0;v=strtol(s,&e,10);
 if(errno||e==s||*e||v<0||v>=max)return 0;
 *out=(int)v;return 1;
}
int main(int argc,char**argv){
 int i,p,x,y,z,h,l,r,changed,q,a,b;
 if(argc<4||argc>8300||!num(argv[1],P,&q)||!num(argv[2],N,&a)||!num(argv[3],N,&b))return 2;
 for(i=4;i<argc;i+=4){
  if(argc-i<4)return 2;
  if(!strcmp(argv[i],"fact")){
   if(!num(argv[i+1],P,&p)||!num(argv[i+2],N,&x)||!num(argv[i+3],N,&y))return 2;
   facts[p][x][y]=1;
  }else if(!strcmp(argv[i],"rule")){
   if(nr==R||!num(argv[i+1],P,&h)||!num(argv[i+2],P,&l)||!num(argv[i+3],P,&r))return 2;
   rules[nr][0]=h;rules[nr][1]=l;rules[nr++][2]=r;
  }else return 2;
 }
 do{
  changed=0;
  for(i=0;i<nr;i++){
   h=rules[i][0];l=rules[i][1];r=rules[i][2];
   for(x=0;x<N;x++)for(y=0;y<N;y++)if(facts[l][x][y])
    for(z=0;z<N;z++)if(facts[r][y][z]&&!facts[h][x][z]){
     facts[h][x][z]=1;changed=1;
    }
  }
 }while(changed);
 puts(facts[q][a][b]?"true":"false");
 return 0;
}
