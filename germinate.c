/* Generate a restricted native constructor from a trusted INHABIT template. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int mask(const char *s) {
    if(!strcmp(s,"add")) return 1;
    if(!strcmp(s,"sub")) return 2;
    if(!strcmp(s,"mul")) return 4;
    return 0;
}
int main(int argc,char **argv) {
    int i,m=0,c;
    FILE *f;
    if(argc<3 || argc>5) return 2;
    for(i=2;i<argc;i++) {
        int bit=mask(argv[i]);
        if(!bit || (m&bit)) return 2;
        m|=bit;
    }
    f=fopen(argv[1],"rb");
    if(!f) return 3;
    printf("#define main carp_unrestricted_main\n");
    while((c=fgetc(f))!=EOF) putchar(c);
    if(ferror(f)){fclose(f);return 3;}
    fclose(f);
    printf("\n#undef main\nint main(int argc,char **argv){int bit=0;if(argc!=4)return 2;");
    printf("if(!strcmp(argv[1],\"add\"))bit=1;else if(!strcmp(argv[1],\"sub\"))bit=2;else if(!strcmp(argv[1],\"mul\"))bit=4;");
    printf("if(!(bit&%d))return 2;return carp_unrestricted_main(argc,argv);}\n",m);
    return ferror(stdout)?3:0;
}
