import asyncio,json,sys,os,subprocess,urllib.request
from playwright.async_api import async_playwright
def sql(q): 
  r=subprocess.run(['psql','-h','127.0.0.1','-p','55432','-U','postgres','-tAc',q],capture_output=True,text=True);assert 'ERROR' not in r.stderr,r.stderr;return r.stdout.strip()
def mode(**k): 
  r=urllib.request.Request('http://localhost:54321/_test',data=json.dumps(k).encode(),method='POST');return json.load(urllib.request.urlopen(r))
def db():
  return json.loads(sql("select coalesce(jsonb_object_agg(col||'/'||id,data),'{}') from docs where col in('plaene','formen')"))
def put(col,id,d): sql(f"insert into docs(col,id,data) values('{col}','{id}',$q${json.dumps(d)}$q$) on conflict(col,id) do update set data=excluded.data")
def leer(): sql("delete from docs where col in('plaene','formen')")
class G: # ein „Gerät“: eigener Browser-Kontext mit eigener Anmeldung
  def __init__(s,b,port): s.b=b;s.port=port;s.err=[]
  async def start(s):
    s.c=await s.b.new_context(viewport={'width':1440,'height':900})
    async def rt(r):
      u=r.request.url;T='/tmp/t3/node_modules/'
      if 'localhost' in u: return await r.continue_()
      if 'supabase' in u: 
        n='supabase.js' if u.endswith('supabase.min.js') or u.endswith('supabase.js') else u.rsplit('/',1)[1];return await r.fulfill(path='/tmp/sbt/node_modules/@supabase/supabase-js/dist/umd/'+n)
      if 'jspdf/2.5.1' in u: return await r.fulfill(path=T+'jspdf/dist/jspdf.umd.min.js')
      if 'three.min.js' in u: return await r.fulfill(path=T+'three/build/three.min.js')
      if 'dxf-parser' in u: return await r.fulfill(path='/tmp/libchk/node_modules/dxf-parser/dist/dxf-parser.js')
      if 'OrbitControls' in u: return await r.fulfill(path=T+'three/examples/js/controls/OrbitControls.js')
      await r.abort()
    await s.c.route('**/*',rt);await s.auf();return s
  async def auf(s):
    s.p=await s.c.new_page();s.p.on('pageerror',lambda e:s.err.append(str(e)));await s.p.goto(f'http://localhost:{s.port}/dashboard/index.html',wait_until='domcontentloaded')
    for _ in range(40):
      await s.p.wait_for_timeout(150)
      if await s.p.is_visible('#sbE'): await s.p.fill('#sbE','test@example.invalid');await s.p.fill('#sbP','nur-lokal-test-1');await s.p.click('#sbl .k');await s.p.wait_for_timeout(900);break
      if await s.p.evaluate("typeof __t=='function'&&__t('!!db')"): break
    await s.p.wait_for_timeout(1300)
  async def neu(s): await s.p.close();await s.auf()
  async def r(s,src,arg=None): return await s.p.evaluate("([s,a])=>__t('('+s+')')(a)",[src,arg])
  async def oeffne(s,id,i=0): return await s.r("async([id,i])=>{const l=$('login');if(l)l.style.display='none';if(view!='ed')document.querySelector('[data-view=ed]').click();await new Promise(r=>setTimeout(r,150));edA='';edId=id;edPi=i;edSel=[];edRender(true);return 1}",[id,i])
  async def i(s,id): return await s.r("async id=>{const d=PLN.find(x=>x.id==id);return d&&{n:d.pages.map(p=>(p.shapes||[]).length),ps:d.pages.map(p=>pSc(p,d)),ids:d.pages.map(p=>(p.shapes||[]).map(s=>s.id)),x:d.pages.map(p=>(p.shapes||[]).map(s=>s.pts?.[1]?.[0])),unv:d.pages.some(p=>p.unv),offen:SAVP.has(id)}}",id)
W=lambda s:asyncio.sleep(s)
