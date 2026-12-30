// Gateway auf :54321 – reicht an die echten Dienste weiter; Realtime-Ersatz über LISTEN/NOTIFY; Störungen steuerbar über /_test
const http=require('http'),{WebSocketServer}=require('ws'),{Client}=require('pg'),jwt=require('jsonwebtoken');
let mode={};const log=[];const CORS={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*','access-control-expose-headers':'*'};
const srv=http.createServer((q,r)=>{const b=[];q.on('data',c=>b.push(c)).on('end',()=>{const body=Buffer.concat(b);
 if(q.method=='OPTIONS'){r.writeHead(204,CORS);return r.end()}
 if(q.url.startsWith('/_test')){if(q.method=='POST')mode=JSON.parse(body||'{}');r.writeHead(200,CORS);const o=JSON.stringify({mode,log});if(q.method=='POST')log.length=0;return r.end(o)}
 const up=q.url.startsWith('/auth/v1')?[9999,q.url.slice(8)]:q.url.startsWith('/rest/v1')?[3001,q.url.slice(8)]:null;
 if(!up){r.writeHead(200,{...CORS,'content-type':'application/json'});return r.end(JSON.stringify({signedURL:'/x'}))}
 const wr=q.url.startsWith('/rest/v1/docs')&&q.method=='POST'&&/"(formen|plaene)2?"/.test(body);if(wr)log.push({n:body.length,cols:[...String(body).matchAll(/"col":"(\w+)"/g)].map(m=>m[1]).join(',')});
 const who=(q.headers['x-client-info']||'')+q.headers.origin;
 if(wr&&mode.vorher){return q.socket.destroy()}                       // Verbindung weg, bevor der Server etwas bekommt
 if(wr&&mode.halb){const c=http.request({host:'127.0.0.1',port:up[0],path:up[1],method:'POST',headers:{...q.headers,host:'x'}});c.on('error',()=>{});c.write(body.subarray(0,body.length>>1));setTimeout(()=>{c.destroy();q.socket.destroy()},150);return} // Abbruch mitten in der Übertragung
 const h={...q.headers};delete h.host;delete h['accept-encoding'];
 const c=http.request({host:'127.0.0.1',port:up[0],path:up[1]||'/',method:q.method,headers:h},a=>{if(wr&&mode.antwort){a.resume();a.on('end',()=>q.socket.destroy());return} // gespeichert, aber Antwort geht verloren
  const H={...a.headers,...CORS};r.writeHead(a.statusCode,H);a.pipe(r)});c.on('error',e=>{r.writeHead(502,CORS);r.end(String(e))});const go=()=>c.end(body);wr&&mode.lahm?setTimeout(go,mode.lahm):go()})});
const wss=new WebSocketServer({server:srv}),S=new Set();
wss.on('connection',w=>{w.top=new Map();S.add(w);w.on('close',()=>S.delete(w));w.on('message',m=>{let d;try{d=JSON.parse(m)}catch{return}const arr=Array.isArray(d),o=arr?{join_ref:d[0],ref:d[1],topic:d[2],event:d[3],payload:d[4]}:d;w.arr=arr;
 const snd=(ev,pl,ref=null)=>w.send(JSON.stringify(arr?[o.join_ref,ref,o.topic,ev,pl]:{topic:o.topic,event:ev,payload:pl,ref,join_ref:o.join_ref}));
 if(o.event=='phx_join'){const pc=(o.payload.config?.postgres_changes||[]).map((x,i)=>({...x,id:i+1}));w.top.set(o.topic,{pc,join:o.join_ref});snd('phx_reply',{status:'ok',response:{postgres_changes:pc}},o.ref)}
 else if(o.event=='phx_leave'){w.top.delete(o.topic);snd('phx_reply',{status:'ok',response:{}},o.ref)}else snd('phx_reply',{status:'ok',response:{}},o.ref)})});
(async()=>{const c=new Client({host:'127.0.0.1',port:55432,user:'postgres',database:'postgres'});await c.connect();await c.query('listen docs');c.on('notification',n=>{for(const w of S)for(const[t,x]of w.top)x.pc.forEach(p=>{if(p.filter&&p.filter!='col=eq.'+n.payload)return;const pl={ids:[p.id],data:{schema:'public',table:'docs',type:'UPDATE',commit_timestamp:new Date().toISOString(),columns:[],record:{},old_record:{},errors:null}};w.send(JSON.stringify(w.arr?[x.join,null,t,'postgres_changes',pl]:{topic:t,event:'postgres_changes',payload:pl,ref:null,join_ref:x.join}))})});srv.listen(54321,'127.0.0.1')})();
require('fs').writeFileSync('/tmp/sbt/anon.txt',jwt.sign({role:'anon',iss:'test'},process.env.JS,{expiresIn:'30d'}));
