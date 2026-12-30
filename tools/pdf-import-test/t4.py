import sys;sys.path.insert(0,'/tmp/sbt')
from sh import *;import base64,urllib.parse,pymupdf
P='/home/claude/vi/pdf/';F={};R=[]
def ck(n,ok,i=''): R.append(bool(ok));print('OK  ' if ok else 'FEHL',n,('· '+str(i)) if i!='' else '',flush=True)
async def lager(g):
  # Dateiablage lokal nachgestellt (Datenbank ist echt)
  async def rt(r):
    u=r.request.url;n='http://127.0.0.1:9100/storage'+u.split('/storage',1)[1]
    if r.request.method=='POST' and '/sign/' not in u: F['id']=u.split('/object/')[1]
    await r.continue_(url=n)
  await g.c.route('**/storage/v1/**',rt)
async def ex(g): return await g.r("async()=>{let B=null;const o=URL.createObjectURL;window.__b=null;URL.createObjectURL=b=>{if(b.type=='application/pdf')window.__b=b;return o.call(URL,b)};try{await exportEd({mode:'vec',all:true,bg:false})}finally{}for(let i=0;i<40&&!window.__b;i++)await new Promise(r=>setTimeout(r,100));URL.createObjectURL=o;if(!window.__b)return null;const u=new Uint8Array(await window.__b.arrayBuffer());let s='';for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode(...u.subarray(i,i+8192));return btoa(s)}")
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path='/usr/bin/google-chrome');mode();leer()
    A=await G(b,8796).start();await lager(A);B=await G(b,8796).start();await lager(B)
    await A.r("async()=>{const d={id:'v1',a:'',typ:'frei',fmt:'A3',or:'q',name:'Vektor',meta:{nr:'1'},pages:[{id:'p1',name:'S1',f:null,side:'v',shapes:[]}]};PLN.push(d);await savePlan(d);return 1}");await A.oeffne('v1')
    pg=A.p;await pg.set_input_files('#pl-file',P+'EG.pdf');await pg.wait_for_selector('.vbg',timeout=60000);await pg.wait_for_function("!document.getElementById('vbT').textContent.includes('wird')",timeout=60000)
    await pg.click('text=laut Plantext');await pg.click('#vbI');await pg.wait_for_function("!document.getElementById('vbd').open",timeout=30000);await W(2.5)
    d=db();z=[k for k in d if k.startswith('plaene/')];n=len(json.dumps(d));ck('Import in echter Datenbank: Eintrag klein, keine PDF-Elemente als Datensätze',n<3000 and d['plaene/v1']['pages'][0]['vb']['m']==100,f'{len(d)} Zeilen, {n} Byte')
    ck('Original liegt unverändert in der Dateiablage',urllib.request.urlopen('http://127.0.0.1:9100/object/sign/'+F['id']).read()==open(P+'EG.pdf','rb').read())
    await W(1);i=await B.r("()=>{const d=PLN.find(x=>x.id=='v1');return d&&[!!d.pages[0].vb,pSc(d.pages[0],d)]}");ck('Gerät B sieht Hintergrund und Maßstab ohne Neuladen',i==[True,100],i)
    await B.oeffne('v1');await B.r("async()=>{const p=page_();p.vb.c={far:['F#f50000']};p.shapes.push({id:'x1',t:'wall',pts:[[50,50],[150,50]],sw:1.6});commit();return await savePlan(doc_())}");await W(13)
    i=await A.r("()=>{const d=PLN.find(x=>x.id=='v1');return [d.pages[0].vb.c,d.pages[0].shapes.length]}");ck('Bereinigung und neue Wand von B kommen bei A an',i==[{'far':['F#f50000']},1],i)
    await A.neu();await A.oeffne('v1');x=await ex(A);y=await ex(B);X,Y=[pymupdf.open(stream=base64.b64decode(q)) for q in(x,y)];ck('Beide Geräte exportieren dasselbe Vektor-PDF',X[0].get_pixmap(dpi=100).samples==Y[0].get_pixmap(dpi=100).samples and len(X[0].get_drawings())>7000 and not X[0].get_images(),len(X[0].get_drawings()))
    # heutige Produktivversion auf derselben Datenbank
    await A.p.close();await B.p.close()
    M=await G(b,8797).start();await lager(M);await M.oeffne('v1');i=await M.r("()=>[pSc(page_()),page_().shapes.length]");await M.r("async()=>{page_().shapes.push({id:'x2',t:'wall',pts:[[50,80],[150,80]],sw:1.6});commit();await savePlan(doc_());return 1}");await W(2);v=db()['plaene/v1']['pages'][0].get('vb');ck('Heutige Version (main): öffnet und speichert, Hintergrund-Angaben bleiben erhalten',v and v['c']=={'far':['F#f50000']} and i==[100,1],i)
    x=await ex(M) if False else None
    t=await M.r("()=>{const s=pageSVG(doc_(),page_());return /Hintergrund|vb/i.test(s)}");print('     heutige Version zeigt den PDF-Hintergrund an:',t)
    ck('Keine JavaScript-Fehler',not(A.err+B.err+M.err),(A.err+B.err+M.err)[:3]);await b.close();print(sum(R),'von',len(R))
asyncio.run(main())
