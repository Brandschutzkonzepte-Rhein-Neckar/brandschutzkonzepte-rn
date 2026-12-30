from vh import *
async def main():
  async with async_playwright() as p:
    b,c=await start(p);e=[]
    for n,w,h in(('tab',1024,768),('tabh',820,1180),('mob',390,844)):
      pg=await opn(c,e);await pg.set_viewport_size({'width':w,'height':h});await ed(pg);await neu(pg,id='u'+n);await lade(pg,P+'EG.pdf','.vbg');await pg.wait_for_function("!document.getElementById('vbT').textContent.includes('wird')",timeout=60000);await pg.wait_for_timeout(400);await pg.screenshot(path=f'u_{n}_1.png')
      g=await pg.evaluate("[document.documentElement.scrollWidth>innerWidth+1,(()=>{const d=vbd.getBoundingClientRect(),i=vbI.getBoundingClientRect();return[d.right<=innerWidth+1,i.bottom<=innerHeight+1,i.right<=innerWidth+1]})()]")
      await pg.click('text=laut Plantext');await pg.click('#vbIb');await pg.wait_for_selector('#vcR');await pg.wait_for_timeout(2000);await pg.screenshot(path=f'u_{n}_2.png');print(n,g);await pg.click('#vcX');await pg.wait_for_timeout(300);await pg.close()
    print(e);await b.close()
asyncio.run(main())
