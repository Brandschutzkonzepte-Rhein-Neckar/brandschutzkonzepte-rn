# Abnahme-Ablauf je Maßstab: anlegen, Maßstab über das Eingabefeld, 10-m-Strecke, 100-m²-Fläche, speichern, Fenster schließen, neu öffnen, vergleichen, PDF
import pymupdf
from mh import *
SC=[float(x) if '.' in x else int(x) for x in os.environ.get('SC','1,20,50,100,150,200,500,75,37.5,33').split(',')]
NEW="""async N=>{const real=N<20?.1:N<100?2:10,k=1000/N,L=real*k,S=[{id:'l1',t:'line',pts:[[30,60],[30+L,60]],sw:.25,stroke:'#000'},{id:'d1',t:'dim',pts:[[30,60],[30+L,60]]},{id:'r1',t:'route',kind:'frp',pts:[[30,75],[30+L,75]],lab:true},{id:'a1',t:'area',pts:[[30,90],[30+L,90],[30+L,90+L],[30,90+L]],lab:true}];
 const d={id:'S'+N,a:'',typ:'frei',fmt:'A3',or:'q',name:'Massstab '+N,meta:{nr:'T',rev:'0',stand:'2026-12-30',mass:''},pages:[{id:'p1',name:'S1',f:null,side:'v',shapes:S}]};
 PLN.push(d);view='ed';edId=d.id;edPi=0;edSel=[];edRender(true);
 const i=document.querySelector('[data-psc]');i.value=String(N);i.dispatchEvent(new Event('change',{bubbles:true}));await new Promise(r=>setTimeout(r,900));return 1}"""
VAL="""async id=>{const d=PLN.find(x=>x.id==id);view='ed';edId=id;edPi=0;const p=d.pages[0],svg=pageSVG(d,p),T=[...svg.matchAll(/<text[^>]*>([^<]*)</g)].map(m=>m[1]).filter(t=>/^\\d+,\\d\\d( m| m²)?$/.test(t));
 return{sc:pSc(p,d),T,geo:JSON.stringify(p.shapes),L:pLen(p.shapes[0].pts)}}"""
EXP="""async m=>{window.__dl=[];if(exportEd.length==1||String(exportEd).includes('exportEd(o)'))await exportEd({mode:m,all:true,bg:false});else await exportEd(true);return __dl[0]?.b64||null}"""
async def main():
  out=[];errs=[]
  async with async_playwright() as p:
    b,c=await ctx(p);pg=await opn(c,errs)
    for N in SC: await run(pg,NEW,N)
    v0={N:await run(pg,VAL,f'S{N}'.replace('.0','')) for N in SC};await pg.close()
    pg=await opn(c,errs)
    for N in SC:
      v=await run(pg,VAL,f'S{N}');r={'N':N,'vor':v0[N]['sc'],'nach':v['sc'],'text_vor':v0[N]['T'],'text_nach':v['T'],'geo':v['geo']==v0[N]['geo'],'mm':v['L']}
      for m in ('vec','ras'):
        x=await run(pg,EXP,m)
        if x:
          f=f"/tmp/ms/S{N}_{m}.pdf";open(f,'wb').write(base64.b64decode(x.split(',')[1]));P=pymupdf.open(f)[0]
          if m=='vec':
            W=[abs(i[2].x-i[1].x)/72*25.4 for q in P.get_drawings() for i in q['items'] if i[0]=='l' and abs(i[1].y-60*72/25.4)<.02 and abs(i[2].y-i[1].y)<.01];r['pdf_mm']=round(max(W),3) if W else None
          r[m]=True
      v2=await run(pg,VAL,f'S{N}');r['nach_export']=v2['sc']==v['sc'] and v2['geo']==v['geo'];out.append(r)
    await b.close()
  ok=0
  for r in out:
    g=r['vor']==r['N']==r['nach'] and r['text_vor']==r['text_nach'] and r['geo'] and r['nach_export'];ok+=g
    print('OK  ' if g else 'FEHL',f"1:{r['N']}",'vor',r['vor'],'nach',r['nach'],'|',r['text_vor'],'→',r['text_nach'],'| Strecke',round(r['mm'],3),'mm, im PDF',r.get('pdf_mm'),'| Vektor',r.get('vec',False),'Raster',r.get('ras',False))
  print(ok,'von',len(out),'| JS-Fehler:',errs[:3])
asyncio.run(main())
