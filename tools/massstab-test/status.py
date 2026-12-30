# Vier Maßstabszustände, Ausgabesperre, DXF-Schutz
from mh import *
import re
sys.path.insert(0,'/tmp/ms');NEU=os.environ.get('PORT','8793');INT=os.environ.get('INT')
R=[]
def ck(n,ok,i=''): R.append(bool(ok));print('OK  ' if ok else 'FEHL',n,('· '+str(i)) if i!='' else '')
Z="""async([id,typ,S,x,st])=>{if(typ=='frei')S=[...S,st];const d={id,a:'',typ,fmt:'A3',or:'q',name:id,meta:{nr:'1'},pages:[{id:'p',name:'S1',f:null,side:'v',shapes:S,...(x||{})}]};PLN.push(d);view='ed';edA='';edId=id;edPi=0;edSel=[];edRender(true);await new Promise(r=>setTimeout(r,120));
 const p=page_(),svg=pageSVG(d,p);window.__dl=[];await exportEd(EXP);const o={st:scStat(p,d),lab:scLab(p,d),svg:svg.includes(scLab(p,d)),hundert:/1:100(?!\\d)/.test(svg.replace(/<title>.*?<\\/title>/g,'')),dl:__dl.length,dlg:dlg.open?dlg.innerText:'',warn:$('ed-prp').innerText.includes('ohne Maßstab ist kein PDF'),opt:!!document.querySelector('[data-ohne]')};if(dlg.open)dlg.close();return o}""".replace('EXP',"{mode:'vec',all:true}" if INT else 'true')
w={'id':'w','t':'wall','pts':[[50,50],[150,50]],'sw':1.6};STM={'id':'st','t':'tafel','k':'st','x':300,'y':230,'w':100,'h':50}
tx={'id':'t','t':'text','x':50,'y':50,'w':40,'h':6,'text':'Hallo'};dm={'id':'d','t':'dim','pts':[[50,50],[150,50]]}
DXF="""async([S,sc,wahl])=>{const id='x'+Math.random().toString(36).slice(2,7),d={id,a:'',typ:'frei',fmt:'A3',or:'q',name:id,meta:{nr:'1'},pages:[{id:'p',name:'S1',f:null,side:'v',shapes:JSON.parse(JSON.stringify(S))}]};if(sc)setSc(d.pages[0],sc);PLN.push(d);view='ed';edA='';edId=id;edPi=0;edSel=[];edRender(true);
 const txt=['0','SECTION','2','HEADER','9','$INSUNITS','70','6','0','ENDSEC','0','SECTION','2','ENTITIES'];const L=(a,b,c,e)=>txt.push('0','LINE','8','WAND','10',a,'20',b,'11',c,'21',e);L(0,0,40,0);L(40,0,40,20);L(40,20,0,20);L(0,20,0,0);txt.push('0','ENDSEC','0','EOF');
 await dxfStart(new File([txt.join('\\n')],'halle.dxf'));for(let i=0;i<40&&!(edDxf&&edDxf.T);i++)await new Promise(r=>setTimeout(r,100));if(!edDxf)return{fehler:$('toast')?.innerText||'kein DXF'};
 const vor=JSON.stringify(d.pages[0].shapes),auto=edDxf.sc;dxfApply();const o={auto,frage:dlg.open,tx:dlg.open?dlg.innerText:''};o.unver=JSON.stringify(d.pages[0].shapes)==vor;
 if(wahl&&dlg.open){const b=dlg.querySelector(wahl=='x'?'.act [data-x],[data-x].btn':`[data-dq=${wahl}]`);b.click()}
 await new Promise(r=>setTimeout(r,150));o.dlgZu=!dlg.open;const P=d.pages;o.n=P.length;o.sc=P.map(p=>pSc(p));o.alt=P[0].shapes.filter(s=>S.some(q=>q.id==s.id)).map(s=>JSON.stringify(s))+''==JSON.parse(vor).map(s=>JSON.stringify(s))+'';o.w=P.map(p=>{const X=p.shapes.filter(s=>s.auto=='dxf').flatMap(s=>s.pts.map(q=>q[0]));return X.length?R2((Math.max(...X)-Math.min(...X))*pSc(p)/1000):0});o.mass=d.meta.mass??null;edDxf=null;if(o.frage&&wahl&&wahl!='x'){undo();o.undo=JSON.stringify(doc_().pages[0].shapes)==vor&&doc_().pages.length==1&&pSc(doc_().pages[0])==(sc||0)}return o}"""
async def main():
  errs=[]
  async with async_playwright() as p:
    b,c=await ctx(p);pg=await opn(c,errs,None,NEU)
    for n,a,st,lab,dl in [('FRP mit Maßstab',['frp',[w],{'massstab':100}],'ok','1:100',1),('FRP ohne Maßstab',['frp',[w],{}],'fehlt','nicht gesetzt',0),('FRP leer ohne Maßstab',['frp',[],{}],'fehlt','nicht gesetzt',0),('Feuerwehrplan ohne Maßstab',['fwp',[tx],{}],'fehlt','nicht gesetzt',0),('Laufkarte ohne Maßstab',['lk',[tx],{}],'fehlt','nicht gesetzt',0),('Laufkarte, bewusst ohne Maßstab',['lk',[tx],{'ohneMassstab':True}],'ohne','ohne Maßstab',1),('FRP: „ohne Maßstab“ wirkt nicht',['frp',[w],{'ohneMassstab':True}],'fehlt','nicht gesetzt',0),
      ('Rückseite eines FRP, leer',['frp',[],{'side':'r'}],'fehlt','nicht gesetzt',0),('… bewusst ohne Maßstab',['frp',[tx],{'side':'r','ohneMassstab':True}],'ohne','ohne Maßstab',1),('… mit Wänden: „ohne“ wirkt nicht',['frp',[w],{'side':'r','ohneMassstab':True}],'fehlt','nicht gesetzt',0),
      ('Freie Zeichnung nur Text',['frei',[tx],{}],'ohne','ohne Maßstab',1),('Freie Zeichnung mit Wänden',['frei',[w],{}],'fehlt','nicht gesetzt',0),('Freie Zeichnung mit Wänden, bewusst ohne',['frei',[w],{'ohneMassstab':True}],'ohne','ohne Maßstab',1),('… mit Bemaßung: „ohne“ wirkt nicht',['frei',[w,dm],{'ohneMassstab':True}],'fehlt','nicht gesetzt',0),('Ungeklärt',['frei',[w],{'massstabUnklar':{'grund':'alt'},'ohneMassstab':True}],'unklar','ungeklärt',0)]:
      o=await run(pg,Z,['z%d'%len(R),*a,STM]);ck(n,o['st']==st and o['lab']==lab and o['svg'] and o['dl']==dl and (lab=='1:100' or not o['hundert']) and bool(o['dlg'])==(dl==0),f"{o['lab']} · PDF {'ja' if o['dl'] else 'gesperrt'}{' · Auswahl „kein Maßstab“' if o['opt'] else ''}")
    o=await run(pg,"async()=>{edId=PLN.find(d=>d.typ=='lk').id;edPi=0;edRender(true);const c=document.querySelector('[data-ohne]');c.checked=true;c.dispatchEvent(new Event('change',{bubbles:true}));const a=[scStat(page_(),doc_())];undo();a.push(scStat(page_(),doc_()));redo();setSc(page_(),50);a.push(scStat(page_(),doc_()),'ohneMassstab' in page_());return a}");ck('Auswahl „Kein Maßstab erforderlich“, Rückgängig, danach Maßstab gesetzt',o==['ohne','fehlt','ok',False],o)
    o=await run(pg,"()=>{const n=typeof newDoc=='function'?String(newDoc):'';return [/mass:/.test(n),!!document.querySelector('[data-m=mass]')]}");ck('Neue Zeichnung ohne vorbelegten Maßstabstext, Freitextfeld entfernt',o==[False,False])
    # DXF
    o=await run(pg,DXF,[[],0,None]);ck('DXF auf leere Seite: direkt, 40 m breit',not o.get('frage') and o['sc'][0]==o['auto'] and o['w']==[40],o)
    A=o['auto']
    o=await run(pg,DXF,[[tx],0,None]);ck('DXF, nur Text auf der Seite: direkt',not o['frage'] and o['w']==[40])
    o=await run(pg,DXF,[[w],A,None]);ck('DXF mit gleichem Maßstab: direkt, Bestand unverändert',not o['frage'] and o['alt'] and o['w']==[40])
    for wahl,n,exp in (('x','Abbrechen',([50],1,[0])),('neu','Auf neuer Seite',([50,A],2,[0,40])),('seite','Seite bleibt 1:50',([50],1,[40])),('um','Seite umstellen',([A],1,[40]))):
      o=await run(pg,DXF,[[w,dm],50,wahl]);ck(f'DXF bei 1:50 mit Gezeichnetem → Warnung → {n}',o['frage'] and o['unver'] and (o['sc'],o['n'],o['w'])==exp and o['alt'] and o['dlgZu'] and o['mass'] is None and o.get('undo',True),f"Maßstäbe {o['sc']}, Gebäudebreite {o['w']}, ein Rückgängig-Schritt {o.get('undo','–')}")
    o=await run(pg,DXF,[[w],0,'neu']);ck('DXF, Bestand ohne Maßstab → Warnung, neue Seite; alte bleibt „nicht gesetzt“',o['frage'] and 'nicht gesetzt' in o['tx'] and o['sc']==[0,A] and o['alt'])
    await b.close()
  print(sum(R),'von',len(R),'| JS-Fehler:',errs[:4])
asyncio.run(main())
