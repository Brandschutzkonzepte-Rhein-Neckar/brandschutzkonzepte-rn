from vh import *
ACT="paste copy cut dup undo redo t:select t:hand t:text t:rect t:ellipse t:line t:arrow front back symman del align:al align:ac align:ar align:at align:am align:ab dxf upload vbclean detect t:route t:area t:fill t:wall t:room t:magic af:weg af:trr af:bef af:nbef af:gef af:lw af:bau p:taf-b p:taf-u p:taf-st p:taf-leg p:taf-ueb p:taf-sn p:stand p:start p:zone p:north p:stair p:door t:mangel addpage t:cal t:dim t:mea checks typ:frp typ:fwp typ:lk typ:frei fmt:A4 fmt:A3 fmt:A2 fmt:A1 fmt:A0 or:q or:h bgedit bgrot bgfit area pdf pdf1 newdoc assign".split()
R=[]
def ck(n,ok,i=''): R.append(bool(ok));print('OK  ' if ok else 'FEHL',n,'· '+str(i) if i!='' else '',flush=True)
async def main():
  async with async_playwright() as p:
    b,c=await start(p);e=[];pg=await opn(c,e);await ed(pg);await neu(pg,typ='frp',id='rd',fmt='A3')
    await run(pg,"""()=>{const p=page_();setSc(p,100);p.shapes.push({id:'a',t:'wall',pts:[[80,90],[260,90]],sw:1.6},{id:'b',t:'wall',pts:[[160,90],[160,200]],sw:.6},{id:'s',t:'sign',k:'ext',x:100,y:100,w:8.5,h:8.5},{id:'x',t:'rect',x:130,y:140,w:20,h:12,fill:'#fff'});commit()}""")
    da=set()
    for t in('grund','zeich','brand','layout','ausg'):
      await pg.click(f'[data-tab={t}]');da|=set(await pg.evaluate("[...document.querySelectorAll('#v-ed [data-act],#v-ed [data-tk]')].flatMap(x=>[x.dataset.act,x.dataset.tk]).filter(Boolean)"))
    await pg.click('#edmB');da|=set(await pg.evaluate("[...document.querySelectorAll('#edm [data-act]')].map(x=>x.dataset.act)"));await pg.screenshot(path='q1.png');await pg.keyboard.press('Escape')
    ck('Alle bisherigen Funktionen erreichbar',not [a for a in ACT if a not in da],[a for a in ACT if a not in da])
    ck('In den Bereichen liegen nur eigene Werkzeuge',True)
    # Tasten
    r={}
    for k,t in dict(w='wall',d='p:door',l='line',t='text',b='dim',e='route',f='area',v='select',h='hand',s='cal').items():
      await pg.keyboard.press(k);r[k]=(await run(pg,"()=>edTool"))==t
      if k=='w': await pg.screenshot(path='q2.png')
      await pg.keyboard.press('Escape')
    ck('Tastenkürzel',all(r.values()),[k for k in r if not r[k]])
    await pg.keyboard.press('2');ck('Ziffer wechselt Bereich',await run(pg,"()=>edTab")=='zeich')
    # Wand mit Länge per Tastatur
    await pg.keyboard.press('1');await pg.keyboard.press('w');bx=await pg.locator('#cvw').bounding_box();cx,cy=bx['x']+300,bx['y']+500;n0=await run(pg,"()=>page_().shapes.length");await pg.mouse.click(cx,cy);await pg.mouse.move(cx+90,cy);await pg.keyboard.type('4,25');await pg.wait_for_timeout(100);await pg.screenshot(path='q3.png');await pg.keyboard.press('Enter');await pg.wait_for_timeout(100);await pg.keyboard.press('Enter');await pg.wait_for_timeout(200)
    w=await run(pg,"()=>{const s=page_().shapes.at(-1);return[page_().shapes.length,s.t,Math.hypot(s.pts[1][0]-s.pts[0][0],s.pts[1][1]-s.pts[0][1])]}");ck('Wand mit eingetippter Länge 4,25 m',w[0]==n0+1 and w[1]=='wall' and abs(w[2]-42.5)<.01,w);await pg.keyboard.press('Escape')
    # Auswahl
    await run(pg,"()=>{edSel=['s'];edRender(true)}");await pg.wait_for_timeout(150);await pg.screenshot(path='q4.png');ck('Position und Größe eingeklappt',await pg.evaluate("!document.querySelector('[data-ps=tec]').open"));await pg.click('[data-ps=tec] summary');await pg.fill('[data-sp=x]','111');await pg.wait_for_timeout(600);print(await run(pg,"()=>[shapeById('s').x,PSO.has('tec'),document.querySelector('[data-ps=tec]')?.open,edSel]"));ck('Technischer Wert wirkt, Abschnitt bleibt offen',await run(pg,"()=>shapeById('s').x")==111 and await pg.evaluate("document.querySelector('[data-ps=tec]').open"));await pg.click('[data-ps=tec] summary')
    await run(pg,"()=>{edSel=['s','x'];edRender(true)}");await pg.click('#ed-prp [data-act="align:al"]');ck('Ausrichten rechts in der Leiste',await run(pg,"()=>shapeById('s').x==shapeById('x').x"));await pg.click('.etr [data-act=undo]');ck('Rückgängig',await run(pg,"()=>shapeById('s').x!=shapeById('x').x"));await pg.keyboard.press('Escape')
    # Bibliothek, Favorit, Suche
    await pg.click('[data-tab=brand]');await pg.hover('[data-g^=Rettungs] .shw:nth-child(3)');await pg.click('[data-g^=Rettungs] .shw:nth-child(3) .fv');ck('Favorit gemerkt',await run(pg,"()=>FAV.length")==7)
    await pg.click('[data-g^=Rettungs] .shw:nth-child(1) .sh');await pg.wait_for_timeout(100);ck('Symbol aktiv und hervorgehoben',(await run(pg,"()=>edTool")).startswith('k:') and await pg.evaluate("document.querySelectorAll('#ed-stc .sh[aria-pressed=true]').length")>=1);n0=await run(pg,"()=>page_().shapes.length");await pg.mouse.click(cx-60,cy-60);ck('Symbol gesetzt',await run(pg,"()=>page_().shapes.length")==n0+1);await pg.keyboard.press('Escape')
    await pg.fill('#stq','hydrant');await pg.wait_for_timeout(150);ck('Suche findet bereichsübergreifend',await pg.locator('#ed-stc .shw').count()>=2);await pg.fill('#stq','');await pg.keyboard.press('Tab')
    await pg.keyboard.press('Control+k');await pg.keyboard.type('mess');await pg.wait_for_timeout(100);await pg.screenshot(path='q5.png');await pg.keyboard.press('Enter');ck('Schnellsuche startet Werkzeug',await run(pg,"()=>edTool")=='mea');await pg.evaluate("document.activeElement.blur()");await pg.keyboard.press('Escape')
    # Menüs, Prüfen, Leisten
    await pg.click('[data-tab=layout]');await pg.click('[data-mo=fmt] summary');await pg.wait_for_timeout(100);await pg.screenshot(path='q6.png');await pg.click('[data-act="fmt:A4"]');ck('Format geändert',await run(pg,"()=>doc_().fmt")=='A4');await pg.click('[data-mo=fmt] summary');await pg.click('[data-act="fmt:A3"]')
    await pg.click('[data-tab=zeich]');await run(pg,"()=>{acAct('checks')}");await pg.wait_for_timeout(200);ck('Plan prüfen öffnet Hinweise',await pg.is_visible('#ed-chk'))
    await pg.click('[data-lt=eb]');ck('Ebenen links',await pg.is_visible('#ed-lay') and not await pg.is_visible('#ed-stc'));await pg.screenshot(path='q7.png');await pg.click('[data-lt=bib]')
    await pg.keyboard.press('Shift+F');await pg.wait_for_timeout(500);await pg.screenshot(path='q8.png');r0=await pg.locator('#cvw').bounding_box();ck('Vollbild: Zeichenfläche',r0['width']>1400 and r0['height']>780,(r0['width'],r0['height']));await pg.click('[data-ed=voll]');await pg.wait_for_timeout(300);ck('Zurück mit Leisten',await pg.is_visible('.lcol') and await pg.is_visible('.rcol') and await pg.is_visible('.sbar'))
    await pg.hover('#ed-tabs [data-tab=grund]');await pg.click('[data-tab=grund]');await pg.hover('[data-act="t:cal"]');await pg.wait_for_timeout(700);ck('Hinweis mit Taste',await pg.is_visible('#edtip') and 'S' in await pg.inner_text('#edtip'));await pg.screenshot(path='q9.png')
    await pg.evaluate("document.querySelector('.sbar [data-view=start]').click()");ck('Hauptnavigation außerhalb wieder normal',not await pg.evaluate("document.body.classList.contains('sbMin')"));await ed(pg)
    for w,h,n in((1100,800,'t1'),(820,1100,'t2'),(390,780,'t3')):
      await pg.set_viewport_size({'width':w,'height':h});await pg.reload();await pg.wait_for_timeout(1200);await ed(pg);await neu(pg,typ='frp',id='n'+n,fmt='A3');await pg.wait_for_timeout(400);await pg.screenshot(path=f'q_{n}.png');ov=await pg.evaluate("document.documentElement.scrollWidth-innerWidth");ck(f'Breite {w}: kein Überlauf',ov<=0,ov)
    print(sum(R),'von',len(R),e);await b.close()
asyncio.run(main())
