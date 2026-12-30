import sys;sys.path.insert(0,'/tmp/ms')
import os;os.environ['PORT']='8801'
from mh import *;import mh,urllib.parse
mh.MOCK=mh.MOCK.replace("n=='downloads'?downloads:null","n=='downloads'?downloads:n=='assets'?{upload:async(b)=>{const u=await new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result);f.readAsDataURL(b)});return{id:await window.__save(u,b.name||''),url:'',sizeBytes:b.size,contentType:b.type}},delete:async()=>{},list:async()=>({assets:[],usage:{}})}:null")
FILES={}
P='/home/claude/vi/pdf/'
async def start(p,mobil=False):
  b,c=await ctx(p)
  async def sv(src,u,n): i='2026/f%d.pdf'%len(FILES);FILES[i]=base64.b64decode(u.split(',')[1]);return i
  await c.expose_binding('__save',sv)
  async def rt(r):
    i=urllib.parse.unquote(r.request.url.split('/_blob/')[1].split('?')[0]);await (r.fulfill(body=FILES[i],content_type='application/pdf' if FILES[i][:4]==b'%PDF' else 'image/png') if i in FILES else r.fulfill(status=404,body=''))
  await c.route('**/_blob/**',rt);return b,c
async def ed(pg):
  await run(pg,"async()=>{const l=$('login');if(l)l.style.display='none';if(view!='ed')document.querySelector('[data-view=ed]').click();return 1}");await pg.wait_for_timeout(200)
async def neu(pg,typ='frei',fmt='A3',id='t1'):
  await run(pg,"async([typ,fmt,id])=>{const d={id,a:'',typ,fmt,or:'q',name:'Test '+id,meta:{nr:'1'},pages:[{id:'p1'+id,name:'Seite 1',f:null,side:'v',shapes:[]}]};PLN.push(d);await savePlan(d);edA='';edId=id;edPi=0;edNeedFit=true;edRender(true);return 1}",[typ,fmt,id])
async def lade(pg,f,wait=".vbb"):
  await pg.set_input_files('#pl-file',f);await pg.wait_for_selector('#vbd '+wait,timeout=60000)
async def ex(pg,mode='vec',all=True):
  await run(pg,"async([m,a])=>{window.__dl=[];await exportEd({mode:m,all:a,bg:false,zweck:window.__zw});return 1}",[mode,all]);r=await pg.evaluate("window.__dl[0]?.b64||null");return base64.b64decode(r.split(',')[1]) if r else None
