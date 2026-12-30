# Vollständigkeit: Treppen, Aufzüge, Balkone, dünne Wände als native Linien; Maßstab; Export
from vh import *;import pymupdf
async def main():
  async with async_playwright() as p:
    b,c=await start(p);e=[];pg=await opn(c,e);await ed(pg)
    for f,ty,fm in(('EG','frp','A3'),('EG','frei','A3'),('13OG','frei','A3'),('UG','frei','A2')):
      i=f'{f}_{ty}';await neu(pg,typ=ty,id=i,fmt=fm);await pg.set_input_files('#pl-file',P+f+'.pdf');await pg.wait_for_selector('#agE .vbi',timeout=60000);await pg.click('text=laut Plantext');k=await pg.inner_text('#agI');w=await pg.inner_text('#agW')
      if ty=='frei':await pg.screenshot(path=f'd_{i}_v.png')
      await pg.click('#agI');await pg.wait_for_function("!document.getElementById('vbd').open",timeout=30000);await pg.wait_for_timeout(1300);await pg.screenshot(path=f'd_{i}.png')
      v=await run(pg,"()=>{const p=page_(),n={},ar=area_(doc_(),p);let o=0;p.shapes.forEach(s=>{const k=s.nm||s.t;n[k]=(n[k]||0)+1;(s.pts||[]).forEach(q=>{if(q[0]<ar.x-.2||q[0]>ar.x+ar.w+.2||q[1]<ar.y-.2||q[1]>ar.y+ar.h+.2)o++})});const W=p.shapes.filter(s=>s.t=='wall'&&Math.abs(s.pts[0][0]-s.pts[1][0])<.05&&Math.abs(s.pts[0][1]-s.pts[1][1])*pSc(p)>3000).map(s=>[s.pts[0][0],s.sw]).sort((a,b)=>a[0]-b[0]);const m=[];for(const a of W)for(const b of W){const l=(b[0]-b[1]/2-a[0]-a[1]/2)*pSc(p)/1000;if(l>4.33&&l<4.41)m.push(+l.toFixed(3))}return{n,sc:pSc(p),aussen:o,pr:prL(p).map(q=>q.g),m}}");print(i,k,'|',w,v,flush=True)
      x=await ex(pg);open(f'd_{i}.pdf','wb').write(x);g=pymupdf.open(stream=x);print('  Bilder',len(g[0].get_images()),'Text',len(g[0].get_text()))
      if ty=='frp':
        q=await run(pg,"()=>{const s=page_().shapes.filter(s=>s.nm=='Bauteilkante').sort((a,b)=>Math.hypot(b.pts[1][0]-b.pts[0][0],b.pts[1][1]-b.pts[0][1])-Math.hypot(a.pts[1][0]-a.pts[0][0],a.pts[1][1]-a.pts[0][1]))[0],r=$('cvw').getBoundingClientRect(),m=[(s.pts[0][0]+s.pts[1][0])/2,(s.pts[0][1]+s.pts[1][1])/2];return[s.id,r.left+(m[0]-edV.x)*edV.s,r.top+(m[1]-edV.y)*edV.s,s.pts]}");await pg.mouse.click(q[1],q[2]);await pg.wait_for_timeout(200);print('  Linie anklickbar',await run(pg,"()=>edSel[0]")==q[0]);await pg.keyboard.press('Delete');await pg.wait_for_timeout(150);print('  gelöscht',await run(pg,"i=>!shapeById(i)",q[0]));await pg.keyboard.press('Control+z');await pg.wait_for_timeout(1200);a=await run(pg,"()=>JSON.stringify(page_().shapes)");await pg.close();pg=await opn(c,e);await ed(pg);await run(pg,"i=>{edA='';edId=i;edPi=0;edRender(true);return 1}",i);await pg.wait_for_timeout(500);print('  gespeichert',a==await run(pg,"()=>JSON.stringify(page_().shapes)"))
    print('Fehler',e);await b.close()
asyncio.run(main())
