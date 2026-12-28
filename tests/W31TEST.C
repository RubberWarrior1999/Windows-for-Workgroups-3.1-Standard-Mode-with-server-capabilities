/* WfW 3.1 Standard mode paired functional comparison. Only test resources
   mapped by our isolated DOS fixture. No direct write to the remote disk. */
#include <windows.h>
#include <string.h>
#include "NODE.H"
static char buf[2048],check[2048];
static int valid=1;
static void line(LPCSTR text){
    HFILE h=_lopen("C:\\W31.LOG",OF_WRITE);
    UINT n=lstrlen(text);
    if(h==HFILE_ERROR)h=_lcreat("C:\\W31.LOG",0);
    if(h==HFILE_ERROR){valid=0;return;}
    if(_llseek(h,0L,2)<0||_lwrite(h,text,n)!=n||_lwrite(h,"\r\n",2)!=2)valid=0;
    if(_lclose(h)==HFILE_ERROR)valid=0;
}
static void pump(DWORD ms){
    MSG m;DWORD b=GetTickCount();
    do{while(PeekMessage(&m,NULL,0,0,PM_REMOVE)){TranslateMessage(&m);DispatchMessage(&m);}Yield();}
    while(GetTickCount()-b<ms);
}
static int copy_exact(LPCSTR source,LPCSTR dest,UINT len){
    HFILE in,out,readback;UINT take,remain=len;
    int ok=1;
    in=_lopen(source,OF_READ|OF_SHARE_DENY_WRITE);if(in==HFILE_ERROR){line("OPEN_SOURCE_FAILED");return 0;}
    out=_lcreat(dest,0);if(out==HFILE_ERROR){_lclose(in);line("CREATE_FAILED");return 0;}
    while(ok&&remain){
        take=remain>sizeof(buf)?sizeof(buf):remain;
        if(_lread(in,buf,take)!=take||_lwrite(out,buf,take)!=take)ok=0;
        remain-=take;
    }
    if(_lread(in,buf,1)!=0)ok=0;
    if(_lclose(out)==HFILE_ERROR)ok=0;
    if(_llseek(in,0L,0)!=0)ok=0;
    readback=_lopen(dest,OF_READ|OF_SHARE_DENY_WRITE);
    if(readback==HFILE_ERROR)ok=0;
    remain=len;
    while(ok&&remain){
        take=remain>sizeof(buf)?sizeof(buf):remain;
        if(_lread(in,buf,take)!=take||_lread(readback,check,take)!=take||memcmp(buf,check,take))ok=0;
        remain-=take;
    }
    if(readback!=HFILE_ERROR){
        if(_lread(readback,check,1)!=0)ok=0;
        if(_lclose(readback)==HFILE_ERROR)ok=0;
    }
    if(_lclose(in)==HFILE_ERROR)ok=0;
    return ok;
}
static int rawjob(void){
    HFILE out;UINT n=lstrlen(RAWJOB),written;int closed;char s[80];
    /* Keep the control. Try the DOS device spelling only after open failure.
       Never retry a write that could have reached the receiver. */
    out=_lopen("LPT2:",OF_WRITE);
    if(out==HFILE_ERROR){
        line("LPT2_COLON_OPEN_ERROR");
        out=_lopen("LPT2",OF_WRITE);
        if(out==HFILE_ERROR){line("LPT2_OPEN_ERROR");return 0;}
        line("LPT2_DEVICE_OPEN");
    }else line("LPT2_COLON_OPEN");
    written=_lwrite(out,RAWJOB,n);
    closed=_lclose(out);
    wsprintf(s,"DEVICE_WROTE=%u EXPECT=%u CLOSE=%d",written,n,closed);line(s);
    return written==n && closed==0;
}
static int gdi(void){
    HDC dc;DOCINFO di;TEXTMETRIC tm;UINT row,page;int ok;char t[112];
    dc=CreateDC("TTY","Generic / Text Only","LPT2:",NULL);
    if(!dc){line("NO_DC");return 0;}
    memset(&di,0,sizeof(di));di.cbSize=sizeof(di);di.lpszDocName="WFW31 286 " NODE;
    SelectObject(dc,GetStockObject(DEVICE_DEFAULT_FONT));
    ok=GetTextMetrics(dc,&tm)&&StartDoc(dc,&di)>0;
    for(page=1;page<=2&&ok;page++){
        ok=StartPage(dc)>0;
        for(row=0;row<8&&ok;row++){
            wsprintf(t,"WFW31_" NODE "_TO_" REMOTE "_GDI_PAGE_%u_ROW_%02u",page,row);
            ok=TextOut(dc,0,row*tm.tmHeight,t,lstrlen(t))!=0;
        }
        if(ok)ok=EndPage(dc)>0;
    }
    if(ok)ok=EndDoc(dc)>0;else AbortDoc(dc);
    if(!DeleteDC(dc))ok=0;
    return ok;
}
/* Only for two new laboratory desktops. Refuse any pre-existing application
   windows. Print the other desktop's text through the original Notepad menu. */
static HWND waiting(LPCSTR cls,int present){
    HWND w;DWORD t=GetTickCount();
    do{
        w=FindWindow(cls,NULL);
        if((w!=NULL)==present)return w;
        pump(100);
    }while(GetTickCount()-t<15000UL);
    return w;
}
static int desktop_start(void){
    DWORD t=GetTickCount();HFILE f;int got=0;
    if(GetWinFlags()!=0x13UL||!FindWindow("Progman",NULL))return 0;
    if(WinExec("WGSTART.EXE",SW_SHOWNORMAL)<32)return 0;
    do{
        pump(200);
        f=_lopen("C:\\GRPINIT.LOG",OF_READ|OF_SHARE_DENY_NONE);
        if(f!=HFILE_ERROR){
            UINT nb=_lread(f,buf,sizeof(buf)-1);
            _lclose(f);
            if(nb<sizeof(buf)){buf[nb]=0;if(strstr(buf,"GRPINIT_DONE_FUNCTIONAL"))got=1;}
        }
    }while(!got && GetTickCount()-t<25000UL);
    if(got)line("PROGMAN_CREATED_3_ITEMS");
    return got;
}
static int desktop_apps(void){
    HWND fm,child,note,edit;HMENU menu;int i,id=-1;char s[260];
    if(FindWindow("Notepad",NULL)||FindWindow("WFS_Frame",NULL))return 0;
    if(WinExec("WINFILE.EXE",SW_SHOWNORMAL)<32)return 0;
    fm=waiting("WFS_Frame",1);
    if(!fm){line("WINFILE_MISSING");return 0;}
    pump(2100);
    child=GetLastActivePopup(fm);
    if(child&&child!=fm){line("WINFILE_PROMPT");return 0;}
    line("WINFILE_OPEN");
    PostMessage(fm,WM_CLOSE,0,0);
    if(waiting("WFS_Frame",0)){line("WINFILE_BUSY");return 0;}
    if(WinExec("NOTEPAD.EXE H:\\LETTER.TXT",SW_SHOWNORMAL)<32)return 0;
    note=waiting("Notepad",1);if(!note)return 0;
    pump(1000);
    edit=GetWindow(note,GW_CHILD);
    while(edit){
        GetClassName(edit,s,sizeof(s));
        if(!lstrcmpi(s,"Edit"))break;
        edit=GetWindow(edit,GW_HWNDNEXT);
    }
    if(!edit){line("NO_EDIT");return 0;}
    {
        const char *expected="Windows for Workgroups 3.1\r\nWFW31_DESKTOP_" REMOTE "\r\nRemote document from " REMOTE " on 80286\r\n";
        DWORD t=GetTickCount();HFILE hit;UINT seen;char rec[100];
        int exact=0;
        do{
            s[0]=0;
            {
                HWND first=edit;char cls[32];UINT count=0;
                note=FindWindow("Notepad",NULL);
                if(!note)return 0;
                edit=GetWindow(note,GW_CHILD);
                seen=0;
                while(edit&&count++<16){
                    GetClassName(edit,cls,sizeof(cls));
                    if(!lstrcmpi(cls,"Edit")&&IsWindowVisible(edit)){
                        UINT direct=GetWindowText(edit,s,sizeof(s));
                        s[0]=0;
                        seen=(UINT)SendMessage(edit,WM_GETTEXT,sizeof(s),(LPARAM)(LPSTR)s);
                        wsprintf(rec,"EDIT initial=%u valid=%d live=%u direct=%u message=%u",(UINT)first,IsWindow(first),(UINT)edit,direct,seen);
                        line(rec);break;
                    }
                    edit=GetWindow(edit,GW_HWNDNEXT);
                }
            }
            if(seen==lstrlen(expected)&&!lstrcmp(s,expected)){exact=1;break;}
            pump(250);
        }while(GetTickCount()-t<12000UL);
        wsprintf(rec,"DOCUMENT_BYTES=%u EXPECTED=%u WAIT=%lu",seen,lstrlen(expected),GetTickCount()-t);line(rec);
        hit=_lcreat("C:\\DOCREAD.BIN",0);
        if(hit==HFILE_ERROR)return 0;
        if(_lwrite(hit,s,seen)!=seen){_lclose(hit);return 0;}
        if(_lclose(hit)==HFILE_ERROR)return 0;
        if(!exact){line("TEXT_MISMATCH");return 0;}
    }
    line("NOTEPAD_TEXT_EXACT");
    menu=GetSubMenu(GetMenu(note),0);
    if(!menu)return 0;
    for(i=0;i<GetMenuItemCount(menu);i++){
        if(GetMenuString(menu,i,s,sizeof(s),MF_BYPOSITION)&&!lstrcmpi(s,"&Print"))id=GetMenuItemID(menu,i);
    }
    if(id<0){line("NO_PRINT_ITEM");return 0;}
    line("NOTEPAD_PRINT");
    SendMessage(note,WM_COMMAND,id,0);
    pump(14000);
    if(!IsWindow(note)||GetLastActivePopup(note)!=note||SendMessage(edit,EM_GETMODIFY,0,0))return 0;
    PostMessage(note,WM_CLOSE,0,0);
    if(waiting("Notepad",0))return 0;
    line("APPLICATIONS_CLOSED");
    return FindWindow("Progman",NULL)!=NULL;
}

static int exchange(void){
    int a,b,c,d;DWORD t;char text[180];
    if(GetWinFlags()!=0x13UL||!GetModuleHandle("MSNET")){line("WRONG_PROFILE");return 0;}
    line("WFW31_286_MSNET_" NODE);
    t=GetTickCount();
    a=copy_exact("H:\\" REMOTE "DATA.BIN","C:\\FROM" REMOTE ".BIN",REMOTE_BYTES);
    wsprintf(text,"READ ok=%d ms=%lu",a,GetTickCount()-t);line(text);
    t=GetTickCount();
    b=copy_exact("C:\\LAB\\" NODE "DATA.BIN","H:\\" NODE "SENT.BIN",LOCAL_BYTES);
    wsprintf(text,"WRITE ok=%d ms=%lu",b,GetTickCount()-t);line(text);
    t=GetTickCount();
    c=rawjob();
    wsprintf(text,"RAW ok=%d ms=%lu",c,GetTickCount()-t);line(text);
    pump(1600UL);t=GetTickCount();
    d=gdi();
    wsprintf(text,"GDI ok=%d ms=%lu",d,GetTickCount()-t);line(text);
    pump(4000UL);
    return a&&b&&c&&d&&valid&&GetWinFlags()==0x13UL;
}
static int signal_key(int code){
    DWORD t=GetTickCount();
    while(GetTickCount()-t<155000UL){
        if(GetAsyncKeyState(code)&0x8000)return 1;
        pump(20UL);
    }
    line("SIGNAL_TIMEOUT");return 0;
}
int PASCAL WinMain(HINSTANCE h,HINSTANCE prev,LPSTR args,int show){
    char out[100];int ok;
    (void)h;(void)show;
    if(prev||*args)return 1;
    if(!desktop_start()){line("DESKTOP_FAILED");return 3;}
    wsprintf(out,"WIN flags=%08lX version=%04X driver=%u",GetWinFlags(),LOWORD(GetVersion()),(UINT)GetModuleHandle("MSNET"));line(out);
    line("READY_F6");
    if(!signal_key(VK_F6))return 2;
    ok=exchange();if(ok)ok=desktop_apps();line(ok?"END_PASS":"END_FAIL");
    if(!signal_key(VK_F7))return 3;
    line("EXIT_REQUEST");ExitWindows(0,0);return ok?0:1;
}
