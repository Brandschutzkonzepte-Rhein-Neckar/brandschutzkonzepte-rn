# Versionsschutz: ältere Stände auf derselben (lokalen) Datenbank
import sys;sys.path.insert(0,'/tmp/sbt');sys.path.insert(0,'/tmp/vi')
import importlib;src=open('/tmp/vi/t4.py').read();exec(src[:src.index('async def main')])
EXP="async z=>{window.__p=0;const o=URL.createObjectURL;URL.createObjectURL=b=>{if(b.type=='application/pdf')window.__p++;return o.call(URL,b)};const s=window.jspdf;try{if(typeof exportDlg=='function'&&exportEd.length)await exportEd({mode:z,all:true,bg:false});else await exportEd(true)}catch(e){window.__e=String(e)}await new Promise(r=>setTimeout(r,2500));URL.createObjectURL=o;const t=dlg.open?dlg.innerText.slice(0,160):'';dlg.open&&dlg.close();return[window.__p,t,window.__e||'']}"
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path='/usr/bin/google-chrome');mode();leer()
    N=await G(b,8796).start();await lager(N)
    await N.r("async()=>{for(const[i,vb]of[['g1',1],['g2',0]]){const d={id:i,a:'',typ:'frei',fmt:'A3',or:'q',name:'Schutz '+i,meta:{nr:'1'},pages:[{id:'p1',name:'S1',f:null,side:'v',shapes:[{id:'x1',t:'wall',pts:[[50,50],[150,50]],sw:1.6}],massstab:100}]};PLN.push(d);await savePlan(d)}return 1}")
    ALT=[('1.1.4',8797),('Zwischenstand',8798),('vor 1.1.4 (veröffentlicht)',8799)];V=[]
    for n,p in ALT: # ältere Stände haben die Zeichnung schon offen, bevor der Hintergrund dazukommt
      M=await G(b,p).start();await lager(M);await M.oeffne('g1');V.append((n,p,M))
    await N.oeffne('g1');pg=N.p;await pg.set_input_files('#pl-file',P+'EG.pdf');await pg.wait_for_selector('.vbg',timeout=60000);await pg.wait_for_function("!document.getElementById('vbT').textContent.includes('wird')",timeout=60000);await pg.click('text=laut Plantext');await pg.check('[name=z][value=hier]') if await pg.query_selector('[name=z][value=hier]:not([disabled])') else await pg.check('[name=z][value=seite]');await pg.click('#vbI');await pg.wait_for_function("!document.getElementById('vbd').open",timeout=30000);await W(7)
    d=db();s=d['plaene2/g1'];h=d['plaene/g1'];ck('Zeichnung mit PDF-Hintergrund liegt am geschützten Ort, am alten Ort nur ein Hinweisblatt',any(q.get('vb') for q in s['pages']) and h['hinweis']==2 and 'vb' not in json.dumps(h) and 'neue Editorversion' in h['name'] and 'plaene2/g2' not in d and d['plaene/g2']['pages'][0]['bloecke']==1)
    echt=lambda:json.dumps({k:v for k,v in db().items() if k.startswith(('plaene2/g1','formen2/g1'))},sort_keys=True);E0=echt()
    for n,p,M in V:
      await W(1)
      for frisch in(False,True):
        if frisch: await M.neu();await M.oeffne('g1')
        else: await M.r("()=>{edRender(true);return 1}")
        w=n+(' nach Neuladen' if frisch else ' mit offener Zeichnung');r=await M.r(EXP,'vec');txt=await M.r("()=>(page_().shapes||[]).map(s=>s.text||s.t).join(' ')");ck(f'Version {w}: kein unvollständiger Plan',r[0]==0 or 'Dieses Blatt ist kein Plan' in txt,'gesperrt' if r[0]==0 else 'nur Hinweisblatt: '+txt[:60])
        await M.p.screenshot(path='/tmp/vi/v_%d_%d.png'%(p,frisch))
        await M.r("async()=>{try{page_().shapes.push({id:'boes',t:'wall',pts:[[1,1],[9,9]],sw:1});commit();await savePlan(doc_())}catch(e){}return 1}");await W(1.5);ck(f'Version {w}: Speichern berührt die geschützte Zeichnung nicht',echt()==E0)
        await M.r("()=>{dlg.open&&dlg.close();return 1}")
      await M.neu();await M.oeffne('g2');r=await M.r(EXP,'vec');ck(f'Version {n}: Zeichnungen ohne PDF-Hintergrund gehen wie bisher',r[0]==1,r)
    # Alter Stand überschreibt das Hinweisblatt mit seiner früheren Fassung
    st=db()['plaene/g2'];st=dict(st,name='Schutz g1');st.pop('stand');st.pop('folge',None);st['pages'][0]={k:v for k,v in st['pages'][0].items() if k not in('bloecke',)};put('plaene','g1',st);put('formen','g1_p1_0',{'pl':'g1','pg':'p1','k':0,'s':[{'id':'vonalt','t':'wall','pts':[[5,5],[60,5]],'sw':1.6}]})
    await N.neu();await W(13);d=db();k=[i for i in d if i.startswith('plaene/g1-')];ck('Fassung des alten Standes wird als eigene Zeichnung gesichert, Hinweisblatt wiederhergestellt, Original unberührt',len(k)==1 and 'aus älterer Version' in d[k[0]]['name'] and any(s['id']=='vonalt' for i,v in d.items() if i.startswith('formen/g1-') for s in v['s']) and d['plaene/g1'].get('hinweis')==2 and echt()==E0,k)
    # neuer Stand liest eigenen Schutz und sperrt sich bei noch neueren Formaten
    await N.neu();await N.oeffne('g1');i=await N.r("()=>[page_().unv||0,(doc_().pages||[]).some(q=>q.vb),doc_().pages.reduce((n,q)=>n+q.shapes.length,0)]");ck('Neuer Stand öffnet geschützte Zeichnung vollständig',i==[0,True,1],i)
    s=db()['plaene/g2'];s['pages'][0]['bloecke']=s['pages'][0]['sc']='v3:1';put('plaene','g2',s);await N.neu();await N.oeffne('g2');r=await N.r(EXP,'vec');h=await N.r("()=>$('scw')?.innerText||''");ck('Noch neueres Format: neuer Stand sperrt sich selbst mit klarer Meldung',r[0]==0 and 'neuer' in r[1] and 'neu laden' in h,[r[1][:140].replace('\n',' '),h[:80]])
    ck('Keine JavaScript-Fehler im neuen Stand',not N.err,N.err[:3]);await b.close();print(sum(R),'von',len(R))
asyncio.run(main())
