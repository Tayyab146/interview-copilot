// Windows x64 per-user installer. No elevated privileges required.
typedef unsigned short W;
extern int MessageBoxW(void *,const W *,const W *,unsigned);
extern unsigned GetEnvironmentVariableW(const W *,W *,unsigned);
extern void ExitProcess(unsigned) __attribute__((noreturn));
extern int _wmkdir(const W *),_wchdir(const W *),_wsystem(const W *);
extern void *_wfopen(const W *, const W *);
extern unsigned long long fwrite(const void *,unsigned long long,unsigned long long,void *);
extern int fclose(void *);
#include "payload.h"
W base[32768];
const W title[]=L"Interview Copilot Setup";
const W folder[]=L"Interview Copilot";
const W envname[]=L"LOCALAPPDATA";
const W mode[]=L"wb";
const W finish[]=L"cmd.exe /d /c finish.cmd";
const W error[]=L"Setup could not finish. Check the installation folder in File Explorer:\n%LOCALAPPDATA%\\Interview Copilot\n\nOpen setup.log there if available. Check your connection and Python 3.13 installation before retrying.";
const W prompt[]=L"Install Interview Copilot for this user and launch it?\n\nSetup writes to %LOCALAPPDATA%\\Interview Copilot and creates a Start menu shortcut. It downloads Python 3.13 via WinGet if needed, plus Python packages from PyPI. Close any previous instance before continuing.\n\nLocal answers require Ollama. Cloud mode requires your own OpenAI key. Only use with everyone's permission.";
// Keep external linkage so ELF to COFF conversion retains the function relocation.
int save(const W *name, const unsigned char *bytes, unsigned count) {
    void *f=_wfopen(name,mode);
    if (!f) return 0;
    int ok=fwrite(bytes,1,count,f)==count;
    return fclose(f)==0 && ok;
}
void start(void) {
    if(MessageBoxW(0,prompt,title,0x24)!=6) ExitProcess(0);
    unsigned n=GetEnvironmentVariableW(envname,base,32768);
    if(!n || n>=32768 || _wchdir(base)) goto fail;
    _wmkdir(folder);
    if(_wchdir(folder)) goto fail;
    #include "extract.h"
    if(_wsystem(finish)) goto fail;
    ExitProcess(0);
fail:
    MessageBoxW(0,error,title,0x10);
    ExitProcess(1);
}
