window.mkTest=(fmt,or,opt={})=>{
 const S=[];let n=0;const id=()=>'t'+(n++);const add=o=>{S.push({id:id(),...o});return o};
 // Wände, eine Brandwand-Klasse
 add({t:'wall',pts:[[30,40],[200,40],[200,150],[30,150],[30,40]],sw:1.6});
 add({t:'wall',pts:[[115,40],[115,150]],sw:1.2,kl:'fb'});
 add({t:'door',x:60,y:141,w:9,h:9});add({t:'door',x:130,y:40,w:9,h:9,r:90,fsa:true});add({t:'door',x:160,y:141,w:9,h:9,fx:true});
 add({t:'window',x:70,y:39,w:14,h:2});add({t:'window',x:199,y:80,w:14,h:2,r:90});
 add({t:'stair',x:150,y:60,w:30,h:14});add({t:'stair',x:150,y:90,w:30,h:14,r:180});
 add({t:'cad',x:210,y:40,w:50,h:30,vw:5000,vh:3000,kind:'wall',path:'M0 0H5000V3000H0ZM2500 0V3000M0 1500H5000'});
 add({t:'area',pts:[[32,42],[113,42],[113,148],[32,148]],fill:'#9fd59a',op:.5,text:'Büro 1',lab:true});
 add({t:'route',kind:'frp',pts:[[45,120],[100,120],[100,155],[100,170]],lab:true});
 add({t:'line',pts:[[30,200],[130,200]],sw:.25});add({t:'line',pts:[[30,205],[130,205]],sw:.5});add({t:'line',pts:[[30,210],[130,210]],sw:1});
 add({t:'arrow',pts:[[140,200],[180,215]],sw:.6,dash:true,stroke:'#2f6fde'});
 add({t:'dim',pts:[[30,225],[130,225]]});
 add({t:'rect',x:140,y:160,w:45,h:18,fill:'#fff3c4',stroke:'#d97a00',sw:.5,text:'Mehrzeiliger Text mit Umbruch über zwei Zeilen',fs:3});
 add({t:'ellipse',x:190,y:160,w:30,h:18,fill:'none',stroke:'#111',text:'Ellipse'});
 add({t:'text',x:140,y:182,w:80,h:8,text:'Sonderzeichen: ÄÖÜ äöü ß € „Zitat“ – m² ı ć ę ż ą ł ş İ ğ',fs:3,bold:true});
 add({t:'north',x:280,y:20,w:12,h:16});
 add({t:'stand',x:50,y:90,w:6,h:6,dir:45,fl:true,text:'Sie sind hier'});
 add({t:'start',x:70,y:100,w:6,h:6});add({t:'zone',x:220,y:120,w:14,h:14,text:'Sammelstelle'});
 add({t:'mob',k:'tisch',x:40,y:60,w:16,h:8,nx:2});add({t:'mob',k:'stuhl',x:40,y:72,w:4.5,h:4.5,r:30});
 // alle Zeichen
 const K=Object.keys(PT);K.forEach((k,i)=>add({t:'sign',k,x:230+(i%10)*9,y:150+Math.floor(i/10)*9,w:8,h:8}));
 add({t:'sign',k:'ext',x:270,y:40,w:10,h:10,r:30});add({t:'sign',k:'exit',x:283,y:40,w:10,h:10,fx:true});
 if(opt.taf){add({t:'tafel',k:'b',lang:'pl',x:300,y:40,w:60,h:60});add({t:'tafel',k:'b',lang:'tr',x:300,y:120,w:60,h:60});
  add({t:'tafel',k:'sn',x:230,y:80,w:60,h:40,kg:1,og:2,abs:'A,B',ce:{'0_1':1},dach:'sattel',titel:'Schnitt'})}
 if(opt.crop){S.push({id:id(),t:'crop',pid:'bgtest',cv:'1_1_1_1',cu:[0,0,200,150],cw:400,ch:300,x:30,y:160,w:40,h:30})}
 const pg={id:'pg1',name:'EG',f:null,side:'v',shapes:S,massstab:100};
 if(opt.bg){pg.img='bgtest';pg.bg={x:30,y:40,w:170,rot:2,op:.5}}
 return {id:'tdoc',a:'',typ:opt.typ||'frp',fmt,or,name:'Testplan '+fmt+(or=='h'?' hoch':' quer'),meta:{nr:'T-01',rev:'0',stand:'2026-12-29',ersteller:'Brandschutz Konzepte Rhein-Neckar',notruf:'112',mass:'1:100',sammel:'Parkplatz'},pages:[pg,{id:'pg2',name:'Seite 2',f:null,side:'v',shapes:S.slice(0,12).map(s=>({...s,id:s.id+'b'})),massstab:100}]}};
