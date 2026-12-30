from vh import *;import pymupdf
async def main():
  async with async_playwright() as p:
    b,c=await start(p);e=[];pg=await opn(c,e);await ed(pg)
    async def setz(o):
      await pg.click('[data-tab=brand]');await pg.fill('[data-dm=objort]',o);await pg.keyboard.press('Tab');await pg.wait_for_timeout(900);t=await pg.inner_text('#ed-prp');i=t.find('Anforderungen am Ort');print('>>',o,'\n',t[i:t.find('Prüfhinweise')].replace('\n\n','\n')[:1100],flush=True)
      print('   lmin',await run(pg,"()=>lmin(doc_())"),await run(pg,"()=>{const w=page_().shapes.filter(s=>s.t=='wall');return[Math.min(...w.filter(s=>s.aw).map(s=>wandSw(s,doc_()))),Math.min(...w.filter(s=>!s.aw).map(s=>wandSw(s,doc_())))]}"))
    for f,s,ty in (('FW',8,'fwp'),('RW',16,'frp')):
      i='an'+f;await neu(pg,typ=ty,id=i,fmt='A3');await pg.set_input_files('#pl-file',f'/tmp/kv/2015-08 {f}-Pläne.pdf');await pg.wait_for_selector(f'[data-ps="{s-1}"]',timeout=60000);await pg.click(f'[data-ps="{s-1}"]');await pg.wait_for_selector('#agE .vbi',timeout=60000)
      if f=='FW':await pg.click('text=gemessen an der Angabe')
      else:await pg.fill('#agX','149.2')
      await pg.wait_for_timeout(5000);await pg.click('#agI');await pg.wait_for_function("!document.getElementById('vbd').open",timeout=30000);await pg.wait_for_timeout(1500)
      print(f,'Ort aus Plan:',await run(pg,"()=>[doc_().meta.objort,doc_().meta.objortq]"));t=await pg.inner_text('#ed-prp');i0=t.find('Anforderungen am Ort');print(t[i0:t.find('Prüfhinweise')][:900])
      await pg.screenshot(path=f'an_{f}.png')
      if f=='FW':
        for o in('67227 Frankenthal','Heidelberg','Bensheim','Frankenthal','Göppingen','Xyzhausen'):
          await setz(o)
          if o in('Heidelberg','Bensheim','67227 Frankenthal'):
            x=await ex(pg);pymupdf.open(stream=x)[0].get_pixmap(dpi=80).save('an_'+o[-6:]+'.png')
        await setz('69412 Eberbach')
        await pg.eval_on_selector('#ed-prp','e=>{const h=[...e.querySelectorAll("summary")].find(x=>x.textContent.startsWith("Anforderungen am Ort"));h.scrollIntoView()}');await pg.wait_for_timeout(300);await pg.screenshot(path='an_panel.png')
    print(e);await b.close()
asyncio.run(main())
