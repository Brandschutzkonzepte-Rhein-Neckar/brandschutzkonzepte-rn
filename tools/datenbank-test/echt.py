from sh import *
P=int(sys.argv[1]);R=[]
def ck(n,ok,i=''): R.append(bool(ok));print('OK  ' if ok else 'FEHL',n,('· '+str(i)) if i!='' else '',flush=True)
MK="""async([id,n,sc])=>{const d={id,a:'',typ:'frei',fmt:'A3',or:'q',name:'Test '+id,meta:{nr:'1'},pages:[{id:'p',name:'S1',f:null,side:'v',shapes:[...Array.from({length:n},(_,i)=>({id:'w'+i,t:'wall',pts:[[20,20+i%200],[120,20+i%200]],sw:1.6})),{id:'dm',t:'dim',pts:[[20,10],[120,10]]},{id:'fl',t:'area',pts:[[20,20],[120,20],[120,120],[20,120]],lab:true}]},{id:'q',name:'S2',f:null,side:'v',shapes:[{id:'k',t:'wall',pts:[[1,1],[2,2]],sw:1}]}]};setSc(d.pages[0],sc);setSc(d.pages[1],50);PLN.push(d);return await savePlan(d)}"""
TX="""async id=>{const d=PLN.find(x=>x.id==id);return [...pageSVG(d,d.pages[0]).matchAll(/<text[^>]*>([^<]*)</g)].map(m=>m[1]).filter(t=>/^\\d+,\\d\\d( m²)?$/.test(t))}"""
ED="async s=>{hist();eval('(p=>{'+s+'})')(page_());commit();return 1}"
def voll(D,id): # Konsistenz direkt in der Datenbank
  p=D['plaene/'+id];return [sum(len(D[f"formen/{id}_{q['id']}_{k}"]['s']) for k in range(q['bloecke'])) for q in p['pages']]
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path='/usr/bin/google-chrome');mode();leer();A=await G(b,P).start()
    ck('Anmeldung und Zugriff über echte Regeln',await A.r("async()=>!!db&&!!window.SBRELOAD"))
    # Speichern/Laden
    ck('Speichern über PostgREST',await A.r(MK,['a',3,100]));t0=await A.r(TX,'a');await A.neu();x=await A.i('a');ck('Neu geladen: 1:100 / 1:50, Bemaßung 10,00, Fläche 100,00 m²',x['ps']==[100,50] and await A.r(TX,'a')==t0 and '10,00' in t0 and '100,00 m²' in t0,(x['ps'],t0))
    await A.r(MK,['g',7000,100]);D=db();nb=D['plaene/g']['pages'][0]['bloecke'];await A.neu();x=await A.i('g');ck('Mehrere Speicherblöcke',nb>1 and x['n'][0]==7002 and x['ps']==[100,50],f"{nb} Blöcke, {x['n'][0]} Formen")
    ck('Ein Speichervorgang = ein Datenbankbefehl',(lambda l:len(l)==1 and l[0]['cols'].endswith('plaene'))((mode(),await A.r("async()=>{const d=PLN.find(x=>x.id=='g');return await savePlan(d)}"),mode())[2]['log']))
    await A.oeffne('g');await A.r(ED,"p.shapes=p.shapes.slice(0,5)");await W(1.8);D=db();await A.neu();x=await A.i('g');ck('Geschrumpft: übrige Blöcke geleert, Maßstab bleibt',x['n'][0]==5 and x['ps']==[100,50] and voll(D,'g')[0]==5 and not D['formen/g_p_1']['s'])
    # Unterbrechungen
    for m,t in (('vorher','Verbindung weg vor dem Senden'),('halb','Abbruch mitten in der Übertragung')):
      await A.r(MK,['u'+m,4000,100]);d0=db();mode(**{m:1});await A.oeffne('u'+m);await A.r(ED,"p.shapes=p.shapes.slice(1000);setSc(p,200)");await W(2.2);ck(t+': Datenbank unverändert',db()==d0);x=await A.i('u'+m);ck('… Änderung bleibt am Bildschirm, gilt als offen',x['n'][0]==3002 and x['offen'])
      mode();await W(16);D=db();ck('… automatische Wiederholung speichert vollständig',voll(D,'u'+m)[0]==3002 and D['plaene/u'+m]['pages'][0]['massstab']==200 and not (await A.i('u'+m))['offen'])
    d0=db();mode(vorher=1);await A.oeffne('uvorher');await A.r(ED,"p.shapes=[]");await W(1.5);await A.neu();mode();x=await A.i('uvorher');ck('Abbruch, dann Fenster zu: letzter vollständiger Stand da',x['n'][0]==3002 and x['ps'][0]==200)
    # Antwort verloren
    await A.oeffne('uvorher');mode(antwort=1);await A.r(ED,"p.shapes=p.shapes.slice(0,50)");await W(1.8);mode();s1=db()['plaene/uvorher']['stand'];await W(16);dlgo=await A.p.evaluate("document.querySelector('dialog').open");x=await A.i('uvorher');ck('Gespeichert, aber Antwort verloren: kein falscher Konflikt',not dlgo and not x['offen'] and voll(db(),'uvorher')[0]==50)
    # Zeitlimit des Servers innerhalb eines Befehls: Datenbankfehler in letzter Zeile -> alles zurück
    sql("create or replace function tst_boese() returns trigger language plpgsql as $$ begin if new.col='plaene' and new.id='uhalb' then raise exception 'Testfehler'; end if; return new; end $$; create trigger tst_b before insert or update on docs for each row execute function tst_boese()")
    d0=db();await A.oeffne('uhalb');await A.r(ED,"p.shapes=[]");await W(1.8);ck('Datenbankfehler in der letzten Zeile: auch Formen zurückgerollt',db()==d0);sql("drop trigger tst_b on docs; drop function tst_boese()");await W(16);ck('… danach automatisch gespeichert',voll(db(),'uhalb')[0]==0)
    # Fehlender Block + Wiederherstellung
    await A.r(MK,['f',5000,100]);sich=db();sql("create table if not exists tst_sicherung as select * from docs where col in('plaene','formen')");await A.neu();sql("delete from docs where col='formen' and id='f_p_1'");await A.neu();x=await A.i('f');await A.oeffne('f');d1=db();r=await A.r("async()=>{const d=doc_();const s=await savePlan(d);window.__n=0;const o=downloads;await exportEd(true);return [s,dlg.open&&dlg.innerText.includes('nicht vollständig')]}");ck('Fehlender Block: erkannt, Speichern und PDF gesperrt, nichts überschrieben',x['unv'] and r[0] is False and r[1] and db()==d1)
    sql("insert into docs select * from tst_sicherung where id='f_p_1' and col='formen'");await A.neu();x=await A.i('f');ck('Fehlender Block aus Sicherung zurückgeholt: vollständig, 1:100',x['n'][0]==5002 and x['ps'][0]==100 and not x['unv'] and db()==sich);sql("drop table tst_sicherung")
    # Bestand
    W1={'id':'w','t':'wall','pts':[[20,20],[120,20]],'sw':1.6}
    for id,pg,S in (('b1',{'sc':1,'img':'x','bg':{'x':1,'y':1,'w':200},'bgR':20000},[W1]),('b2',{'sc':1},[W1]),('b3',{'sc':1},[])):
      put('plaene',id,{'typ':'frp','fmt':'A3','or':'q','name':id,'a':'','meta':{'mass':'1:100'},'pages':[{'id':'p','name':'S','f':None,'side':'v',**pg}]});put('formen',id+'_p_0',{'pl':id,'pg':'p','k':0,'s':S})
    d0=db();await A.neu();v=await A.r("async()=>['b1','b2','b3'].map(i=>{const d=PLN.find(x=>x.id==i);return[scStat(d.pages[0],d),scLab(d.pages[0],d)]})");ck('Bestandszeichnungen: wiederhergestellt / ungeklärt / nicht gesetzt',v==[['ok','1:100'],['unklar','ungeklärt'],['fehlt','nicht gesetzt']] and db()==d0,v)
    # Zwei Geräte
    B=await G(b,P).start();await A.r(MK,['z',7000,100]);await W(1.5);x=await B.i('z');ck('Zwei Geräte: B sieht die neue Zeichnung von A',x and x['n'][0]==7002 and x['ps']==[100,50])
    await A.oeffne('z');await B.oeffne('z');await W(5.5);await A.r(ED,"p.shapes[0].pts[1][0]=222");await W(5);x=await B.i('z');ck('… A ändert, B zieht ohne Neuladen nach',x['x'][0][0]==222)
    await B.r(ED,"p.shapes[1].pts[1][0]=223");await W(2);x=await A.i('z');y=db()['formen/z_p_0']['s'];ck('… danach ändert B: beide Änderungen erhalten, kein Konflikt',y[0]['pts'][1][0]==222 and y[1]['pts'][1][0]==223 and not await B.p.evaluate("document.querySelector('dialog').open"));await W(6);x=await A.i('z');ck('… und A zeigt sie ebenfalls',x['x'][0][:2]==[222,223],x['x'][0][:2])
    await asyncio.gather(A.r(ED,"p.shapes=p.shapes.slice(2000)"),B.r(ED,"p.shapes[6900].pts[1][0]=333"));await W(3)
    D=db();I=[s['id'] for k in range(D['plaene/z']['pages'][0]['bloecke']) for s in D[f'formen/z_p_{k}']['s']];o=[await g.p.evaluate("document.querySelector('dialog').open&&document.querySelector('dialog').innerText") for g in (A,B)]
    ck('Gleichzeitig gespeichert: ein vollständiger Stand, keine doppelten Formen',len(I)==len(set(I)) and len(I) in (5002,7002),f"{len(I)} Formen, doppelt {len(I)-len(set(I))}");ck('… das zweite Gerät wird gefragt',sum(bool(q) for q in o)==1)
    g=A if o[0] else B
    if o[0] or o[1]:
      await g.p.click('#kfK');await W(3);D=db();k=[i for i in D if i.startswith('plaene/') and D[i]['name'].endswith('(Kopie)')];ck('… „Als Kopie speichern“: beide Stände in der Datenbank, Maßstäbe gleich',len(k)==1 and {voll(D,'z')[0],voll(D,k[0][7:])[0]}=={5002,7002} and [q['massstab'] for q in D[k[0]]['pages']]==[100,50])
    # exakt gleichzeitig: beide haben schon geprüft, beide schreiben
    await A.r(MK,['e',50,100]);await W(1.5);await A.oeffne('e');await B.oeffne('e');await W(5.5);mode(lahm=1200)
    await asyncio.gather(A.r(ED,"p.shapes=p.shapes.slice(0,20)"),B.r(ED,"p.shapes=p.shapes.slice(0,30)"));await W(9);mode();await W(5);o=[await g.p.evaluate("document.querySelector('dialog').open") for g in (A,B)];n=voll(db(),'e')[0];ck('Exakt gleichzeitig (beide schreiben): ein Gerät wird gefragt, beide Stände noch da',sum(o)==1 and n in(20,30),(o,n))
    if sum(o)==1:
      g=A if o[0] else B;await g.p.click('#kfK');await W(3);D=db();ck('… Kopie rettet den ersetzten Stand',{voll(D,i[7:])[0] for i in D if i.startswith('plaene/') and D[i]['name'].startswith('Test e')}=={20,30})
    # Formen und Zeichnung kommen in falscher Reihenfolge an
    r=await A.r("async()=>{const d=PLN.find(x=>x.id=='a')||0;const k=Object.keys(FRM).find(k=>k.startsWith('a_p_'));const n=d.pages[0].shapes.length;const x=JSON.parse(JSON.stringify({...d,pages:d.pages.map(({shapes,...p})=>p)}));x.stand='fremd';x.folge=[...(d.folge||[]),d.stand];nehmPlaene([...LPL.filter(y=>y.id!='a'),x]);const v=PLN.find(y=>y.id=='a');const a=v===d&&v.pages[0].shapes.length==n;Object.keys(FRM).filter(k=>k.startsWith('a_')).forEach(k=>FST[k]='fremd');nehmPlaene(LPL);const w=PLN.find(y=>y.id=='a');const e=w===x&&w.pages[0].shapes.length==n;await SBRELOAD();return [a,e]}");ck('Zeichnung kommt vor den Formen an: nie gemischt',r==[True,True],r)
    # offline
    await A.r(MK,['o',10,100]);await W(1);await B.neu();await B.oeffne('o');await A.oeffne('o');await W(5.5);await B.c.set_offline(True);await B.r(ED,"p.shapes=p.shapes.slice(0,3)");await W(1);await A.r(ED,"p.shapes.push(...Array.from({length:30},(_,i)=>({id:'n'+i,t:'wall',pts:[[1,i],[50,i]],sw:1})));setSc(p,50)");await W(2);n1=voll(db(),'o')[0];await B.c.set_offline(False);await W(17);D=db();op=await B.p.evaluate("document.querySelector('dialog').open");ck('B war offline: Arbeit von A bleibt erhalten, B wird gefragt',n1==42 and voll(D,'o')[0]==42 and op)
    await B.p.screenshot(path='/tmp/sbt/konflikt.png')
    if op: await B.p.click('#kfL');await W(2.5);x=await B.i('o');ck('… „Anderen Stand laden“: B zeigt Stand von A, 1:50',x['n'][0]==42 and x['ps'][0]==50 and not x['offen'])
    # Rückgängig nach fremder Änderung darf nichts zurückdrehen
    await W(6);await B.r(ED,"p.shapes[0].pts[1][0]=77");await W(7);await A.oeffne('o');await A.r(ED,"p.shapes[1].pts[1][0]=88");await W(3);u=await B.r("async()=>{undo();await new Promise(r=>setTimeout(r,1500));return page_().shapes[1].pts[1][0]}");ck('Rückgängig auf B dreht die Änderung von A nicht zurück',u==88 and db()['formen/o_p_0']['s'][1]['pts'][1][0]==88)
    print(sum(R),'von',len(R),'| JS-Fehler:',A.err[:3],B.err[:3]);await b.close()
asyncio.run(main())
