import fs from 'node:fs';
let assets={};
for(const f of fs.readdirSync('public')){
 if(!/^(index\.html|chat\.js|chat\.css|InterviewCopilot[\w.-]+\.(zip|exe))$/.test(f))continue;
 assets['/'+f]=fs.readFileSync('public/'+f).toString('base64')
}
for(const f of ['/index.html','/chat.js','/chat.css','/InterviewCopilotSetup-0.2.1.exe','/InterviewCopilot-0.2.1.zip'])if(!assets[f])throw Error('Missing '+f);
fs.mkdirSync('dist/server',{recursive:true});
fs.writeFileSync('dist/server/index.js','const assets='+JSON.stringify(assets)+';\n'+fs.readFileSync('worker.mjs','utf8'));
