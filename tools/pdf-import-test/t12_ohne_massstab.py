# Kompletter Import über die Oberfläche: ohne Maßstab -> Vorschau -> bestätigen/messen -> übernehmen -> neu laden -> Export
from vh import *;import pymupdf
async def main():
  async with async_playwright() as p:
    b,c=await start(p);e=[];pg=await opn(c,e);await ed(pg)
    for f,s,art in(('FW',8,'best'),('RW',5,'mess')):
      i='kv'+f;await neu(pg,typ='frp',id=i,fmt='A3');await pg.set_input_files('#pl-file',f'/tmp/kv/2015-08 {f}-Pläne.pdf');await pg.wait_for_selector(f'[data-ps="{s-1}"]',timeout=60000);await pg.click(f'[data-ps="{s-1}"]');await pg.wait_for_selector('#agE .vbi',timeout=60000)
      print(f,s,'gesperrt',await pg.is_disabled('#agI'))
      if art=='best':await pg.click('text=gemessen an der Angabe')
      else:
        r=await (await pg.query_selector('#vbS')).bounding_box();x,y=r['x'],r['y']
        await pg.mouse.click(x+r['width']*.42,y+r['height']*.3);await pg.mouse.click(x+r['width']*.42,y+r['height']*.7);await pg.fill('#agL','40');print(await pg.inner_text('#agZt'),await pg.inner_text('#agMt'))
      await pg.wait_for_timeout(9000);print((await pg.inner_text('#agE'))[:170].replace('\n',' '),'|',await pg.inner_text('#agW'),'|',await pg.inner_text('#agI'));await pg.screenshot(path=f'k_{f}_v.png')
      if art=='best':
        await pg.fill('#agX','50');await pg.wait_for_timeout(600);print('  falsche Angabe:',await pg.inner_text('#agW'));await pg.click('text=gemessen an der Angabe');await pg.wait_for_timeout(500)
      await pg.click('#agI');await pg.wait_for_function("!document.getElementById('vbd').open",timeout=30000);await pg.wait_for_timeout(1500);await pg.screenshot(path=f'k_{f}.png')
      v=await run(pg,"()=>{const p=page_(),n={};p.shapes.forEach(s=>{const k=s.nm||s.t;n[k]=(n[k]||0)+1});return{n,sc:pSc(p),pr:prL(p).length}}");a=await run(pg,"()=>JSON.stringify(page_().shapes)");print('  ',v)
      x=await ex(pg);open(f'k_{f}.pdf','wb').write(x);g=pymupdf.open(stream=x);print('   Bilder',len(g[0].get_images()));g[0].get_pixmap(dpi=110).save(f'k_{f}_pdf.png')
      await pg.wait_for_timeout(1200);await pg.close();pg=await opn(c,e);await ed(pg);await run(pg,"i=>{edA='';edId=i;edPi=0;edRender(true);return 1}",i);await pg.wait_for_timeout(500);print('   gespeichert',a==await run(pg,"()=>JSON.stringify(page_().shapes)"))
    print(e);await b.close()
asyncio.run(main())
