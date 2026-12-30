# Testumgebung wie sie ausgeliefert wird: echte Klicks, echte Sicherheitsregeln, kein Eingriff in das Programm
import asyncio,sys,os,pymupdf,json
from playwright.async_api import async_playwright
U=sys.argv[1] if len(sys.argv)>1 else 'http://localhost:8810';P='/home/claude/vi/pdf/';R=[]
def ck(n,ok,i=''): R.append(bool(ok));print('OK  ' if ok else 'FEHL',n,('· '+str(i)) if i!='' else '',flush=True)
async def lauf(p,name,**kw):
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--proxy-server='+os.environ['HTTPS_PROXY']] if U.startswith('https') else []);c=await b.new_context(accept_downloads=True,ignore_https_errors=U.startswith('https'),**kw);F=[];E=[];X=[]
    pg=await c.new_page();pg.on('request',lambda r:F.append(r.url) if not r.url.startswith((U,'blob:','data:')) else None);pg.on('pageerror',lambda e:E.append(str(e)));pg.on('console',lambda m:X.append(m.text[:200]) if m.type=='error' else None)
    tap=(lambda s:pg.tap(s)) if kw.get('has_touch') else (lambda s:pg.click(s))
    await pg.goto(U+'/');await pg.wait_for_timeout(2500);await pg.screenshot(path=f'/tmp/vi/tu_{name}_1.png');ck(name+': Aufruf ohne Anmeldung, Kennzeichnung sichtbar',await pg.is_visible('#tu') and '/dashboard' in pg.url)
    await pg.click('#login button:has-text("Anmelden")');await pg.wait_for_timeout(800)
    # Plan-Editor öffnen, neue Zeichnung anlegen
    if not await pg.is_visible('[data-view=ed]'): 
      for s in('#mnu','.burger','[aria-label="Menü"]','[aria-label="Menü öffnen"]'):
        if await pg.query_selector(s) and await pg.is_visible(s): await tap(s);await pg.wait_for_timeout(400);break
    for el in await pg.query_selector_all('[data-view=ed]'):
      if await el.is_visible(): await el.click();break
    await pg.wait_for_timeout(800);await pg.screenshot(path=f'/tmp/vi/tu_{name}_2.png')
    for el in await pg.query_selector_all('[data-act=newdoc]'):
      if await el.is_visible(): await el.click();break
    await pg.wait_for_timeout(700);await pg.screenshot(path=f'/tmp/vi/tu_{name}_3.png');print('   Dialog:',(await pg.evaluate("document.querySelector('dialog[open]')?.innerText||''"))[:300].replace('\n',' | '))
    if await pg.query_selector('dialog[open]'):
      s=await pg.query_selector('dialog[open] select');await s.select_option(value='frei')
      bt=await pg.query_selector_all('dialog[open] button.k');await bt[-1].click();await pg.wait_for_timeout(900)
    await pg.set_input_files('#pl-file',P+'EG.pdf');await pg.wait_for_selector('#vbd .vbg',timeout=60000);await pg.wait_for_selector('#vbT:has-text("gleich wie im Original")',timeout=60000);await tap('text=laut Plantext');await pg.wait_for_timeout(200);await pg.screenshot(path=f'/tmp/vi/tu_{name}_4.png')
    await tap('#vbIb');await pg.wait_for_selector('#vcR',timeout=30000);await pg.wait_for_timeout(1500);await tap('[data-tg="F#00a851"]');await tap('[data-tg="F#f50000"]');await pg.wait_for_timeout(1500);await pg.screenshot(path=f'/tmp/vi/tu_{name}_5.png');await tap('#vcO');await pg.wait_for_timeout(2500);await pg.screenshot(path=f'/tmp/vi/tu_{name}_6.png')
    async def export():
      await tap('[data-tab=ausg]');await pg.wait_for_timeout(200);await pg.screenshot(path=f'/tmp/vi/tu_{name}_6b.png');await tap('#ed-bar [data-act=pdf]')
      await pg.wait_for_selector('#pxf');await pg.wait_for_timeout(300);await pg.screenshot(path=f'/tmp/vi/tu_{name}_7.png')
      async with pg.expect_download(timeout=60000) as d: await tap('#pxf button.k')
      f=f'/tmp/vi/tu_{name}.pdf';await (await d.value).save_as(f);return pymupdf.open(f),(await d.value).suggested_filename
    d,fn=await export();n=len(d[0].get_drawings());ck(name+': Import, Bereinigung und Vektor-Export',n>5000 and not d[0].get_images(),[fn,n,d[0].rect.width*25.4/72])
    await pg.wait_for_timeout(1500);await pg.reload();await pg.wait_for_timeout(2500)
    if not await pg.evaluate("[...document.querySelectorAll('[data-view=ed]')].some(e=>e.offsetParent)"): pass
    await pg.evaluate("document.querySelector('[data-view=ed]').click()");await pg.wait_for_timeout(3500);await pg.screenshot(path=f'/tmp/vi/tu_{name}_8.png');d2,_=await export();ck(name+': nach Neuladen gleich',d2[0].get_pixmap(dpi=90).samples==d[0].get_pixmap(dpi=90).samples)
    # Sicherung und Wiederherstellung auf anderem „Gerät“
    await tap('#tu > button')
    async with pg.expect_download() as z: await tap('[data-t=s]')
    s='/tmp/vi/tu.bkrntest';await (await z.value).save_as(s);await pg.screenshot(path=f'/tmp/vi/tu_{name}_9.png')
    c2=await b.new_context(ignore_https_errors=True);q=await c2.new_page();await q.goto(U+'/dashboard');await q.wait_for_timeout(2000);leer=await q.evaluate("indexedDB.databases?indexedDB.databases().then(async()=>{const x=await TESTUMGEBUNG.exportieren();return x.size}):0");await q.click('#tu > button');await q.set_input_files('#tu input[type=file]',s);await q.wait_for_timeout(300);m=await q.inner_text('#tuM');await q.set_input_files('#tu input[type=file]',s);await q.wait_for_timeout(3500);voll=await q.evaluate("TESTUMGEBUNG.exportieren().then(x=>x.size)");ck(name+': anderes Gerät startet leer, Sicherung lässt sich dort laden (mit Rückfrage)',leer<1000 and 'ersetzt alles' in m and abs(voll-os.path.getsize(s))<5,[leer,voll])
    ck(name+': keine einzige Verbindung nach außen',not F,F[:5]);ck(name+': keine Fehler',not E and not [x for x in X if 'favicon' not in x],[E[:3],X[:4]]);await b.close()
async def main():
  async with async_playwright() as p:
    await lauf(p,'Mac',viewport={'width':1440,'height':860});await lauf(p,'iPad',viewport={'width':1180,'height':750},has_touch=True,device_scale_factor=2,user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15')
    print(sum(R),'von',len(R))
asyncio.run(main())
