# Hauptabnahme Bachfeld EG: Import, Bereinigung mit Klicks, CAD-Elemente, Speichern, Neuladen, Export
from vh import *;import pymupdf,numpy as np,io
from PIL import Image
R=[]
def ck(n,ok,i=''): R.append(bool(ok));print('OK  ' if ok else 'FEHL',n,('· '+str(i)) if i!='' else '',flush=True)
IMG=lambda b,dpi=150:np.asarray(Image.frombytes('RGB',(lambda q:(q.width,q.height))(q:=pymupdf.open(stream=b)[0].get_pixmap(dpi=dpi)),q.samples)).astype(int)
async def main():
  async with async_playwright() as p:
    b,c=await start(p);e=[];pg=await opn(c,e);await ed(pg);await neu(pg)
    await lade(pg,P+'EG.pdf','.vbg');await pg.wait_for_function("document.getElementById('vbT').textContent.includes('gleich wie')",timeout=20000);ck('Darstellung geprüft: gleich wie Original',True)
    ck('Ohne Bestätigung kein Import, kein Maßstab vorausgewählt',await pg.is_disabled('#vbI') and await pg.query_selector('[name=m]:checked') is None)
    await pg.click('text=laut Plantext');bx=await (await pg.query_selector('.vbcv')).bounding_box();s=min((bx['width']-24)/420,(bx['height']-24)/297);x0=bx['x']+(bx['width']-420*s)/2;y0=bx['y']+(bx['height']-297*s)/2
    async def zieh(a,z):
      await pg.mouse.move(x0+a[0]*s,y0+a[1]*s);await pg.mouse.down();await pg.mouse.move(x0+(a[0]+z[0])/2*s,y0+(a[1]+z[1])/2*s,steps=3);await pg.mouse.move(x0+z[0]*s,y0+z[1]*s,steps=3);await pg.mouse.up()
    await zieh((420,297),(334,251.4));await zieh((0,0),(58,4.8));await pg.wait_for_timeout(150);HINW=await pg.inner_text('#vbW') if await pg.is_visible('#vbW') else '';await pg.click('#vbIb');await pg.wait_for_selector('#vcR');await pg.wait_for_timeout(2500)
    v=await run(pg,"()=>[pSc(page_()),page_().vb.k,page_().vb.x-page_().vb.cut[0],page_().vb.y-page_().vb.cut[1]]");DX,DY=v[2],v[3];ck('Importiert in Originalgröße 1:100, Verschiebung für Rahmen vorher angezeigt',v[0]==100 and v[1]==1 and abs(DX)<.02 and (abs(DY)<.02 or 'nach unten verschoben' in HINW),[v,HINW])
    unb=await ex(pg) # noch unbereinigt
    # Bereinigen
    bx=await (await pg.query_selector('.vbcv')).bounding_box();s=min((bx['width']-24)/420,(bx['height']-24)/297);x0=bx['x']+(bx['width']-420*s)/2;y0=bx['y']+(bx['height']-297*s)/2
    await pg.click('[data-tg="F#00a851"]');await pg.click('[data-tg="F#f50000"]');await pg.wait_for_timeout(1500)
    # Schraffurlinien: eine anklicken -> gleiche Farbe wählen -> ausblenden, Türbogen wieder einblenden
    await pg.click('[data-tg="L#f50000"]');await pg.wait_for_timeout(1200)
    await pg.mouse.click(x0+202*s,y0+77.5*s);await pg.wait_for_timeout(300);t=await pg.inner_text('#vcR');ck('Ausgeblendetes Element anklickbar','Wieder einblenden' in t,t[:60].replace('\n',' '))
    await pg.click('[data-do=gleich]');await pg.click('[data-do=an]');await pg.wait_for_timeout(300);ck('Türbogen einzeln wieder eingeblendet, Farbregel bleibt','17 einzeln wieder' in await pg.inner_text('#vcR'))
    # Symbole per Rahmen: Feuerlöscher + Saugstelle, T30-Schilder, DS, Fluchtpfeil
    for r in((212.5,109,229.5,134.5),(153,68,166,81),(178.6,66.8,190.5,79.6),(193.5,62.2,200.5,68.6),(192.5,81.5,201,88.5),(237.5,114.5,246,121.5),(241,121.5,250.5,128.5),(188,121.5,196.5,128.3),(180,124,186.3,132)):
      await zieh(r[:2],r[2:]);await pg.wait_for_timeout(120)
      if await pg.query_selector('[data-do=aus]'): await pg.click('[data-do=aus]')
      else: print('   nichts gewählt bei',r)
    await pg.wait_for_timeout(2500);await pg.screenshot(path='c1.png');await pg.click('#vcM [data-m=x]');await pg.wait_for_timeout(1200);await pg.screenshot(path='c2.png')
    st=await pg.inner_text('#vcR');print('  ',st[st.index('Ausgeblendetes rot'):][:160].replace('\n',' '))
    await pg.click('#vcU');await pg.wait_for_timeout(300);await pg.click('#vcD');await pg.wait_for_timeout(300);await pg.click('#vcO');await pg.wait_for_timeout(3500);await pg.screenshot(path='c3.png')
    # CAD-Elemente darüber
    await run(pg,"""async()=>{const A=(o)=>page_().shapes.push({id:nid('s'),...o});hist();A({t:'area',pts:[[150.6,31.6],[181,31.6],[181,81.7],[150.6,81.7]],fill:'#9fd59a',op:.6});A({t:'wall',pts:[[149.3,30.4],[182.3,30.4]],sw:2.6,kl:'fb'});A({t:'dim',pts:[[98.1,238],[141.8,238],[120,246]]});A({t:'sign',k:Object.keys(PT).find(k=>/Feuerlöscher/.test(PT[k][0])),x:216,y:113,w:9,h:9});A({t:'text',x:200,y:100,w:40,h:8,text:'Neu: Flur T 30',fs:4});A({t:'tafel',k:'leg',x:338,y:20,w:72,h:60});A({t:'tafel',k:'st',x:338,y:200,w:72,h:52});commit();return 1}""");await pg.wait_for_timeout(1500)
    ck('Bemaßung über dem Original: 4,37 m',await run(pg,"()=>pageSVG(doc_(),page_(),null,'vb').includes('4,37')"))
    ber=await ex(pg);await pg.wait_for_timeout(300);await pg.screenshot(path='c4.png');open('/home/claude/vi/EG_neu.pdf','wb').write(ber)
    g=pymupdf.open(stream=ber)[0];D=g.get_drawings();ck('Export A3, keine Rasterbilder, Vektoren erhalten',[round(v*25.4/72) for v in g.rect[2:]]==[420,297] and not g.get_images() and len(D)>7000,f'{len(D)} Pfade, {len(ber)//1024} KB, Bilder {len(g.get_images())}')
    # unverändert außerhalb der ausgeblendeten Elemente: Vergleich Original gegen unbereinigten Export im Ausschnitt
    o=IMG(open(P+'EG.pdf','rb').read());u=IMG(unb);k=150/25.4;q=lambda I:I[int(11*k):int(250*k),int(60*k):int(332*k)];import pymupdf as mu;O0=mu.open(P+'EG.pdf');Z=mu.open();r=O0[0].rect;g=Z.new_page(width=r.width,height=r.height);dy=DY*72/25.4;g.show_pdf_page(mu.Rect(0,dy,r.width,r.height+dy),O0,0);d=np.abs(q(IMG(Z.tobytes()))-q(u)).max(2);d=d>40;ck('Unbereinigter Export = Original im Ausschnitt (150 dpi)',d.mean()<.0002,'%.4f %% abweichend'%(d.mean()*100))
    # Speichern / neu laden
    v1=await run(pg,"()=>JSON.stringify([page_().vb,page_().massstab,page_().shapes.length])");await pg.wait_for_timeout(900);db=json.loads(await pg.evaluate("localStorage.getItem('__db')"));ck('Datenbank: kein Element des PDFs als Datensatz, Eintrag klein',len(json.dumps(db['plaene2']['t1']))<4000 and sum(len(f['s']) for k,f in db['formen2'].items() if k.startswith('t1'))==7,f"{len(json.dumps(db['plaene2']['t1']))} Byte, Formen 7")
    ck('Original unverändert gespeichert',FILES[list(FILES)[0]]==open(P+'EG.pdf','rb').read())
    await pg.close();pg=await opn(c,e);await ed(pg);await run(pg,"async()=>{edA='';edId='t1';edPi=0;edNeedFit=true;edRender(true);return 1}");await pg.wait_for_timeout(4000);ck('Neu geöffnet: gleiche Angaben',v1==await run(pg,"()=>JSON.stringify([page_().vb,page_().massstab,page_().shapes.length])"));await pg.screenshot(path='c5.png')
    n=await ex(pg);a,z=IMG(ber),IMG(n);ck('Export nach Neuladen gleich',np.abs(a-z).max()==0)
    # Zoom-Kachel
    await run(pg,"async()=>{edV.s=14;edV.x=150;edV.y=60;edRender(false);return 1}");await pg.wait_for_timeout(2500);ck('Beim Zoomen scharf nachgezeichnet',await run(pg,"()=>!!VB.til&&document.querySelectorAll('#L-vb image').length==2"));await pg.screenshot(path='c6.png')
    # alles wiederherstellen
    await run(pg,"()=>{fitView();edRender(true);return 1}");await pg.click('[data-act=vbclean]');await pg.wait_for_selector('[data-do=reset]');await pg.wait_for_timeout(500);await pg.click('[data-do=reset]');await pg.click('#vcO');await pg.wait_for_timeout(2500);await run(pg,"async()=>{page_().shapes=[];commit();return 1}");w=await ex(pg);ck('Alles wiederhergestellt = unbereinigter Import',np.abs(IMG(w)-IMG(unb)).max()==0)
    await run(pg,"()=>{undo();undo();return 1}");ck('Rückgängig bringt Bereinigung zurück',await run(pg,"()=>page_().vb.c.far?.length==3"))
    ck('Keine JavaScript-Fehler',not e,e[:3]);await b.close();print(sum(R),'von',len(R))
asyncio.run(main())
