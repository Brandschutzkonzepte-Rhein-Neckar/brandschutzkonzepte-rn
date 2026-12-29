# Testumgebung: echte dashboard/index.html, simulierte Datenbank mit Zeilen (col,id,data), Ausfall steuerbar
import asyncio,base64,sys,json,os
sys.path.insert(0,'/tmp/vt')
from playwright.async_api import async_playwright
MOCK="""(()=>{const K='__db';const rd=()=>JSON.parse(localStorage.getItem(K)||'{}'),wr=s=>localStorage.setItem(K,JSON.stringify(s));const subs={};
const snap=c=>({docs:Object.entries(rd()[c]||{}).map(([id,d])=>({id,data:()=>d})),metadata:{fromCache:false}});const fire=c=>setTimeout(()=>(subs[c]||[]).forEach(f=>f(snap(c))),window.__lat||5);
window.__fail=null;window.__log=[];let n=0;const chk=(op,p)=>{n++;window.__log.push(op+' '+p);if(window.__fail&&window.__fail(op,p,n))throw{code:'offline'}};
const set=(p,d)=>{const i=p.indexOf('/'),c=p.slice(0,i),id=p.slice(i+1),s=rd();(s[c]=s[c]||{})[id]=JSON.parse(JSON.stringify(d));wr(s);return c};
const db={collection:c=>({onSnapshot:f=>{(subs[c]=subs[c]||[]).push(f);setTimeout(()=>f(snap(c)),(window.__delay||{})[c]||20);return()=>{}}}),
 setMany:async L=>{chk('many',L.map(x=>x[0]).join(','));const C=new Set(L.map(([p,d])=>set(p,d)));C.forEach(fire)},
 doc:p=>({get:async()=>{chk('get',p);const i=p.indexOf('/');return (rd()[p.slice(0,i)]||{})[p.slice(i+1)]||null},set:async d=>{chk('set',p);fire(set(p,d))},delete:async()=>{chk('del',p);const i=p.indexOf('/'),c=p.slice(0,i),s=rd();delete (s[c]||{})[p.slice(i+1)];wr(s);fire(c)}})};
const user={id:async()=>'u',isOwner:async()=>true,me:async()=>({id:'u'})};window.__dl=[];
const downloads={save:async({filename,data})=>{const b=await new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result);f.readAsDataURL(data)});window.__dl.push({filename,b64:b})}};
window.claude={use:async n=>n=='db'?db:n=='user'?user:n=='downloads'?downloads:null}})();"""
async def ctx(p):
  b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');c=await b.new_context(viewport={'width':1440,'height':900});await c.add_init_script(MOCK)
  async def rt(r):
    u=r.request.url;T='/tmp/t3/node_modules/'
    if '/_blob/' in u: return await r.fulfill(path='/tmp/vt/bg.png',content_type='image/png')
    if 'localhost' in u: return await r.continue_()
    if 'jspdf/2.5.1' in u: return await r.fulfill(path=T+'jspdf/dist/jspdf.umd.min.js')
    if 'three.min.js' in u: return await r.fulfill(path=T+'three/build/three.min.js')
    if 'dxf-parser' in u: return await r.fulfill(path='/tmp/libchk/node_modules/dxf-parser/dist/dxf-parser.js')
    if 'OrbitControls' in u: return await r.fulfill(path=T+'three/examples/js/controls/OrbitControls.js')
    await r.abort()
  await c.route('**/*',rt);return b,c
async def opn(c,errs,pre=None,port=None):
  pg=await c.new_page();pg.on('pageerror',lambda x:errs.append(str(x)))
  if pre: await pg.add_init_script(pre)
  await pg.goto(f"http://localhost:{port or os.environ.get('PORT','8793')}/dashboard/index.html",wait_until='domcontentloaded');await pg.wait_for_timeout(1300);return pg
async def run(pg,src,arg=None): return await pg.evaluate("([s,a])=>__t('('+s+')')(a)",[src,arg])
