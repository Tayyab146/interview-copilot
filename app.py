import os, tkinter as tk
from tkinter.scrolledtext import ScrolledText
from threading import Event
from queue import SimpleQueue
import engine as e

root=tk.Tk()
root.title("Interview Copilot   /   DevOps + HPC")
root.geometry("560x680")
root.minsize(490,540)
root.attributes('-topmost',True)
bg,card,ink,mint='#101824','#1c2a3b','#eef4ff','#6de4c1'
root.configure(bg=bg,padx=16,pady=12)
root.option_add('*Font','{Segoe UI} 10')
events=SimpleQueue()
history=[]
audio=None
reply=Event()
mode=tk.StringVar(value='Speak')
status=tk.StringVar(value='Idle   /   Audio off')
key=tk.StringVar(value=os.getenv('OPENAI_API_KEY',''))

def row():
    f=tk.Frame(root,bg=bg)
    f.pack(fill='x',pady=4)
    return f

def label(parent,text):
    tk.Label(parent,text=text,bg=bg,fg=mint).pack(side='left')

def button(parent,text,fn):
    b=tk.Button(parent,text=text,command=fn,bg=card,fg=ink,relief='flat',padx=9)
    b.pack(side='left',padx=2)
    return b

def box(n,size=10):
    b=ScrolledText(root,height=n,bg=card,fg=ink,insertbackground=ink,wrap='word',
                   relief='flat',padx=10,pady=6,font=('Segoe UI',size))
    b.pack(fill='both',expand=size>10)
    return b

def write(b,s,clear=False):
    b.config(state='normal')
    if clear:
        b.delete('1.0','end')
    b.insert('end',s)
    b.see('end')
    b.config(state='disabled')

def send(source):
    return lambda kind,value:events.put((source,kind,value))

def generate(style=None):
    global reply
    if style:
        mode.set(style)
    if not any(r==e.REMOTE for r,t in history):
        return
    reply.set()
    reply=Event()
    if not key.get().strip():
        write(out,'Enter an OpenAI API key above to get suggestions.',True)
        return
    write(out,'',True)
    context='Candidate facts and job description:\n'+profile.get('1.0','end')[:15000]
    context+='\nConversation:\n'+'\n'.join(r+': '+t for r,t in history[-24:])
    e.launch(e.answer,key.get().strip(),mode.get(),context,send(reply),reply)

def turn(role,text):
    if text.strip():
        history.append((role,text.strip()))
        write(log,role+'   '+text.strip()+'\n')
        if e.triggers(role,text):
            generate()

def manual(event=None):
    turn(e.REMOTE,entry.get())
    entry.delete(0,'end')

def halt():
    global audio
    if audio:
        audio.set()
    audio=None
    reply.set()
    toggle.config(text='Start listening')
    status.set('Idle   /   Audio off')

def start():
    if audio:
        halt()
        return
    global_start()

def global_start():
    global audio
    if not consent.get() or not key.get().strip():
        status.set('Add key and confirm consent')
        return
    audio=Event()
    toggle.config(text='Stop')
    status.set('Opening devices…')
    e.launch(e.capture,audio,send(audio),key.get().strip())

def reset():
    halt()
    history.clear()
    for b in (log,out):
        write(b,'',True)
    profile.delete('1.0','end')
    entry.delete(0,'end')
    consent.set(False)

def poll():
    while not events.empty():
        src,k,v=events.get()
        if src is reply and not src.is_set() and k=='token':
            write(out,v)
        elif src is audio:
            if k in (e.LOCAL,e.REMOTE):
                turn(k,v)
            elif k=='live':
                status.set(v)
            elif k in ('ended','error'):
                halt()
                status.set(v or 'Audio stopped')
    root.after(40,poll)

top=row()
label(top,'COPILOT    /    DEVOPS + HPC')
tk.Label(top,textvariable=status,bg=bg,fg=ink).pack(side='right')
config=row()
label(config,'API key   ')
tk.Entry(config,textvariable=key,show='•',bg=card,fg=ink,insertbackground=ink).pack(side='left',fill='x',expand=True)
button(config,'Reset',reset)
toggle=button(config,'Start listening',start)
consent=tk.BooleanVar()
tk.Checkbutton(root,text='Everyone agrees to AI assistance and sending mic + system audio to OpenAI',
               variable=consent,bg=bg,fg=ink,selectcolor=card,wraplength=450).pack(anchor='w')
label(row(),'CANDIDATE FACTS + JOB DESCRIPTION    /    optional')
profile=box(2)
label(row(),'CONVERSATION')
log=box(5)
write(log,'')
controls=row()
for m in e.MODES:
    button(controls,m,lambda x=m:generate(x))
tk.Label(controls,textvariable=mode,bg=bg,fg=mint).pack(side='right')
out=box(7,13)
write(out,'Type a practice question below or start listening. Only interviewer turns trigger suggestions. Your profile and recent conversation go to OpenAI with each request.')
bottom=row()
entry=tk.Entry(bottom,bg=card,fg=ink,insertbackground=ink)
entry.pack(side='left',fill='x',expand=True,ipady=6)
entry.bind('<Return>',manual)
button(bottom,'Ask  ↵',manual)
root.protocol('WM_DELETE_WINDOW',lambda:(halt(),root.destroy()))
poll()
root.mainloop()
