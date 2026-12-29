from sh import *
import re
src=open('/tmp/sbt/echt.py').read();MK=re.search(r'MK="""(.*?)"""',src,re.S).group(1)
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path='/usr/bin/google-chrome');mode();leer();N=await G(b,8796).start();await N.r(MK,['r',4000,100]);d0=db();await N.p.close()
    O=await G(b,8798).start();x=await O.r("async()=>{const d=PLN.find(x=>x.id=='r');return [d.pages.map(p=>(p.shapes||[]).length),d.pages.map(p=>pSc(p,d))]}");print('alter Stand liest (Formen, Maßstab):',x,'| Datenbank beim Laden unverändert',db()==d0)
    await O.r("async()=>{const d=PLN.find(x=>x.id=='r');d.pages[0].shapes=d.pages[0].shapes.slice(0,30);await savePlan(d);await new Promise(r=>setTimeout(r,800));return 1}");await O.p.close();await N.auf();x=await N.i('r');print('danach wieder neuer Stand:',x['n'],x['ps'],'unvollständig' if x['unv'] else 'vollständig');print('speicherbar',await N.r("async()=>savePlan(PLN.find(x=>x.id=='r'))"),N.err,O.err)
    # neue Zeichnung im alten Stand mit Maßstab -> im neuen ungeklärt
    await b.close()
asyncio.run(main())
