from vh import *
async def main():
  async with async_playwright() as p:
    b,c=await start(p);e=[];pg=await opn(c,e);await ed(pg);await neu(pg,typ='frp',id='g',fmt='A3')
    await lade(pg,'/tmp/kv/2015-08 RW-Pläne.pdf','[data-ps]');await pg.click('#vbd [data-ps="7"]');await pg.wait_for_selector('#agI',timeout=60000)
    for _ in range(120):
      await pg.wait_for_timeout(500)
      if await pg.is_enabled('#agI'):break
      if 'bestätigen' in await pg.inner_text('#agI'): await pg.fill('#agX','200')
    print(await pg.inner_text('#agI'));await pg.click('#agI');await pg.wait_for_function("!document.querySelector('#vbd')?.open",timeout=60000);await pg.wait_for_timeout(1500)
    S="()=>{const p=page_();return[p.gesch,p.geschq,geschTx(p),pageSVG(doc_(),p).includes('1. Obergeschoss')]}"
    print('Import',await run(pg,S));await pg.screenshot(path='ge.png')
    await run(pg,"()=>{const p=page_();delete p.gesch;delete p.geschq;commit()}");await pg.click('[data-act=geschles]');await pg.wait_for_timeout(6000);print('Knopf',await run(pg,S))
    await pg.fill('[data-pp=gesch]','2. OG Nord');await pg.keyboard.press('Tab');await pg.wait_for_timeout(1500);print('Hand',await run(pg,"()=>{const p=page_();return[p.gesch,p.geschq,pageSVG(doc_(),p).includes('2. OG Nord')]}"))
    await pg.click('[data-tab=layout]');print('Layout',await pg.input_value('[data-ps=sf] [data-pp=gesch]'));await pg.wait_for_timeout(1500);await pg.reload();await pg.wait_for_timeout(1500);print('neu geladen',await run(pg,"()=>PLN.map(d=>d.pages.map(p=>p.gesch))"));print(e);await b.close()
asyncio.run(main())
