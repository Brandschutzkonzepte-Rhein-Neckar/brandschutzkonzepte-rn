from sh import *
import re
T='/home/claude/brandschutzkonzepte-rn/tools/sicherung/';src=open('/tmp/sbt/echt.py').read();MK=re.search(r'MK="""(.*?)"""',src,re.S).group(1);R=[]
def ck(n,ok,i=''): R.append(bool(ok));print('OK  ' if ok else 'FEHL',n,('· '+str(i)) if i!='' else '')
def f(n,pid=None):
  q=open(T+n).read();q=q.replace('HIER-PLAN-ID',pid) if pid else q
  r=subprocess.run(['psql','-h','127.0.0.1','-p','55432','-U','postgres','-v','ON_ERROR_STOP=1','-tA'],input=q,capture_output=True,text=True);return r.returncode,r.stdout.strip(),r.stderr.strip()
async def main():
  sql("drop schema if exists sicherung cascade; delete from storage.objects; insert into storage.objects(bucket_id,name,metadata,updated_at) values('dateien','2026/test-grundriss','{\"size\":\"1234\",\"mimetype\":\"image/png\",\"eTag\":\"\\\"abc\\\"\"}',now())")
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path='/usr/bin/google-chrome');mode();leer();A=await G(b,8796).start();await A.r(MK,['s1',7000,100]);await A.r(MK,['s2',5,50])
    put('plaene','s3',{'typ':'frp','fmt':'A3','or':'q','name':'s3','a':'','meta':{'mass':'1:100'},'pages':[{'id':'p','name':'S','f':None,'side':'v','sc':1,'img':'2026/test-grundriss'}]});put('formen','s3_p_0',{'pl':'s3','pg':'p','k':0,'s':[]})
    d0=db();rechte=sql("select md5(string_agg(x,',' order by x)) from (select grantee||table_schema||table_name||privilege_type x from information_schema.role_table_grants where table_schema in('public','storage')) q")
    c=f('1_sichern.sql');ck('Sicherung läuft durch',c[0]==0,c[2]);n=sql("select zeilen from sicherung.lauf");ck('Anzahl gesicherter Zeilen',int(n)==len(d0),n);ck('Datei-Verzeichnis mit Bezug',sql("select name||groesse||etag||benutzt_von::text from sicherung.dateien")=='2026/test-grundriss1234abc{plaene/s3}')
    ck('Prüfung direkt danach: alles gleich',all(l.split('|')[2:]==['0','0','0'] for l in f('2_pruefen.sql')[1].splitlines()),f('2_pruefen.sql')[1].replace('\n',' '))
    ck('Rechte an public/storage unverändert',rechte==sql("select md5(string_agg(x,',' order by x)) from (select grantee||table_schema||table_name||privilege_type x from information_schema.role_table_grants where table_schema in('public','storage')) q"))
    z=[sql(f"select has_schema_privilege('{r}','sicherung','usage')::text||has_table_privilege('{r}','sicherung.docs','select')::text") for r in('anon','authenticated','service_role')];ck('anon, authenticated und service_role ohne Zugriff',z==['falsefalse']*3)
    a=await A.r("async()=>{const o=[];for(const s of['sicherung','public']){const t=JSON.parse(Object.entries(localStorage).find(([k])=>/auth-token/.test(k))[1]).access_token;const r=await fetch('http://localhost:54321/rest/v1/docs?select=id&limit=1',{headers:{apikey:t,Authorization:'Bearer '+t,'Accept-Profile':s}});o.push(r.status)}return o}");ck('Öffentliche API: Schema sicherung abgelehnt, public geht',a[0] in(406,403,404) and a[1]==200,a)
    # Schaden und Wiederherstellung
    await A.r("async()=>{const d=PLN.find(x=>x.id=='s1');d.pages[0].shapes=d.pages[0].shapes.slice(0,9);setSc(d.pages[0],20);return await savePlan(d)}");sql("delete from docs where col='formen' and id='s1_p_1'");await A.p.close();k=db();c=f('3_wiederherstellen.sql','s1');d=db();ck('Zeichnung s1 zurückgeholt, bitgenau; andere unberührt',c[0]==0 and d==d0 and k!=d0,c[2])
    await A.auf();x=await A.i('s1');ck('Im Dashboard: 7002 Formen, 1:100 / 1:50, speicherbar',x['n'][0]==7002 and x['ps']==[100,50] and not x['unv'] and await A.r("async()=>savePlan(PLN.find(x=>x.id=='s1'))"))
    ck('Zustand vor der Wiederherstellung ebenfalls gesichert',sql("select count(*)>0 from sicherung.lauf where anlass='vor Wiederherstellung s1'")=='t')
    sql("delete from docs where col in('plaene','formen') and (id='s2' or id like 's2\\_%')");c=f('3_wiederherstellen.sql','s2');d=db();ck('Gelöschte Zeichnung zurückgeholt',c[0]==0 and all(d[q]==d0[q] for q in d0 if '/s2' in q));ck('Unbekannte Kennung: Abbruch ohne Änderung',f('3_wiederherstellen.sql','gibtsnicht')[0]!=0 and db()==d)
    # alter Programmstand liest / schreibt neues Format
    await b.close()
  print(sum(R),'von',len(R),A.err[:3])
asyncio.run(main())
