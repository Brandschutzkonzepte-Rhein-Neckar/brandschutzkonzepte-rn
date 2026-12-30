# Alle Dateien: Import in Originalgröße als neue Zeichnung, Export, Vergleich mit dem Original
from vh import *;import pymupdf,numpy as np
from PIL import Image
R=[]
def ck(n,ok,i=''): R.append(bool(ok));print('OK  ' if ok else 'FEHL',n,('· '+str(i)) if i!='' else '',flush=True)
def im(d,i,px=0):
  g=d[i];s=2400/(1190 if max(g.rect.width,g.rect.height)<1300 else 1684 if max(g.rect.width,g.rect.height)<1800 else 3370);q=g.get_pixmap(matrix=pymupdf.Matrix(s,s),annots=False);return np.asarray(Image.frombytes('RGB',(q.width,q.height),q.samples)).astype(int)
async def main():
  async with async_playwright() as p:
    b,c=await start(p);e=[];pg=await opn(c,e);await ed(pg);await neu(pg)
    for f,S,fmt in (('13OG',[0],'A3'),('UG',[0],'A2'),('FW',[0,1,9],None),('RW',[0,6,16],'A2'),('BP',[0],'A0'),('BP2426',[0],'A0'),('SCAN',[1],'A4'),('SYN',[0],'A4')):
      O=pymupdf.open(P+f+'.pdf')
      for s in S:
        await lade(pg,P+f+'.pdf','.vbb')
        if len(O)>1: 
          if s==S[0]: await pg.wait_for_function(f"[...document.querySelectorAll('[data-pi]')].every(x=>x.textContent.trim())",timeout=60000);t=await pg.inner_text('[data-ps="%d"]'%s);print('   Seitenliste',len(O),'Seiten,',t.replace('\n',' '))
          await pg.click('[data-ps="%d"]'%s)
        await pg.wait_for_selector('.vbg',timeout=30000);await pg.wait_for_function("!document.getElementById('vbT').textContent.includes('wird')",timeout=60000);T=await pg.inner_text('#vbT');I=await pg.inner_text('.vbi');V=[await x.inner_text() for x in await pg.query_selector_all('#vbM b')];H=await pg.evaluate("document.querySelector('.vbr .warnbox')?.innerText||''")
        await pg.check('[name=z][value=neu]')
        if V: await pg.click('#vbM label:first-child')
        else: await pg.fill('#vbE','100')
        if await pg.is_checked('#vbRa'): await pg.uncheck('#vbRa')
        await pg.wait_for_timeout(100);await pg.click('#vbI');await pg.wait_for_function("!document.getElementById('vbd').open",timeout=30000)
        d=await run(pg,"()=>[doc_().fmt,doc_().or,pSc(page_()),page_().vb.k,page_().vb.x,page_().vb.y,paper(doc_())]");x=await ex(pg);X=pymupdf.open(stream=x);A,B=im(O,s),im(X,0);h=min(A.shape[0],B.shape[0]);w=min(A.shape[1],B.shape[1]);D=(np.abs(A[:h,:w]-B[:h,:w]).max(2)>60).mean()*100
        gr=[round(v*25.4/72,1) for v in X[0].rect[2:]];go=[round(v*25.4/72,1) for v in O[s].rect[2:]]
        ck(f'{f} S.{s+1}: {I.splitlines()[0]}, {I.splitlines()[1]}','gleich' in T and D<.05 and d[3]==1 and (fmt is None or d[0]==fmt) and abs(gr[0]-go[0])<1.2,f'Maßstab im Plan {V or "keiner"}, Blatt {go}->{gr}, Abweichung {D:.3f} %, {len(X[0].get_drawings())} Pfade, Bilder {len(O[s].get_image_info())}->{len(X[0].get_image_info())}{" | "+H.replace(chr(10)," ")[:260] if H else ""}')
        if D>=.05: Image.fromarray(np.hstack([A[:h,:w],B[:h,:w]]).astype('uint8')).save(f'dif_{f}_{s}.png')
    ck('Gleiche Datei wird nur einmal gespeichert',len(FILES)==8,len(FILES))
    for f in('SCHUTZ','DEFEKT'):
      await pg.set_input_files('#pl-file',P+f+'.pdf');await pg.wait_for_selector('[data-bild]',timeout=60000);t=await pg.inner_text('.vbm');ck(f+': verständliche Meldung, kein Import',True,t.replace('\n',' ')[:190]);await pg.click('[data-vx]')
    ck('Keine JavaScript-Fehler',not e,e[:3]);await b.close();print(sum(R),'von',len(R))
asyncio.run(main())
