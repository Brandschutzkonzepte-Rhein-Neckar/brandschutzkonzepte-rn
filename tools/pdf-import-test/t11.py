# Pläne verschiedener Büros im Editor: übernehmen, speichern, exportieren
from vh import *;import pymupdf,sys
Q='/tmp/alle/'
async def main():
  async with async_playwright() as p:
    b,c=await start(p);e=[];pg=await opn(c,e);await ed(pg)
    for f,s,m,box in (('RW',16,300,0),('P25a',1,0,(60,60,500,370)),('THA',1,0,(55,10,335,245)),('BP',1,0,0)):
      i=f'{f}_{s}';await neu(pg,typ='frp',id=i,fmt='A3');await pg.set_input_files('#pl-file',Q+f+'.pdf')
      if f in('RW','FW','SAM'):await pg.wait_for_selector(f'[data-ps="{s-1}"]',timeout=60000);await pg.click(f'[data-ps="{s-1}"]')
      await pg.wait_for_selector('#agF',timeout=60000)
      if box:
        await pg.wait_for_function("document.querySelector('#agE .vbi')||document.querySelector('#agE .warn2')",timeout=90000) if 0 else None;await pg.click('#agB');B=(1189,841) if f=='P25a' else (841,594);bx=await (await pg.query_selector('.vbcv')).bounding_box();k=min((bx['width']-24)/B[0],(bx['height']-24)/B[1]);X=lambda x,y:(bx['x']+(bx['width']-B[0]*k)/2+x*k,bx['y']+(bx['height']-B[1]*k)/2+y*k);await pg.mouse.move(*X(*box[:2]));await pg.mouse.down();await pg.mouse.move(*X(*box[2:]),steps=5);await pg.mouse.up()
      if m:await pg.fill('#agX',str(m))
      else:
        await pg.wait_for_timeout(300);z=await pg.query_selector_all('#agF [name=m][value^=t]');print(i,'Maßstäbe im Text',len(z));await z[0].click()
      await pg.wait_for_function("document.querySelector('#agE .vbi')||document.querySelector('#agE .warn2')",timeout=90000);await pg.wait_for_timeout(300);t=(await pg.inner_text('#agE')).split('\n')[0];k=await pg.inner_text('#agI')
      if await pg.is_disabled('#agI'):print(i,'GESPERRT',t,await pg.inner_text('#agW'));await pg.click('[data-vx]');continue
      await pg.click('#agI');await pg.wait_for_function("!document.getElementById('vbd').open",timeout=30000);await pg.wait_for_timeout(1200)
      v=await run(pg,"()=>{const p=page_(),n={},ar=area_(doc_(),p);let o=0;p.shapes.forEach(s=>{n[s.t]=(n[s.t]||0)+1;(s.pts||[]).forEach(q=>{if(!isFinite(q[0]+q[1])||q[0]<ar.x-.3||q[0]>ar.x+ar.w+.3||q[1]<ar.y-.3||q[1]>ar.y+ar.h+.3)o++})});return{n,aussen:o,pr:prL(p).length,kb:Math.round(JSON.stringify(p).length/1024)}}");x=await ex(pg);open(f'f_{i}.pdf','wb').write(x);g=pymupdf.open(stream=x);print(i,t,'|',k,'|',v,'Bilder',len(g[0].get_images()),'kB',len(x)//1024,flush=True)
    print('Fehler',e);await b.close()
asyncio.run(main())
