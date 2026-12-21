"""Build an x64 Windows online installer using Linux x86-64 GCC and GNU binutils."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess, os, hashlib, struct

root=Path(__file__).resolve().parents[1]
files=['desktop/app.py','desktop/engine.py','desktop/responses.py','desktop/voices.py','desktop/audio_inputs.py','requirements.txt','windows/prepare.cmd','windows/finish.cmd','windows/launch.py']
output=root/'windows'/'InterviewCopilotSetup.exe'
def run(*args):
    subprocess.run(args,check=True)

def compile_obj(src):
    run('gcc','-mabi=ms','-mno-red-zone','-ffreestanding','-fshort-wchar','-fno-asynchronous-unwind-tables','-fno-stack-protector','-fno-ident','-fno-pie','-fno-pic','-mcmodel=large','-c',src+'.c','-o',src+'.o')
    run('objcopy','-O','pe-x86-64',src+'.o',src+'.obj')

with TemporaryDirectory() as tmp:
    os.chdir(tmp)
    libs=[]
    for dll,exports in [('KERNEL32','ExitProcess GetEnvironmentVariableW'),('USER32','MessageBoxW'),('msvcrt','_wmkdir _wchdir _wsystem _wfopen fwrite fclose')]:
        Path('stub.c').write_text(''.join('void '+f+'(void){}\n' for f in exports.split()))
        compile_obj('stub')
        Path('api.def').write_text('LIBRARY '+dll+'.dll\nEXPORTS\n'+'\n'.join(exports.split()))
        libs.append(dll+'.a')
        run('ld','-mi386pep','--dll','-e',exports.split()[0],'--out-implib',libs[-1],'api.def','stub.obj','-o','stub.dll')
    Path('setup.c').write_bytes((root/'windows/setup.c').read_bytes())
    payload=[]
    with open('payload.h','w') as h,open('extract.h','w') as e:
        for i,name in enumerate(files):
            data=(root/name).read_bytes()
            if name.endswith('.cmd'):
                data=data.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')
            payload.append(data)
            print(f'const W name{i}[]=L"{Path(name).name}";',file=h)
            print(f'const unsigned char data{i}[]={{'+','.join(map(str,data))+'};',file=h)
            print(f'if(!save(name{i},data{i},sizeof(data{i}))) goto fail;',file=e)
    compile_obj('setup')
    # One RT_MANIFEST resource, ID 1, language neutral. Resolve its final RVA.
    manifest=(root/'windows/setup.manifest').read_bytes()
    def directory(key,offset):
        return struct.pack('<IIHHHHII',0,0,0,0,0,1,key,offset)
    for rva in (0,None):
        if rva is None:
            sections=subprocess.check_output(['objdump','-h',str(output)],text=True)
            rva=int(next(l for l in sections.splitlines() if '.rsrc' in l).split()[3],16)-0x140000000
        resource=directory(24,0x80000018)+directory(1,0x80000030)+directory(0,72)
        resource+=struct.pack('<IIII',rva+88,len(manifest),0,0)+manifest
        Path('manifest.bin').write_bytes(resource+bytes(-len(resource)%4))
        run('objcopy','-I','binary','-O','pe-x86-64','-B','i386:x86-64','--rename-section','.data=.rsrc,alloc,load,readonly,data,contents','manifest.bin','res.obj')
        run('ld','-mi386pep','--subsystem','console','--no-insert-timestamp','--image-base','0x140000000','--dynamicbase','--nxcompat','-e','start','setup.obj','res.obj',*libs,'-o',str(output))
    binary=output.read_bytes()
    assert binary[:2]==b'MZ' and all(d in binary for d in payload)
    run('python3',str(root/'windows/verify.py'),str(output),str(len(files)))
    print(hashlib.sha256(binary).hexdigest())
