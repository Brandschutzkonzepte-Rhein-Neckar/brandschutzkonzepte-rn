# Kundenausgabe gegen Arbeitsstand: was ist wirklich noch in der Datei?
from vh import *;import pymupdf,re,numpy as np,subprocess
from PIL import Image
R=[]
def ck(n,ok,i=''): R.append(bool(ok));print('OK  ' if ok else 'FEHL',n,('· '+str(i)) if i!='' else '',flush=True)
def offen(b): # Schnittmaske entfernen, damit auch Weggeschnittenes gefunden wird
  d=pymupdf.open(stream=b)
  for x in range(1,d.xref_length()):
    if d.xref_is_stream(x):
      s=d.xref_stream(x)
      if s and re.search(rb'/PlanHG\d+ Do',s): d.update_stream(x,s.replace(b' re W n',b' re n'))
  return pymupdf.open(stream=d.tobytes())
def im(b,dpi=110,i=0): q=pymupdf.open(stream=b)[i].get_pixmap(dpi=dpi);return np.asarray(Image.frombytes('RGB',(q.width,q.height),q.samples)).astype(int)
def pop(b): open('/tmp/vi/_p.pdf','wb').write(b);return subprocess.run(['pdftotext','-layout','/tmp/vi/_p.pdf','-'],capture_output=True,text=True).stdout
async def imp(pg,f,s=None,cut=None,k=1,rahmen=False):
  await lade(pg,P+f+'.pdf','.vbb')
  if await pg.query_selector('[data-ps]'): await pg.click('[data-ps="%d"]'%(s or 0))
  await pg.wait_for_selector('.vbg',timeout=60000);await pg.wait_for_function("!document.getElementById('vbT').textContent.includes('wird')",timeout=60000);await pg.check('[name=z][value=neu]');await pg.fill('#vbE','100')
  if not rahmen and await pg.is_checked('#vbRa'): await pg.uncheck('#vbRa')
  await pg.wait_for_timeout(100);await pg.click('#vbI');await pg.wait_for_function("!document.getElementById('vbd').open",timeout=30000)
  if cut: await run(pg,"c=>{const v=page_().vb;v.x+=c[0]-v.cut[0];v.y+=c[1]-v.cut[1];v.cut=c;commit();return 1}",cut)
async def main():
  async with async_playwright() as p:
    b,c=await start(p);e=[];pg=await opn(c,e);await ed(pg);await neu(pg);zw=lambda z:pg.evaluate("z=>{window.__zw=z}",z)
    C=[55,6,330,245];await imp(pg,'EG',cut=C)
    await zw('arbeit');A=await ex(pg);await zw('kunde');K=await ex(pg);tA,tK=pop(A),pop(K)
    ck('Arbeitsstand: gekennzeichnet, Weggeschnittenes noch auslesbar (Einschränkung wird genannt)','ARBEITSSTAND' in tA and 'LEGENDE' in tA)
    ck('Kundenausgabe: Legende aus dem Original nicht mehr auslesbar, keine Kennzeichnung','LEGENDE' in tA and 'LEGENDE' not in tK and 'Dichtschlie' not in tK and 'ARBEITSSTAND' not in tK)
    oa,ok_=offen(A),offen(K);S=pymupdf.Rect(*[v*72/25.4 for v in C]);aus=lambda d:[q for q in d[0].get_drawings() if not (pymupdf.Rect(q['rect'])+(-2,-2,2,2)).intersects(S)];weit=lambda d:[q for q in d[0].get_drawings() if q['rect'].x1>S.x1+4 or q['rect'].y1>S.y1+4 or q['rect'].x0<S.x0-4 or q['rect'].y0<S.y0-4]
    ck('Ohne Schnittmaske geöffnet: im Arbeitsstand Pfade außerhalb, in der Kundenausgabe keine',len(aus(oa))>50 and not aus(ok_) and not weit(ok_),[len(aus(oa)),len(aus(ok_)),len(weit(ok_))])
    a,k=im(A),im(K);D=(np.abs(a[60:]-k[60:]).max(2)>60).mean()*100;ck('Beide sehen gleich aus, Kundenausgabe bleibt Vektor',D<.01 and not pymupdf.open(stream=K)[0].get_images() and len(pymupdf.open(stream=K)[0].get_drawings())>5000,'%.4f %%'%D)
    roh=K+b''.join((pymupdf.open(stream=K).xref_stream(x) or b'') for x in range(1,pymupdf.open(stream=K).xref_length()) if pymupdf.open(stream=K).xref_is_stream(x));ck('Keine Ebenennamen, Anmerkungen, Zusatzdaten',not any(w in roh for w in(b'Allgemein Dokumentation',b'/OCG',b'/PieceInfo',b'/ActualText',b' BDC')))
    # verdeckt durch eigene Fläche
    await run(pg,"""()=>{const v=page_().vb;page_().shapes.push({id:'w1',t:'area',pts:[[58,40],[112,40],[112,85],[58,85]],fill:'#ffffff',op:1});commit();return 1}""");await zw('kunde');K2=await ex(pg);R0=pymupdf.Rect(*[v*72/25.4 for v in(59,41,111,84)]);voll=lambda b:len([q for q in offen(b)[0].get_drawings() if pymupdf.Rect(q['rect']) in R0]);w1,w2=voll(K),voll(K2);ck('Unter weißer Fläche Verdecktes (Räume mit Beschriftung) ist nicht mehr in der Datei',w1>100 and w2==0,[w1,w2])
    await run(pg,"()=>{page_().shapes.find(s=>s.id=='w1').op=.5;commit();return 1}");K3=await ex(pg);ck('Halbtransparente Fläche entfernt nichts',voll(K3)>=w1)
    ck('Original und Zeichnung bleiben unverändert (alles wiederherstellbar)',list(FILES.values())[0]==open(P+'EG.pdf','rb').read() and await run(pg,"()=>vbLes(page_().vb).then(R=>R.EL.length>8000)"))
    # Scan mit Ausschnitt: sperren, dann Hintergrund als Bild
    await neu(pg,id='s1');await imp(pg,'SCAN',1,cut=[20,20,150,200]);x=await ex(pg);t=await pg.inner_text('#dlg');ck('Zugeschnittener Scan: keine Kundenausgabe als Vektor, Grund wird genannt',x is None and 'nur teilweise sichtbar' in t,t[:120].replace('\n',' '));await pg.screenshot(path='e1.png')
    await run(pg,"()=>{window.__dl=[];$('pxB').click();return 1}")
    for _ in range(60):
      await pg.wait_for_timeout(200)
      if await pg.evaluate("window.__dl.length"): break
    x=base64.b64decode((await pg.evaluate("window.__dl[0].b64")).split(',')[1]);g=pymupdf.open(stream=x);q=g[0].get_image_info()[0]['bbox'];ck('„Hintergrund als Bild“: nur der Ausschnitt steckt in der Datei',abs((q[2]-q[0])*25.4/72-130)<.6 and abs((q[3]-q[1])*25.4/72-180)<.6,[round(v*25.4/72,1) for v in q]);await zw('arbeit');y=await ex(pg);a,k=im(y),im(x);h=min(len(a),len(k));ck('… und sieht aus wie der Arbeitsstand',np.abs(a[60:h]-k[60:h]).mean()<4,'%.2f'%np.abs(a[60:h]-k[60:h]).mean())
    await zw('kunde');r=await ex(pg,'ras');ck('Raster-PDF als Kundenausgabe enthält nur ein Seitenbild',len(pymupdf.open(stream=r)[0].get_images())==1)
    # Dialog
    await run(pg,"()=>{exportDlg(true);return 1}");t=await pg.inner_text('#dlg');ck('Exportdialog: Kundenausgabe ist vorausgewählt, Unterschied erklärt','endgültig aus der Datei entfernt' in t and 'nicht die fachliche Freigabe' in t);await pg.screenshot(path='e2.png');await pg.click('[data-pxv=arbeit]');ck('… Arbeitsstand nennt die Einschränkung','auslesbar' in await pg.inner_text('#pxz'));await run(pg,"()=>{dlg.close();return 1}")
    # Mängel in einer von zwei Seiten sperrt die ganze Datei
    # alter Bildweg in der Kundenausgabe
    await neu(pg,id='b1');await pg.evaluate("window.__z=1");await lade(pg,P+'EG.pdf','.vbg');await pg.click('#vbB');await pg.wait_for_selector('#pclOk',timeout=20000);await pg.click('#pclAll');await pg.wait_for_timeout(5000);await run(pg,"()=>{setSc(page_(),100);commit();return 1}")
    await run(pg,"async()=>{window.__dl=[];await exportEd({mode:'vec',all:true,bg:true,zweck:'arbeit'});await exportEd({mode:'vec',all:true,bg:true,zweck:'kunde'});return 1}");print(await pg.evaluate("document.getElementById('dlg').open&&document.getElementById('dlg').innerText"));z=[base64.b64decode(q['b64'].split(',')[1]) for q in await pg.evaluate("window.__dl")];open('_a.pdf','wb').write(z[0]);open('_k.pdf','wb').write(z[1]);a,k=im(z[0]),im(z[1]);ck('Bisheriger Bildimport: Kundenausgabe sieht gleich aus',len(z)==2 and np.abs(a[60:]-k[60:]).mean()<2.5,'%.2f'%np.abs(a[60:]-k[60:]).mean())
    ck('Keine JavaScript-Fehler',not e,e[:3]);await b.close();print(sum(R),'von',len(R))
asyncio.run(main())
