const json=(obj,status=200,headers={})=>Response.json(obj,{status,headers:{'Cache-Control':'private, no-store',...headers}});
async function hash(str){
 const digest=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(str));
 return Array.from(new Uint8Array(digest),n=>n.toString(16).padStart(2,'0')).join('');
}
async function chat(req,env,url){
 const staff=url.pathname==='/api/inbox';
 if(staff){
  const email=req.headers.get('oai-authenticated-user-email')?.trim().toLowerCase();
  if(!email||!req.headers.get('oai-authenticated-user-id')||!env.INBOX_OWNER_HASH||await hash(email)!==env.INBOX_OWNER_HASH)return json({error:'Sign in with the site owner account.'},403);
 }
 const db=env.DB;
 let token=req.headers.get('cookie')?.match(/(?:^|;\s*)__Host-copilot=([a-f0-9]{64})(?:;|$)/)?.[1];
 if(!staff&&!token){
  if(req.method!=='GET')return json({error:'Enable cookies and reopen chat.'},401);
  token=crypto.randomUUID().replaceAll('-','')+crypto.randomUUID().replaceAll('-','');
  return json({messages:[]},200,{'Set-Cookie':'__Host-copilot='+token+'; Path=/; Secure; HttpOnly; SameSite=Strict; Max-Age=2592000'});
 }
 const thread=staff?url.searchParams.get('thread'):await hash(token);
 if(staff&&!thread&&req.method==='GET'){
  const {results}=await db.prepare('SELECT thread, MAX(id) AS last, MAX(sent) AS sent FROM support GROUP BY thread ORDER BY last DESC LIMIT 200').all();
  return json({threads:results});
 }
 if(!/^[0-9a-f]{64}$/.test(thread||''))return json({error:'Select a conversation.'},400);
 if(req.method==='POST'){
  if(req.headers.get('Origin')!==url.origin||req.headers.get('Content-Type')!=='application/json')return json({error:'Request denied.'},403);
  if(Number(req.headers.get('content-length'))>8192)return json({error:'Message too long.'},413);
  const data=await req.json().catch(()=>null);
  const body=typeof data?.text==='string'?data.text.trim():'';
  if(!body||body.length>1500)return json({error:'Enter 1–1500 characters.'},400);
  const now=Date.now(), sender=staff?'support':await hash((req.headers.get('cf-connecting-ip')||token)+'/'+Math.floor(now/86400000));
  if(staff&&!await db.prepare('SELECT id FROM support WHERE thread=? LIMIT 1').bind(thread).first())return json({error:'Conversation unavailable.'},404);
  const result=await db.prepare('INSERT INTO support(thread,staff,body,sent,sender) SELECT ?,?,?,?,? WHERE (SELECT COUNT(*) FROM support WHERE sender=? AND sent>?) < ?').bind(thread,staff?1:0,body,now,sender,sender,now-60000,staff?60:10).run();
  if(!result.meta.changes)return json({error:'Wait a minute before sending again.'},429);
 }else if(req.method!=='GET')return json({},405);
 const {results}=await db.prepare('SELECT id,staff,body,sent FROM support WHERE thread=? ORDER BY id DESC LIMIT 100').bind(thread).all();
 return json({messages:results.reverse()});
}
export default {async fetch(req,env){
 const url=new URL(req.url),path=url.pathname;
 if(path==='/api/chat'||path==='/api/inbox'){
  try{return await chat(req,env,url)}catch{return json({error:'Chat is temporarily unavailable. Please retry.'},503)}
 }
 const key=['/','/inbox','/inbox/'].includes(path)?'/index.html':path;
 if(!Object.hasOwn(assets,key))return new Response('Not found',{status:404});
 const ext=key.split('.').pop();
 const headers={'Content-Type':{html:'text/html; charset=utf-8',js:'text/javascript; charset=utf-8',css:'text/css',exe:'application/octet-stream',zip:'application/zip'}[ext],'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer'};
 if(['exe','zip'].includes(ext))headers['Content-Disposition']='attachment; filename="'+key.slice(1)+'"';
 return new Response(req.method==='HEAD'?null:Uint8Array.from(atob(assets[key]),c=>c.charCodeAt(0)),{headers});
}};
