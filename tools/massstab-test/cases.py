import copy
from mh import *
MAIN='8794';NEU='8793'
R=[]
def ck(n,ok,info=''): R.append(ok);print('OK  ' if ok else 'FEHL',n,('· '+str(info)) if info!='' else '')
DB="()=>localStorage.getItem('__db')||'{}'"
async def getdb(pg): return json.loads(await pg.evaluate(DB))
async def setdb(c,port,db):
  pg=await c.new_page();await pg.goto(f'http://localhost:{port}/logo.png');await pg.evaluate("d=>localStorage.setItem('__db',d)",json.dumps(db));await pg.close()
def plan(id,pages,**k): return {'a':'','typ':k.get('typ','frei'),'fmt':'A3','or':'q','name':id,'meta':{'nr':'1','rev':'0','stand':'2026-12-30','mass':k.get('mass','1:100'),**k.get('meta',{})},'pages':pages}
W=lambda i=0:{'id':f'w{i}','t':'wall','pts':[[50,50],[150,50]],'sw':1.6}
INFO="""async id=>{const d=PLN.find(x=>x.id==id);return d&&d.pages.map(p=>({m:p.massstab??null,b:p.bloecke??null,sc:'sc' in p,u:p.massstabUnklar||null,unv:!!p.unv,n:(p.shapes||[]).length,ps:pSc(p,d),geo:JSON.stringify(p.shapes),bg:JSON.stringify(p.bg||null),lab:typeof scLab=='function'?scLab(p,d):''}))}"""
OPEN="async([id,i])=>{view='ed';edA='';edId=id;edPi=i||0;edSel=[];edRender(true);await new Promise(r=>setTimeout(r,250));return 1}"
SAVE="async id=>{const d=PLN.find(x=>x.id==id);const r=await savePlan(d);await new Promise(r=>setTimeout(r,60));return r}"
WAIT="async ms=>{await new Promise(r=>setTimeout(r,ms));return 1}"
async def main():
  errs=[]
  async with async_playwright() as p:
    b,c=await ctx(p)
    async def fresh(db,port=NEU,pre=None): await setdb(c,port,db);return await opn(c,errs,pre,port)
    # A/B/C
    pg=await fresh({})
    await run(pg,"""async()=>{const L=(id,typ,S)=>({id,a:'',typ,fmt:'A4',or:'q',name:id,meta:{nr:'1'},pages:S.map(([m,n],i)=>{const p={id:'p'+i,name:'S'+i,f:null,side:i?'r':'v',shapes:n?[{id:'w'+i,t:'wall',pts:[[40,60],[140,60]],sw:1.6}]:[]};if(m)setSc(p,m);return p})});
     for(const d of[L('mehr','frei',[[100,1],[50,1],[20,1],[0,1]]),L('karte','lk',[[150,1],[50,1]]),L('leer','frei',[[200,0],[0,0]])]){PLN.push(d);await savePlan(d)}return 1}""")
    await pg.close();pg=await opn(c,errs,None,NEU);x=await run(pg,INFO,'mehr');ck('Mehrere Seiten 1:100 / 1:50 / 1:20 / ohne',[q['ps'] for q in x]==[100,50,20,0] and not any(q['u'] for q in x),[q['ps'] for q in x])
    x=await run(pg,INFO,'karte');ck('Laufkarte Vorderseite 1:150, Rückseite 1:50',[q['ps'] for q in x]==[150,50],[q['lab'] for q in x])
    x=await run(pg,INFO,'leer');ck('Leere Zeichnung: 1:200 bleibt, nicht gesetzt bleibt nicht gesetzt',[q['ps'] for q in x]==[200,0] and not any(q['u'] for q in x),[q['ps'] for q in x])
    # Duplizieren auf Datenebene
    await run(pg,"async()=>{const d=JSON.parse(JSON.stringify(PLN.find(x=>x.id=='mehr')));d.id='kopie';delete d.stand;delete d.folge;PLN.push(d);await savePlan(d);return 1}")
    await pg.close();pg=await opn(c,errs,None,NEU);x=await run(pg,INFO,'kopie');y=await run(pg,INFO,'mehr');ck('Kopie einer Zeichnung (Datenebene)',[(q['ps'],q['geo']) for q in x]==[(q['ps'],q['geo']) for q in y])
    # Rückgängig/Wiederholen
    await run(pg,OPEN,['mehr',0]);u=await run(pg,"async()=>{hist();setSc(page_(),75);commit();const a=pSc(page_());undo();const b=pSc(page_());redo();const c=pSc(page_());undo();await new Promise(r=>setTimeout(r,900));return[a,b,c,pSc(page_())]}");ck('Rückgängig / Wiederholen einer Maßstabsänderung',u==[75,100,75,100],u);await pg.close()
    # Blöcke
    pg=await fresh({});big="async n=>{const d={id:'gross',a:'',typ:'frei',fmt:'A3',or:'q',name:'gross',meta:{nr:'1'},pages:[{id:'p0',name:'S',f:null,side:'v',shapes:Array.from({length:n},(_,i)=>({id:'w'+i,t:'wall',pts:[[20+i%300,20],[20+i%300,120]],sw:1.6}))}]};setSc(d.pages[0],100);PLN.push(d);await savePlan(d);return d.pages[0].bloecke}"
    n=await run(pg,big,7000);db=await getdb(pg);nb=len([k for k in db['formen'] if k.startswith('gross')]);await pg.close();pg=await opn(c,errs,None,NEU);x=(await run(pg,INFO,'gross'))[0];ck('Mehrere Speicherblöcke',nb==n>1 and x['ps']==100 and x['n']==7000,f"{nb} Blöcke, Maßstab {x['ps']}, {x['n']} Formen")
    await run(pg,"async()=>{const d=PLN.find(x=>x.id=='gross');d.pages[0].shapes=d.pages[0].shapes.slice(0,10);await savePlan(d);await new Promise(r=>setTimeout(r,200));return 1}");db=await getdb(pg);nb=len([k for k in db['formen'] if k.startswith('gross') and db['formen'][k]['s']]);await pg.close();pg=await opn(c,errs,None,NEU);x=(await run(pg,INFO,'gross'))[0];ck('Von mehreren auf einen Block geschrumpft',nb==1 and x['ps']==100 and x['n']==10,f"{nb} Block, Maßstab {x['ps']}, {x['n']} Formen")
    # mehrfach
    geo=x['geo'];ok=True
    for i in range(10):
      await run(pg,SAVE,'gross');await pg.close();pg=await opn(c,errs,None,NEU);x=(await run(pg,INFO,'gross'))[0];ok&=x['ps']==100 and x['geo']==geo
    ck('10 × speichern und neu laden',ok);await pg.close()
    # Grundriss + Kalibrierung über den Dialog
    db={'plaene':{'gr':plan('gr',[{'id':'p0','name':'S','f':None,'side':'v','img':'bgtest','bloecke':1,'sc':1}])},'formen':{'gr_p0_0':{'pl':'gr','pg':'p0','k':0,'s':[]}}}
    pg=await fresh(db);await run(pg,OPEN,['gr',0]);await pg.wait_for_timeout(900)
    g=await run(pg,"""async()=>{const w=async()=>new Promise(r=>setTimeout(r,900)),o={};calDlg([[50,50],[150,50]]);$('calF').m.value='12,50';$('calF').requestSubmit();await w();o.a=pSc(page_());
     const p=page_();hist();p.bg.w=R2(p.bg.w*1.25);scFix(p);commit();await w();o.b=pSc(page_());page_().shapes=[{id:'w',t:'wall',pts:[[50,50],[150,50]],sw:1}];page_().bg.w=R2(page_().bg.w*.5);scFix(page_());commit();await w();o.c=pSc(page_());o.bg=JSON.stringify(page_().bg);return o}""")
    await pg.close();pg=await opn(c,errs,None,NEU);x=(await run(pg,INFO,'gr'))[0]
    ck('Importierter Grundriss: Kalibrierung 12,50 m auf 100 mm = 1:125',g['a']==125,g['a']);ck('Vorlage skaliert ohne Gezeichnetes: Kalibrierung zieht mit',abs(g['b']-100)<.01,round(g['b'],4));ck('Vorlage skaliert mit Gezeichnetem: Maßstab bleibt',g['c']==g['b']);ck('… nach Neuladen gleich, Grundriss-Lage unverändert',x['ps']==g['c'] and x['bg']==g['bg'])
    u=await run(pg,"async()=>{const mk=(S,b)=>({shapes:S,massstab:100,...(b?{bgR:20000}:{})}),w=[{t:'wall',pts:[[0,0],[1,0]]}],A=[mk([],1),mk([],0),mk(w,1)];A.forEach(bgNeu);return A.map(p=>[pSc(p),p.bgR??null])}");ck('Neue Vorlage: Kalibrierung der alten Vorlage gilt nicht weiter, fester Maßstab und Gezeichnetes bleiben',u==[[0,None],[100,None],[100,None]],u);await pg.close()
    # Altformate
    bg=lambda w,**k:{'x':20,'y':40,'w':w,'rot':0,'op':.5,**k}
    A={ # id:(seite, formen, plan-extras, erwartet: maßstab, unklar, vorschlag)
     'alt_bgR_glatt':({'sc':1,'img':'b','bg':bg(200),'bgR':20000},[W()],{},100,False,None),
     'alt_bgR_krumm':({'sc':1,'img':'b','bg':bg(200),'bgR':17430},[W()],{},0,True,87.15),
     'alt_bgR_krumm_Text_passt':({'sc':1,'img':'b','bg':bg(200),'bgR':29990},[W()],{'mass':'1:150'},149.95,False,None),
     'alt_bgR_ohne_Zeichnung':({'sc':1,'img':'b','bg':bg(200),'bgR':17430},[],{},87.15,False,None),
     'alt_ohne_Angabe_1_Block':({'sc':1},[W()],{},0,True,None),
     'alt_ohne_Angabe_3_Bloecke':({'sc':3},'3',{},0,True,None),
     'alt_dxf':({'sc':1},[{**W(),'auto':'dxf'}],{'mass':'1:200'},0,True,200),
     'alt_dxfScale':({'sc':1,'dxfScale':50},[W()],{},50,False,None),
     'alt_Gebaeudebreite':({'sc':1,'f':0,'img':'b','bg':bg(200)},[W()],{'meta':{'breite':'24,5'}},122.5,False,None),
     'alt_Standardtext_100_zaehlt_nicht':({'sc':1,'img':'b','bg':bg(200),'bgR':20040},[W()],{'mass':'1:100'},0,True,100.2),
     'alt_leer':({'sc':1},[],{},0,False,None),
     'alt_nur_Text':({'sc':1},[{'id':'t','t':'text','x':50,'y':50,'w':40,'h':6,'text':'Hallo'}],{},0,False,None),
     'neu_echt_1zu1':({'sc':1,'bloecke':1,'massstab':1},[W()],{},1,False,None),
     'neu_defekt_null':({'sc':1,'bloecke':1,'massstab':None},[W()],{},0,True,None),
     'neu_defekt_Text':({'sc':1,'bloecke':1,'massstab':'abc'},[W()],{},0,True,None),
     'neu_defekt_negativ':({'sc':1,'bloecke':1,'massstab':-5},[W()],{},0,True,None)}
    db={'plaene':{},'formen':{}}
    for k,(s,S,e,*_) in A.items():
      db['plaene'][k]=plan(k,[{'id':'p','name':'Seite 1','f':None,'side':'v',**s}],**e)
      for i,ch in enumerate([[W(0)],[W(1)],[W(2)]] if S=='3' else [S]): db['formen'][f'{k}_p_{i}']={'pl':k,'pg':'p','k':i,'s':ch}
    inl=[W()];db['plaene']['alt_inline']=plan('alt_inline',[{'id':'p','name':'Seite 1','f':None,'side':'v','shapes':inl}]);A['alt_inline']=(None,inl,{},0,True,None)
    pg=await fresh(db);d0=await getdb(pg)
    for k,(s,S,e,m,u,v) in A.items():
      x=(await run(pg,INFO,k))[0];n=3 if S=='3' else len(S);ok=abs(x['ps']-m)<1e-9 and bool(x['u'])==u and ((x['u'] or {}).get('vorschlag') is None if v is None else abs(x['u']['vorschlag']-v)<1e-9) and x['n']==n and not x['unv']
      ck('Bestand '+k,ok,f"Maßstab {x['ps'] or '–'}, {'UNGEKLÄRT' if x['u'] else 'klar'}{', Vorschlag '+str(round(x['u']['vorschlag'],2)) if x['u'] and x['u'].get('vorschlag') else ''}, {x['n']} Formen")
    await pg.wait_for_timeout(300);dx=await getdb(pg);ck('Laden allein ändert keine Zeichnung',all(dx.get(k)==d0.get(k) for k in('plaene','formen')))
    # Sperre
    await run(pg,OPEN,['alt_bgR_krumm',0]);await pg.wait_for_timeout(200)
    q=await run(pg,"async()=>{window.__dl=[];const o={bar:!$('scw').hidden,tx:$('scw').innerText,lab:/ungeklärt/.test(pageSVG(doc_(),page_()))};await exportEd(String(exportEd).includes('exportEd(o)')?{mode:'vec',all:true}:true);o.dl=__dl.length;o.dlg=dlg.open&&dlg.innerText;return o}")
    ck('Ungeklärt: Hinweis im Editor und PDF gesperrt',q['bar'] and q['dl']==0 and 'ungeklärt' in q['dlg'],q['tx'][:150]);await pg.evaluate("document.getElementById('login')&&(document.getElementById('login').style.display='none')");await pg.wait_for_timeout(200);await pg.screenshot(path='/tmp/ms/sperre.png')
    await pg.evaluate("document.querySelector('dialog').close()");await pg.wait_for_timeout(200);await pg.screenshot(path='/tmp/ms/hinweis.png')
    # ungeklärt speichern, Zustand bleibt, dann setzen
    await run(pg,SAVE,'alt_ohne_Angabe_3_Bloecke');await pg.close();pg=await opn(c,errs,None,NEU);x=(await run(pg,INFO,'alt_ohne_Angabe_3_Bloecke'))[0];db=await getdb(pg);ck('Ungeklärte Seite gespeichert und neu geladen: bleibt ungeklärt, Formen vollständig',bool(x['u']) and x['n']==3)
    await run(pg,OPEN,['alt_ohne_Angabe_3_Bloecke',0]);await run(pg,"async()=>{const i=document.querySelector('[data-psc]');i.value='100';i.dispatchEvent(new Event('change',{bubbles:true}));await new Promise(r=>setTimeout(r,900));window.__dl=[];await exportEd(String(exportEd).includes('exportEd(o)')?{mode:'vec',all:true}:true);return 1}");await pg.close() if False else None
    dl=await pg.evaluate('__dl.length');await pg.close();pg=await opn(c,errs,None,NEU);x=(await run(pg,INFO,'alt_ohne_Angabe_3_Bloecke'))[0];ck('Neu gesetzt: Sperre weg, PDF möglich, Maßstab bleibt',x['ps']==100 and not x['u'] and dl==1);await pg.close()
    # Unterbrechungen
    pg=await fresh({});await run(pg,big,7000);d0=await getdb(pg)
    r=await run(pg,"async()=>{const d=PLN.find(x=>x.id=='gross');window.__fail=()=>true;d.pages[0].shapes=d.pages[0].shapes.slice(3000);setSc(d.pages[0],50);const r=await savePlan(d);return r}")
    ck('Abbruch beim Speichern: Datenbank unverändert',r is False and await getdb(pg)==d0);await pg.close();pg=await opn(c,errs,None,NEU);x=(await run(pg,INFO,'gross'))[0];ck('… Fenster zu, neu geöffnet: letzter Stand vollständig',x['n']==7000 and x['ps']==100,f"{x['n']} Formen, 1:{x['ps']}")
    r=await run(pg,"async()=>{const d=PLN.find(x=>x.id=='gross');edId='gross';window.__fail=()=>true;d.pages[0].shapes=d.pages[0].shapes.slice(3000);setSc(d.pages[0],50);await savePlan(d);await db.doc('pins/x').set({}).catch(()=>{});window.__fail=null;await db.doc('plaene/fremd').set({typ:'frei',meta:{},pages:[]});await new Promise(r=>setTimeout(r,5600));await db.doc('formen/fremd').set({s:[]});await new Promise(r=>setTimeout(r,200));const m=PLN.find(x=>x.id=='gross').pages[0],a=[m.shapes.length,pSc(m)];await new Promise(r=>setTimeout(r,10500));return a}")
    await pg.close();pg=await opn(c,errs,None,NEU);x=(await run(pg,INFO,'gross'))[0];ck('Abbruch, dann wieder online: Änderung bleibt offen, automatischer zweiter Versuch speichert',r==[4000,50] and x['n']==4000 and x['ps']==50,f"{r} → {x['n']} Formen, 1:{x['ps']}");await pg.close()
    # Block fehlt / Formen laden langsam
    db=await_db=json.loads(json.dumps(d0));del db['formen']['gross_p0_1'];pg=await fresh(db);x=(await run(pg,INFO,'gross'))[0];r=await run(pg,"async()=>{const d=PLN.find(x=>x.id=='gross');const s=await savePlan(d);view='ed';edId='gross';edPi=0;window.__dl=[];await exportEd(String(exportEd).includes('exportEd(o)')?{mode:'vec',all:true}:true);return[s,__dl.length]}");ck('Fehlender Block: gekennzeichnet, Speichern und PDF gesperrt, nichts überschrieben',x['unv'] and r==[False,0] and await getdb(pg)==db);await pg.close()
    pg=await fresh(d0,NEU,"window.__delay={formen:3500}");r=await run(pg,"async()=>{view='ed';edA='';edId='gross';edPi=0;edRender(true);hist();page_().shapes=[...(page_().shapes||[]),{id:'neu',t:'line',pts:[[1,1],[2,2]]}];commit();await new Promise(r=>setTimeout(r,1200));return 1}");m=await getdb(pg)==d0;await pg.wait_for_timeout(2500);x=(await run(pg,INFO,'gross'))[0];ck('Bearbeitet, bevor die Formen geladen sind: gespeicherte Formen bleiben erhalten',m and x['n']==7000 and not x['unv'],f"{x['n']} Formen");await pg.close()
    # Vergleich main
    pg=await fresh(d0,MAIN);r=await run(pg,"async()=>{const d=PLN.find(x=>x.id=='gross');let k=0;window.__fail=(o,p)=>/_1$/.test(p)||p.startsWith('plaene');d.pages[0].shapes=d.pages[0].shapes.slice(3000);await savePlan(d);return 1}");await pg.close();pg=await opn(c,errs,None,MAIN);n=await run(pg,"async()=>(PLN.find(x=>x.id=='gross').pages[0].shapes||[]).length");print('     (main zum Vergleich) gleicher Abbruch: erwartet 7000 oder 4000 Formen, geladen',n);await pg.close()
    # Alter Programmstand öffnet neues Format und umgekehrt
    pg=await fresh(d0,MAIN);r=await run(pg,"async()=>{const d=PLN.find(x=>x.id=='gross'),n=(d.pages[0].shapes||[]).length;d.pages[0].shapes=d.pages[0].shapes.slice(0,20);await savePlan(d);await new Promise(r=>setTimeout(r,300));return n}");db=await getdb(pg);await pg.close();pg=await fresh(db);x=(await run(pg,INFO,'gross'))[0];ck('Alter Programmstand liest neues Format vollständig; danach im neuen Stand Maßstab erhalten',r==7000 and x['n']==20 and x['ps']==100 and not x['u'],f"alt liest {r}, neu {x['n']} Formen 1:{x['ps']}");await pg.close()
    await b.close()
  print(sum(R),'von',len(R),'bestanden | JS-Fehler:',errs[:4])
asyncio.run(main())
