/* English DOS server, read the output of NET SHARE on our private template.
   Exit 0 already present, 1 absent, 2 unknown/error. Never changes a share. */
#include <stdio.h>
#include <string.h>
int main(int argc,char **argv) {
    char line[260],name[81],kind[81],host[20];
    FILE *fp;int count=0,rows=0,complete=0,correct=0,empty=0;
    if(argc!=3||strlen(argv[1])!=1||!strchr("AB",argv[1][0]))return 2;
    if(strcmp(argv[2],"LAB")&&strcmp(argv[2],"PRN286"))return 2;
    sprintf(host,"\\\\R7%s",argv[1]);
    fp=fopen("C:\\W31LIST.TXT","rt");
    if(!fp)return 2;
    while(fgets(line,sizeof(line),fp)){
        if(strstr(line,"The list is empty."))empty=1;
        if(strstr(line,"Shared resources at ")&&strstr(line,host))correct=1;
        if(strstr(line,"Sharename")&&strstr(line,"Type"))rows=1;
        if(strstr(line,"The command completed successfully."))complete=1;
        if(!rows||sscanf(line,"%80s %80s",name,kind)!=2)continue;
        if(strcmp(name,argv[2]))continue;
        if(strcmp(kind,strcmp(name,"LAB")?"Print":"Disk")){fclose(fp);return 2;}
        count++;
    }
    if(ferror(fp)){fclose(fp);return 2;}
    fclose(fp);
    if(count>1)return 2;
    if(!count&&empty)return 1;
    if(!(complete&&rows&&correct))return 2;
    return count?0:1;
}
