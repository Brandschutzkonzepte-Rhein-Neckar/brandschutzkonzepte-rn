from sh import *
import re
src=open('/tmp/sbt/echt.py').read();MK=re.search(r'MK="""(.*?)"""',src,re.S).group(1).replace("fmt:'A3'","fmt:'A2'");ED="async s=>{hist();eval('(p=>{'+s+'})')(page_());commit();return 1}";R=[]
def ck(n,ok,i=''): R.append(bool(ok));print('OK  ' if ok else 'FEHL',n,('· '+str(i)) if i!='' else '',flush=True)
C="('plaene','formen','plaene2','formen2','symbole')"
def D(): return json.loads(sql(f"select coalesce(jsonb_object_agg(col||'/'||id,data),'{{}}') from docs where col in {C}"))
def voll(d,i): return [sum(len(d[f"formen2/{i}_{q['id']}_{k}"]['s']) for k in range(int(q['bloecke'].split(':')[1]))) for q in d['plaene2/'+i]['pages']]
async def warte(g,i):
  for _ in range(60):
    if await g.r("i=>{const d=PLN.find(x=>x.id==i);return !!d&&d.pages.every(p=>p.shapes&&!p.unv)&&!SAVP.has(i)}",i): return
    await W(.25)
  raise Exception('Zeichnung nicht angekommen '+i)
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path='/usr/bin/google-chrome');mode();sql(f"delete from docs where col in {C}")
    A=await G(b,8796).start();B=await G(b,8796).start()
    # Symbole
    await A.oeffne('');J=open('/tmp/sym/sym.json').read()
    ck('Symbolpaket in echte Datenbank gespeichert',await A.r("async t=>{await symSpeichern(JSON.parse(t));return 1}",J));await W(5)
    d=D();ck('Symbolteile vollständig',sum(k.startswith('symbole/') for k in d)>4,[len(json.dumps(v)) for k,v in d.items()][:3]);ck('Gerät B hat die Symbole ohne Neuladen',await B.r("()=>SYMI.n")==203)
    await A.r("async t=>{await symSpeichern(JSON.parse(t));return 1}",J);await W(5);ck('Ersetzen: alte Teile weg',len({v['p'] for k,v in D().items() if k.startswith('symbole/')})==1);await A.neu();await W(1);ck('Nach neuer Anmeldung noch da',await A.r("()=>SYMI.n")==203)
    # neue Speicherorte
    ck('A2-Zeichnung mit 7.000 Formen speichern',await A.r(MK,['v',7000,100]));d=D();ck('… liegt in plaene2/formen2, Hinweisblatt in plaene',voll(d,'v')[0]==7002 and d['plaene/v'].get('hinweis'));await W(3)
    x=await B.i('v');ck('… Gerät B sieht sie vollständig',x and x['n'][0]==7002 and x['ps']==[100,50] and not x['unv'])
    await A.oeffne('v');await B.oeffne('v');await W(5.5);await A.r(ED,"p.shapes[0].pts[1][0]=222");await W(5);ck('… Änderung von A kommt bei B an',(await B.i('v'))['x'][0][0]==222)
    await asyncio.gather(A.r(ED,"p.shapes=p.shapes.slice(2000)"),B.r(ED,"p.shapes[6900].pts[1][0]=333"));await W(4)
    o=[await g.p.evaluate("document.querySelector('dialog').open") for g in(A,B)];ck('Gleichzeitig: ein Gerät wird gefragt, ein vollständiger Stand',sum(o)==1 and voll(D(),'v')[0] in(5002,7002),(o,voll(D(),'v')))
    if sum(o)==1:
      g=A if o[0] else B;await g.p.click('#kfK');await W(4);d=D();k=[i for i in d if i.startswith('plaene2/') and d[i]['name'].endswith('(Kopie)')];ck('… Kopie behält beide Stände',len(k)==1 and {voll(d,'v')[0],voll(d,k[0][8:])[0]}=={5002,7002})
    for r in range(6):
      i='e%d'%r;await A.r(MK,[i,50,100]);await W(2);await warte(B,i);await A.oeffne(i);await B.oeffne(i);await W(6.5);await warte(A,i);await warte(B,i);assert await B.r('()=>edId')==i and await A.r('()=>edId')==i;mode(lahm=1200)
      await asyncio.gather(A.r(ED,"p.shapes=p.shapes.slice(0,20)"),B.r(ED,"p.shapes=p.shapes.slice(0,30)"));await W(9);mode();await W(5);o=[await g.p.evaluate("document.querySelector('dialog').open") for g in(A,B)];ck(f'Exakt gleichzeitig {r+1}: ein Gerät wird gefragt',sum(o)>=1 and voll(D(),i)[0] in(20,30),(o,voll(D(),i)))
      for g in(A,B): await g.r("()=>{SAVP.clear();dlg.open&&dlg.close();return 1}")
      await W(1)
    await A.r(MK,['h',4000,100]);mode(halb=1);await A.oeffne('h');await A.r(ED,"p.shapes=p.shapes.slice(0,9)");await W(2);ck('Abbruch mitten im Senden: alter Stand vollständig',voll(D(),'h')[0]==4002);mode();await W(17);ck('… wird danach nachgeholt',voll(D(),'h')[0]==9)
    # bisheriger Live-Stand
    O=await G(b,8797).start();d0=D();x=await O.r("()=>PLN.filter(d=>d.id=='v').map(d=>[d.name,d.pages.length])");ck('Noch offenes altes Dashboard: zeigt Hinweisblatt, ändert nichts',D()==d0 and x and 'neue Editorversion' in x[0][0],x)
    await A.r("()=>{delPlan(PLN.find(x=>x.id=='h'));return 1}");await W(2);ck('Löschen räumt beide Orte',not [k for k in D() if k.split('/')[1].split('_')[0]=='h'])
    print(sum(R),'von',len(R),A.err[:3],B.err[:3],O.err[:3]);await b.close()
asyncio.run(main())
