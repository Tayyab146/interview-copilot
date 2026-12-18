(()=>{
const id=x=>document.getElementById(x), staff=location.pathname.replace(/\/$/,'')==='/inbox';
const panel=id('support'),bubble=id('bubble'),feed=id('feed'),draft=id('draft'),form=id('compose'),list=id('threads'),info=id('feedback');
let ready=false,busy=false,seen='',refreshing=false;
async function api(url,text){
 const res=await fetch(url,text===undefined?{cache:'no-store'}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text})});
 const data=await res.json();
 if(staff)id('login').hidden=res.status!==403;
 if(!res.ok)throw Error(data.error||'Unable to connect.');
 return data;
}
function display(messages){
 const key=list.value+':'+(messages.at(-1)?.id||0);
 if(seen===key)return;
 seen=key;feed.replaceChildren();
 for(const msg of messages){
  const a=document.createElement('article'),t=document.createElement('small');
  const mine=Boolean(msg.staff)===staff;
  a.className=mine?'mine':'';
  t.textContent=(mine?'You':staff?'Visitor':'Support')+' · '+new Date(msg.sent).toLocaleString();
  a.append(t,document.createTextNode(msg.body));feed.append(a);
 }
 feed.scrollTop=feed.scrollHeight;
}
const endpoint=()=>staff?'/api/inbox?thread='+encodeURIComponent(list.value):'/api/chat';
async function refresh(){
 if(panel.hidden||busy||refreshing)return;
 refreshing=true;
 try{
  if(staff){
   const {threads}=await api('/api/inbox'),prev=list.value;
   if(!threads.length){info.textContent='No conversations yet.';return}
   if(list.dataset.rev!==String(threads[0].last)){
    list.replaceChildren(...threads.map(t=>new Option('Visitor '+t.thread.slice(0,7)+' · '+new Date(t.sent).toLocaleString(),t.thread)));
    if(threads.some(t=>t.thread===prev))list.value=prev;
    list.dataset.rev=threads[0].last;
   }
   list.hidden=false;
  }
  const url=endpoint(),data=await api(url);
  if(url!==endpoint()||busy)return;
  display(data.messages);ready=true;form.hidden=false;
  info.textContent=data.messages.length?'Messages saved':'Start a conversation';
 }catch(e){ready=false;info.textContent=e.message}
 finally{refreshing=false;id('submitChat').disabled=!ready||busy}
}
async function openChat(plan){
 panel.hidden=false;bubble.hidden=true;bubble.setAttribute('aria-expanded','true');
 if(staff){id('chatTitle').textContent='Support inbox';id('hint').textContent='Choose a conversation to read and reply.';form.hidden=true}
 else if(plan)draft.value='I’m interested in '+plan+(plan==='Team'?' ($29/month for five users)':' ($9/month)')+'. Could you share availability and purchase details?';
 info.textContent='Connecting…';id('submitChat').disabled=true;await refresh();
 if(!panel.hidden&&!form.hidden)draft.focus();
}
bubble.onclick=()=>openChat();
id('closeChat').onclick=()=>{panel.hidden=true;bubble.hidden=false;bubble.setAttribute('aria-expanded','false');bubble.focus()};
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!panel.hidden)id('closeChat').click()});
list.onchange=()=>{ready=false;draft.value='';feed.replaceChildren();seen='';refresh()};
document.querySelectorAll('[data-plan]').forEach(a=>a.onclick=e=>{e.preventDefault();if(staff)location.assign('/#chat');else openChat(a.dataset.plan)});
form.onsubmit=async e=>{
 e.preventDefault();const text=draft.value.trim();if(!ready||busy||!text)return;
 busy=true;list.disabled=draft.disabled=id('submitChat').disabled=true;info.textContent='Sending…';
 try{const data=await api(endpoint(),text);display(data.messages);draft.value='';info.textContent='Message sent'}
 catch(e){info.textContent=e.message}
 finally{busy=false;list.disabled=draft.disabled=id('submitChat').disabled=false;draft.focus()}
};
setInterval(()=>{if(!document.hidden)refresh()},6000);
if(staff||location.hash==='#chat')openChat();
})();
