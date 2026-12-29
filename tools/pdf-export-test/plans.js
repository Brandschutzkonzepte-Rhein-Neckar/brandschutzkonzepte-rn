window.mkPlans=()=>{
 const TEST='TECHNISCHER TESTPLAN – ohne fachliche Prüfung und Freigabe, nicht zum Aushang';
 const A0={id:'muster',nr:'TEST-0001',kunde:'Musterobjekt Bürogebäude (Testdaten)',ort:'Musterstadt',typ:'Bürogebäude',floors:['EG','1. OG'],plans:{}};
 if(!A.find(x=>x.id=='muster'))A.push(A0);
 let n=0;const id=()=>'m'+(n++);
 // Gebäude in Metern -> Papier-mm
 const bld=(sc,ox,oy,o={})=>{const k=1000/sc,X=m=>+(ox+m*k).toFixed(3),Y=m=>+(oy+m*k).toFixed(3),P=(x,y)=>[X(x),Y(y)],S=[],add=s=>{S.push({id:id(),...s});return s},sw=Math.max(1.6,300/sc*1.0),iw=Math.max(.8,150/sc);
  const fw=o.fwp,dw=.9*k;
  // Flächen zuerst
  if(fw)add({t:'area',pts:[P(0,0),P(24,0),P(24,14),P(0,14)],fill:FWC.elfenbein[0],op:1});
  add({t:'area',pts:[P(0,6),P(24,6),P(24,8),P(0,8)],fill:fw?FWC.weissgruen[0]:LG,op:fw?1:.85});
  add({t:'area',pts:[P(6,8),P(10,8),P(10,14),P(6,14)],fill:fw?FWC.verkehrsgruen[0]:LG,op:fw?1:.85});
  if(o.melde)add({t:'area',pts:[P(12,0),P(18,0),P(18,6),P(12,6)],fill:SR,op:.18,text:'Meldebereich MG 12'});
  // Außenwände mit Öffnungen
  [[[0,6.4],[0,0],[24,0],[24,14],[8.5,14]],[[7.5,14],[0,14],[0,7.6]]].forEach(L=>add({t:'wall',pts:L.map(q=>P(...q)),sw}));
  // Flurwände mit Türöffnungen
  const seg=(y,gaps)=>{let x0=0;gaps.forEach(([a,b])=>{add({t:'wall',pts:[P(x0,y),P(a,y)],sw:iw});x0=b});add({t:'wall',pts:[P(x0,y),P(24,y)],sw:iw})};
  seg(6,[[2.5,3.4],[8.5,9.4],[14.5,15.4],[20.5,21.4]]);seg(8,[[2.5,3.4],[7.6,8.5],[11.5,12.4],[18.5,19.4]]);
  [6,12,18].forEach(x=>add({t:'wall',pts:[P(x,0),P(x,6)],sw:iw}));
  [[6,true],[10,true],[14,false]].forEach(([x,b])=>add({t:'wall',pts:[P(x,8),P(x,14)],sw:iw,...(b?{bw:true}:{})}));
  // Türen
  [2.5,8.5,14.5,20.5].forEach(x=>add({t:'door',x:X(x),y:Y(6)-dw,w:dw,h:dw}));
  [2.5,11.5,18.5].forEach(x=>add({t:'door',x:X(x),y:Y(8),w:dw,h:dw,r:180}));
  add({t:'door',x:X(7.6),y:Y(8),w:dw,h:dw,r:180,fsa:!!fw});
  add({t:'door',x:X(7.5),y:Y(14),w:k,h:k,r:180});
  add({t:'door',x:X(0)-k,y:Y(6.4)+(1.2*k-k)/2,w:k,h:k,r:270});
  // Fenster
  [3,9,15,21].forEach(x=>add({t:'window',x:X(x-.75),y:Y(0)-.6,w:1.5*k,h:1.2}));
  [3,12,19,22].forEach(x=>add({t:'window',x:X(x-.75),y:Y(14)-.6,w:1.5*k,h:1.2}));
  add({t:'stair',x:X(6.4),y:Y(9),w:3.2*k,h:4*k,r:90});
  // Raumnamen
  const rn=(t,x,y)=>add({t:'text',x:X(x)-15,y:Y(y)-3,w:30,h:6,text:t,fs:Math.min(3,2.4*k/10*4),tc:'#333'});
  rn('Büro 1',3,2.4);rn('Büro 2',9,2.4);rn('Büro 3',15,2.4);rn('Büro 4',21,2.4);rn('Besprechung',3,11.6);rn('WC',12,11.6);rn('Großraumbüro',19,11.6);
  return{S,X,Y,P,k,add}};
 const tag=(x,y,w)=>({id:id(),t:'rect',x,y,w,h:9,fill:'#fff3c4',stroke:'#C8102E',sw:.5,text:TEST,fs:3.2,bold:true,tc:'#C8102E'});
 const meta=(o)=>({nr:'TEST-01',rev:'0',stand:'2026-12-29',ersteller:'Brandschutz Konzepte Rhein-Neckar',notruf:'112',sammel:'Parkplatz West',...o});
 const docs=[];
 // 1 FRP A3 quer, 1:100
 {const b=bld(100,40,62),{add,P,X,Y}=b;
  add({t:'route',kind:'frp',pts:[P(6.4,7),P(.4,7)],lab:true});add({t:'route',kind:'frp',pts:[P(23,7),P(8,7),P(8,13.6)],lab:true});
  add({t:'sign',k:'exitL',x:X(.6),y:Y(6)+.5,w:5,h:5});add({t:'sign',k:'exit',x:X(8.6),y:Y(14)-6.5,w:5,h:5});
  add({t:'sign',k:'ext',x:X(12.3),y:Y(6)+.5,w:5,h:5});add({t:'sign',k:'hfm',x:X(.6),y:Y(8)-5.5,w:5,h:5});add({t:'sign',k:'hfm',x:X(10.3),y:Y(8)-5.5,w:5,h:5});add({t:'sign',k:'aid',x:X(16),y:Y(6)+.6,w:5,h:5});add({t:'sign',k:'ext2',x:X(22.3),y:Y(6)+.6,w:5,h:5});
  add({t:'stand',x:X(17)-2.5,y:Y(7)-2.5,w:5,h:5,fl:true,text:'Sie sind hier',ox:-26,oy:-24});
  add({t:'sign',k:'meet',x:X(-2.3)-3.5,y:Y(3),w:7,h:7});add({t:'text',x:X(-2.3)-12,y:Y(3)+8,w:24,h:5,text:'Sammelstelle',fs:2.6,bold:true,tc:'#237F52'});add({t:'north',x:280,y:48,w:9,h:13});
  b.S.push(tag(40,236,236));
  docs.push({id:'muster_frp_a3',a:'muster',typ:'frp',fmt:'A3',or:'q',name:'TESTPLAN Flucht- und Rettungsplan EG A3',meta:meta({nr:'TEST-P01',mass:'1:100'}),pages:[{id:'p1',name:'Erdgeschoss',f:0,side:'v',shapes:b.S,massstab:100}]})}
 // 2 FRP A4 hoch, 1:150
 {const b=bld(150,30,46),{add,P,X,Y}=b;
  add({t:'route',kind:'frp',pts:[P(6.4,7),P(.4,7)],lab:true});add({t:'route',kind:'frp',pts:[P(23,7),P(8,7),P(8,13.6)],lab:true});
  add({t:'sign',k:'exitL',x:X(.6),y:Y(6)+.4,w:3.6,h:3.6});add({t:'sign',k:'exit',x:X(8.6),y:Y(14)-5,w:4,h:4});
  add({t:'sign',k:'ext',x:X(12.3),y:Y(6)+.4,w:3.6,h:3.6});add({t:'sign',k:'hfm',x:X(.6),y:Y(8)-4,w:3.6,h:3.6});add({t:'sign',k:'aid',x:X(16),y:Y(6)+.4,w:3.6,h:3.6});
  add({t:'stand',x:X(17)-2,y:Y(7)-2,w:4,h:4,fl:true,text:'Sie sind hier',ox:-22,oy:-20});
  add({t:'sign',k:'meet',x:X(-2.3)-2.5,y:Y(3),w:5,h:5});add({t:'text',x:X(-2.3)-9,y:Y(3)+5.5,w:18,h:4,text:'Sammelstelle',fs:2,bold:true,tc:'#237F52'});add({t:'north',x:185,y:34,w:7,h:10});
  b.S.push({...tag(20,146,170),fs:2.6});
  docs.push({id:'muster_frp_a4',a:'muster',typ:'frp',fmt:'A4',or:'h',name:'TESTPLAN Flucht- und Rettungsplan EG A4',meta:meta({nr:'TEST-P02',mass:'1:150'}),pages:[{id:'p1',name:'Erdgeschoss',f:0,side:'v',shapes:b.S,massstab:150}]})}
 // 3 Feuerwehr-Geschossplan A3 quer, 1:100
 {const b=bld(100,45,66,{fwp:true}),{add,P,X,Y,k}=b;
  b.S.unshift({id:id(),t:'area',pts:[P(-2,15.2),P(26,15.2),P(26,19),P(-2,19)],fill:FWC.grau[0],op:1,text:'Musterstraße (Feuerwehrzufahrt)'});
  add({t:'sign',k:'hzug',x:X(7.5)-8,y:Y(14)+2,w:7,h:7});add({t:'sign',k:'fsd',x:X(8.5)+2,y:Y(14)+2,w:6,h:6});
  add({t:'sign',k:'fiz',x:X(6.5),y:Y(13.2)-2,w:6,h:6});add({t:'sign',k:'fbf',x:X(9.5)-6,y:Y(13.2)-2,w:6,h:6});add({t:'sign',k:'rwa',x:X(9.5)-6,y:Y(8.4),w:6,h:6});
  add({t:'sign',k:'trr',x:X(6.5),y:Y(8.4),w:6,h:6});add({t:'sign',k:'strom',x:X(12.3),y:Y(13.3)-6,w:6,h:6});add({t:'sign',k:'wass',x:X(13.6)-6,y:Y(13.3)-6,w:6,h:6});
  add({t:'sign',k:'ext',x:X(12.3),y:Y(6)+.6,w:5,h:5});add({t:'sign',k:'fwzu',x:X(20),y:Y(15.6),w:7,h:7});add({t:'north',x:280,y:40,w:9,h:13});
  b.S.push(tag(45,246,236));
  docs.push({id:'muster_fwp',a:'muster',typ:'fwp',fmt:'A3',or:'q',name:'TESTPLAN Feuerwehr-Geschossplan EG',meta:meta({nr:'TEST-F01',mass:'1:100',adresse:'Musterstraße 1, Musterstadt (Testdaten)',nutzung:'Büro'}),pages:[{id:'p1',name:'Erdgeschoss',f:0,side:'v',shapes:b.S,massstab:100}]})}
 // 4 Feuerwehrlaufkarte A4 quer, Vorder- und Rückseite
 {const v=bld(150,24,52,{melde:true}),{add,P,X,Y}=v;
  add({t:'route',kind:'lk',pts:[P(8,15.4),P(8,7),P(15,7),P(15,3.4)]});add({t:'start',x:X(8)-2.5,y:Y(15.4)-2.5,w:5,h:5,text:'BMZ'});
  [[13.5,1.5],[16.5,1.5],[13.5,4.5],[16.5,4.5]].forEach(([x,y])=>add({t:'sign',k:'det',x:X(x)-2,y:Y(y)-2,w:4,h:4}));add({t:'north',x:160,y:36,w:7,h:10});
  v.S.push({...tag(18,166,140),fs:2.5});
  // Rückseite: Detail Büro 3, 1:50
  const k=1000/50,ox=30,oy=40,X2=m=>+(ox+m*k).toFixed(3),Y2=m=>+(oy+m*k).toFixed(3),P2=(x,y)=>[X2(x),Y2(y)],R=[],ad=s=>R.push({id:id(),...s});
  ad({t:'area',pts:[P2(0,0),P2(6,0),P2(6,6),P2(0,6)],fill:SR,op:.12});
  ad({t:'wall',pts:[P2(2.5,6),P2(0,6),P2(0,0),P2(6,0),P2(6,6),P2(3.4,6)],sw:2});
  ad({t:'door',x:X2(2.5),y:Y2(6)-.9*k,w:.9*k,h:.9*k});[[1.5,2.6],[4.5,2.6],[1.5,4.6],[4.5,4.6]].forEach(([x,y],i)=>{ad({t:'sign',k:'det',x:X2(x)-3,y:Y2(y)-3,w:6,h:6});ad({t:'text',x:X2(x)-6,y:Y2(y)+3.5,w:12,h:5,text:'12/'+(i+1),fs:3})});
  ad({t:'route',kind:'lk',pts:[P2(2.95,6.8),P2(2.95,4.6)]});ad({t:'mob',k:'schreib',x:X2(.5),y:Y2(.4),w:1.6*k,h:1.3*k});ad({t:'mob',k:'schreib',x:X2(3.9),y:Y2(.4),w:1.6*k,h:1.3*k});
  ad({t:'window',x:X2(2.2),y:Y2(0)-1,w:1.6*k,h:2});ad({t:'text',x:X2(0),y:Y2(0)-9,w:6*k,h:6,text:'Büro 3 – Meldergruppe 12, Melder 1 bis 4 (Rauchmelder)',fs:3.2,bold:true});
  R.push({...tag(X2(3.6)+3,178,112),h:7,fs:2.2});
  docs.push({id:'muster_lk',a:'muster',typ:'lk',fmt:'A4',or:'q',name:'TESTPLAN Feuerwehrlaufkarte MG 12',meta:meta({nr:'TEST-L12',mass:'1:150',gruppe:'12',melder:'1–4',melderart:'Rauchmelder',anzahl:'4',lage:'Büro 3',gebaeude:'Bürogebäude (Testdaten)',gefahren:'keine',bmz:'Treppenraum, Eingang Süd',zugang:'Treppenraum EG, Flur, Tür Büro 3',nutzung:'Büro'}),
   pages:[{id:'v',name:'Vorderseite',f:0,side:'v',shapes:v.S,massstab:150},{id:'r',name:'Rückseite',f:0,side:'r',shapes:R,massstab:50}]})}
 // 5 Maßstabsprüfblätter A4 hoch und A3 quer
 const blatt=(fmt,or,ox,oy)=>{const S=[],ad=s=>S.push({id:id(),...s}),txt=(x,y,w,t,fs,o={})=>ad({t:'text',x,y,w,h:fs*1.6,text:t,fs,...o});
  txt(ox,oy-22,170,'Maßstabsprüfblatt '+fmt+' – technischer Test, ohne fachliche Freigabe',4,{bold:true});
  ad({t:'rect',x:ox,y:oy-14,w:170,h:9,fill:'#fff3c4',stroke:'#C8102E',sw:.4,text:'Drucken mit „Tatsächliche Größe“ bzw. 100 % – nicht „An Seite anpassen“. Dann misst jede Referenzlinie 100 mm und das Quadrat 50 × 50 mm.',fs:2.6,tc:'#111'});
  ad({t:'line',pts:[[ox,oy+8],[ox+100,oy+8]],sw:.25,stroke:'#000'});for(let i=0;i<=10;i++)ad({t:'line',pts:[[ox+i*10,oy+8-(i%5?2:4)],[ox+i*10,oy+8]],sw:.18,stroke:'#000'});txt(ox+30,oy-.5,40,'100 mm waagrecht',2.5);
  ad({t:'line',pts:[[ox,oy+20],[ox,oy+120]],sw:.25,stroke:'#000'});for(let i=0;i<=10;i++)ad({t:'line',pts:[[ox,oy+20+i*10],[ox+(i%5?2:4),oy+20+i*10]],sw:.18,stroke:'#000'});txt(ox-4,oy+122,34,'100 mm senkrecht',2.5);
  ad({t:'rect',x:ox+25,y:oy+20,w:50,h:50,fill:'none',stroke:'#000',sw:.25});txt(ox+30,oy+42,40,'50 × 50 mm',3);
  txt(ox+105,oy+14,60,'Linienstärken',3,{bold:true});[.1,.18,.25,.35,.5,.7,1,1.4,2].forEach((w,i)=>{ad({t:'line',pts:[[ox+125,oy+24+i*6],[ox+165,oy+24+i*6]],sw:w,stroke:'#000'});txt(ox+102,oy+22.5+i*6,20,String(w).replace('.',',')+' mm',2.2)});
  txt(ox+20,oy+75,80,'Farben und Transparenz (über schwarzem Balken)',2.8,{bold:true});
  ad({t:'area',pts:[[ox+22,oy+90],[ox+100,oy+90],[ox+100,oy+94],[ox+22,oy+94]],fill:'#000000',op:1});
  [['#00843D',1,'grün 100 %'],['#C8102E',.85,'rot 85 %'],['#2f6fde',.5,'blau 50 %'],['#F9A800',.25,'gelb 25 %']].forEach(([c,op,l],i)=>{const x=ox+25+i*18;ad({t:'area',pts:[[x,oy+81],[x+15,oy+81],[x+15,oy+103],[x,oy+103]],fill:c,op});txt(x-2,oy+104,19,l,2)});
  txt(ox+20,oy+124,130,'Schriftgrößen',3,{bold:true});[1.5,2,2.5,3,3.5,5,7].reduce((y,fs)=>{txt(ox+20,y,130,'Schriftgröße '+String(fs).replace('.',',')+' mm – ÄÖÜ ß ı ć',fs);return y+fs*1.75},oy+130);
  return {id:'pruefblatt_'+fmt.toLowerCase(),a:'muster',typ:'frei',fmt,or,name:'TESTPLAN Massstabspruefblatt '+fmt,meta:meta({nr:'TEST-M'+fmt,mass:'1:1'}),pages:[{id:'p1',name:'Prüfblatt',f:null,side:'v',shapes:S}]}};
 docs.push(blatt('A4','h',22,45),blatt('A3','q',60,60));
 return docs};
