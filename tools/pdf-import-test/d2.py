from vh import *
async def main():
  async with async_playwright() as p:
    b,c=await start(p);e=[]
    for f,s in(('EG',0),('13OG',0),('UG',0),('FW',0),('FW',9),('RW',0),('RW',16),('BP',0),('BP2426',0),('SYN',0),('SCAN',1)):
     for cut in(None,(.12,.1,.7,.62)):
      pg=await opn(c,e);await ed(pg);await neu(pg,id='z'+f+str(s)+str(bool(cut)))
      await lade(pg,P+f+'.pdf','.vbb')
      if await pg.query_selector('[data-ps]'): await pg.click('[data-ps="%d"]'%s)
      await pg.wait_for_selector('.vbg',timeout=60000);await pg.wait_for_function("!document.getElementById('vbT').textContent.includes('wird')",timeout=60000);await pg.check('[name=z][value=neu]');await pg.fill('#vbE','100')
      if await pg.is_checked('#vbRa'): await pg.uncheck('#vbRa')
      await pg.wait_for_timeout(100);await pg.click('#vbI');await pg.wait_for_function("!document.getElementById('vbd').open",timeout=30000)
      if cut: await run(pg,"c=>{const v=page_().vb,[w,h]=[v.B.w,v.B.h];v.cut=[c[0]*w,c[1]*h,c[2]*w,c[3]*h];v.x=v.cut[0];v.y=v.cut[1];commit();return 1}",list(cut))
      r=await run(pg,"async()=>{const p=page_(),d=doc_(),[W,H]=paper(d),t=performance.now(),E=await vbEnd(p.vb,await deckMaske(pageSVG(d,p,null,'vb'),W,H));return[E.grund,E.weg,E.abw,Math.round(performance.now()-t)+'ms',E.bytes.length]}");print(f,s,'Ausschnitt' if cut else 'ganz',r,flush=True)
      x=await ex(pg);n=f'end_{f}_{s}_{int(bool(cut))}.pdf'
      if x: open(n,'wb').write(x)
      else: print('   ',(await pg.inner_text('#dlg'))[:200].replace('\n',' '))
      await pg.close()
    print(e[:3]);await b.close()
asyncio.run(main())
