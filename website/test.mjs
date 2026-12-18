import {DatabaseSync} from 'node:sqlite';
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import app from './dist/server/index.js';
const db=new DatabaseSync(':memory:');
db.exec(fs.readFileSync('drizzle/0000_support.sql','utf8'));
const env={INBOX_OWNER_HASH:createHash('sha256').update('admin@example.org').digest('hex'),DB:{prepare(sql){const p=db.prepare(sql);return {bind(...args){return {first:()=>p.get(...args),all:()=>({results:p.all(...args)}),run:()=>({meta:p.run(...args)})}},all:()=>({results:p.all()})}}}};
const base='https://example.org',admin={'oai-authenticated-user-id':'1','oai-authenticated-user-email':'admin@example.org'};
function request(path,headers={},text){
 return app.fetch(new Request(base+path,{headers:{'Content-Type':'application/json',Origin:base,...headers},method:text?'POST':'GET',body:text?JSON.stringify({text}):undefined}),env)
}
async function visitor(){return {cookie:(await request('/api/chat')).headers.get('set-cookie').split(';')[0]}}
const a=await visitor(),b=await visitor();
assert.equal((await request('/api/inbox',a)).status,403);
assert.equal((await request('/api/inbox',{...admin,'oai-authenticated-user-email':'other@example.org'})).status,403);
assert.equal((await request('/api/chat',{...a,Origin:'https://other.org'},'bad')).status,403);
assert.equal((await request('/api/chat',a,'Pro inquiry')).status,200);
const thread=(await (await request('/api/inbox',admin)).json()).threads[0].thread;
assert.equal((await request('/api/inbox?thread='+thread,admin,'Thanks')).status,200);
assert.equal((await (await request('/api/chat',a)).json()).messages[1].body,'Thanks');
assert.equal((await (await request('/api/chat?thread='+thread,b)).json()).messages.length,0);
for(const name of fs.readdirSync('public')){
 const data=Buffer.from(await (await request('/'+name)).arrayBuffer());
 assert.ok(data.equals(fs.readFileSync('public/'+name)));
 assert.ok(!data.includes('@gmail.com')&&!data.includes('mailto:'));
}
console.log('Chat isolation, owner checks, replies, asset and privacy checks passed');
