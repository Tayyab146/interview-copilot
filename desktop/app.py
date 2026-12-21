from responses import Responses
import sys
import voices
import os, tkinter as tk
from tkinter.scrolledtext import ScrolledText
from threading import Event
from queue import SimpleQueue
import engine as e

root=tk.Tk()
root.title("Interview Copilot   /   DevOps + HPC")
root.geometry('680x770' if sys.platform == 'darwin' else '610x740')
root.minsize(490,540)
root.attributes('-topmost',True)
bg,card,ink,mint='#101824','#1c2a3b','#eef4ff','#6de4c1'
root.configure(bg=bg,padx=16,pady=12)
mac = sys.platform == 'darwin'
family = 'Helvetica' if mac else 'Segoe UI'
root.option_add('*Font','Helvetica 13' if mac else '{Segoe UI} 10')
events=SimpleQueue()
history=[]
answers=Responses()
local=tk.BooleanVar(value=True)
def credential():
    return None if local.get() else key.get().strip()

def switch():
    reset()
    field.config(state='disabled' if local.get() else 'normal')
    check_button.config(state='disabled' if local.get() else 'normal',text='Check key')
    notice.set('Everyone agrees to local voice matching and AI assistance.' if local.get()
               else 'Everyone agrees to local voice matching, AI help and sending audio, profile and transcript to OpenAI.')
    write(out,'Local • Start Ollama and run ollama pull qwen2.5:3b. First listen downloads the speech model.' if local.get()
          else 'Cloud • Paste one OpenAI project key. Check key contacts api.openai.com for the model list only.',True)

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
                   relief='flat',padx=10,pady=6,font=(family,size+2 if mac else size))
    b.pack(fill='both',expand=size>10)
    return b

out=None
copy_timer=None

def copy_response():
    global copy_timer
    text=out.get('1.0','end-1c')
    if not text:
        return
    if copy_timer:
        root.after_cancel(copy_timer)
    try:
        root.clipboard_clear()
        root.clipboard_append(text)
        copy_button.config(text='Copied!')
    except tk.TclError:
        copy_button.config(text='Retry')
    copy_timer=root.after(1400,lambda:copy_button.config(text='Copy'))

def write(b,s,clear=False):
    if b is out:
        if clear:
            copy_button.config(state='disabled',text='Copy')
        elif s:
            copy_button.config(state='normal')
    b.config(state='normal')
    if clear:
        b.delete('1.0','end')
    b.insert('end',s)
    b.see('end')
    b.config(state='disabled')

def navigation():
    count=len(answers.items)
    back.config(state='normal' if answers.index>0 else 'disabled')
    for control in (forward,latest):
        control.config(state='disabled' if answers.latest else 'normal')
    position.config(text=f'Answer {answers.index+1} of {count}')

def browse(step):
    answers.move(step)
    write(out,answers.visible,True)
    copy_button.config(state='normal' if answers.visible else 'disabled')
    out.yview_moveto(0)
    navigation()

def display_error(message):
    if answers.items:
        write(log,'Copilot • '+message+'\n')
    else:
        write(out,message,True)

def send(source):
    return lambda kind,value:events.put((source,kind,value))

def generate(style=None):
    global reply
    if style:
        mode.set(style)
        for name,control in styles.items():
            control.config(fg=mint if name==style else ink)
    context=e.question_context(profile.get('1.0','end'),history)
    if not context:
        return
    reply.set()
    reply=Event()
    if credential() == '':
        display_error('Enter an OpenAI API key above to get suggestions.')
        return
    if local.get() and not audio: status.set('Local • Audio off')
    e.launch(e.answer,credential(),mode.get(),context,send(reply),reply)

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
    picker.config(state='normal')
    toggle.config(text='Start listening')
    status.set('Idle   /   Audio off')

def start():
    if audio:
        halt()
        return
    global_start()

def global_start():
    global audio
    if not consent.get() or credential() == '':
        status.set('Add key and confirm consent')
        return
    picker.config(state='disabled')
    audio=Event()
    toggle.config(text='Stop')
    status.set('Opening devices…')
    e.launch(e.capture,audio,send(audio),credential(),source.get())

def reset():
    global diagnostic
    diagnostic=None
    halt()
    invalidate_check()
    history.clear()
    answers.clear()
    navigation()
    for b in (log,out):
        write(b,'',True)
    profile.delete('1.0','end')
    entry.delete(0,'end')
    consent.set(False)

diagnostic=None

def invalidate_check(*args):
    global diagnostic
    diagnostic=None
    if audio is not None and not local.get():
        halt()
        status.set('Key changed • restart listening')
    check_button.config(state='disabled' if local.get() else 'normal',text='Check key')

def verify_key():
    global diagnostic
    if not credential():
        display_error('Enter an OpenAI project key first.')
        return
    diagnostic=Event()
    check_button.config(state='disabled',text='Checking…')
    e.launch(e.check_key,credential(),send(diagnostic))

def poll():
    while not events.empty():
        src,k,v=events.get()
        if src is diagnostic and k=='diagnostic':
            check_button.config(state='normal',text='Check key')
            display_error(v)
        elif src is reply and not src.is_set():
            if k=='error':
                display_error(v)
            elif k=='token':
                first=answers.stream is not src
                if answers.append(src,v):
                    if first:
                        write(out,'',True)
                    write(out,v)
                if first and answers.stream is src:
                    navigation()
        elif src is audio:
            if k in (e.LOCAL,e.REMOTE,voices.UNKNOWN):
                turn(k,v)
            elif k=='live':
                status.set(v)
            elif k in ('ended','error'):
                halt()
                status.set('Audio stopped')
                if v: display_error(v)
    root.after(40,poll)

top=row()
label(top,'COPILOT    /    DEVOPS + HPC')
tk.Label(top,textvariable=status,bg=bg,fg=ink).pack(side='right')
config=row()
tk.Checkbutton(config,text='Local',variable=local,command=switch,bg=bg,fg=mint,selectcolor=card).pack(side='left')
label(config,'API key   ')
field=tk.Entry(config,width=8,textvariable=key,show='•',bg=card,fg=ink,insertbackground=ink)
field.pack(side='left',fill='x',expand=True)
check_button=button(config,'Check key',verify_key)
key.trace_add('write',invalidate_check)
button(config,'Reset',reset)
toggle=button(config,'Start listening',start)
source=tk.StringVar(value=voices.MIC if mac else voices.SYSTEM)
inputs=row()
label(inputs,'Audio   ')
picker=tk.OptionMenu(inputs,source,*voices.MODES)
picker.config(bg=card,fg=ink,highlightthickness=0)
picker.pack(side='left')
label(inputs,'  Shared audio • candidate speaks first')
consent=tk.BooleanVar()
notice=tk.StringVar()
tk.Checkbutton(root,textvariable=notice,
               command=lambda: None if consent.get() else halt(),variable=consent,bg=bg,fg=ink,selectcolor=card,wraplength=450).pack(anchor='w')
label(row(),'CANDIDATE FACTS + JOB DESCRIPTION    /    optional')
profile=box(2)
label(row(),'CONVERSATION')
log=box(5)
write(log,'')
controls=row()
styles={}
for m in e.MODES:
    styles[m]=button(controls,m,lambda x=m:generate(x))
styles[mode.get()].config(fg=mint)
nav=row()
back=button(nav,'←',lambda:browse(-1))
position=tk.Label(nav,bg=bg,fg=mint,width=17)
position.pack(side='left')
forward=button(nav,'→',lambda:browse(1))
latest=button(nav,'Latest',lambda:browse(len(answers.items)))
copy_button=tk.Button(nav,text='Copy',width=8,command=copy_response,
                      bg=mint,fg=bg,relief='flat',state='disabled')
copy_button.pack(side='right')
out=box(7,13)
write(out,'Type a practice question below or start listening. Only interviewer turns trigger suggestions. Your profile and recent conversation go to OpenAI with each request.')
bottom=row()
entry=tk.Entry(bottom,bg=card,fg=ink,insertbackground=ink)
entry.pack(side='left',fill='x',expand=True,ipady=6)
entry.bind('<Return>',manual)
button(bottom,'Ask  ↵',manual)
root.protocol('WM_DELETE_WINDOW',lambda:(halt(),root.destroy()))
switch()
poll()
root.mainloop()
