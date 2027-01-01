/* Beispielpläne auf dem Handy. Gleiche Gebäude wie in index.html, um 90° gedreht: x' = E − y, y' = x. Beschriftung bleibt waagerecht.
   Wer in index.html Türen, Löscher oder Wege ändert, ändert sie auch hier. */
(()=>{
const G='#237F52',R='#9B2423',LG='#CFE9D7',K='#1a1a1a',B='#1D5FB8',OFF=id=>ON[id]?'':' off';
const rot=(e,x)=>`<g transform="matrix(0 1 -1 0 ${e} 0)">${x}</g>`;
const S=(id,x,y,z=36)=>`<use href="#${id}" x="${x-z/2}" y="${y-z/2}" width="${z}" height="${z}"/>`;
const T=(x,y,t,s=15,o='')=>`<text x="${x}" y="${y}" font-size="${s}" ${o}>${t}</text>`;
const M='text-anchor="middle"',E_='text-anchor="end"',raum=(x,y,t)=>T(x,y,t,15,`${M} fill="#6b6b6b" letter-spacing=".05em"`);
const L=(id,x)=>`<g class="ly${OFF(id)}" data-l="${id}">${x}</g>`;
const H=(i,x,y)=>{const l=LY[i];return`<g class="hs ly${OFF(l.id)}" data-l="${l.id}" data-h="${i}" tabindex="${ON[l.id]?0:-1}" role="button" aria-label="Info: ${l.t}"><circle cx="${x}" cy="${y}" r="33" fill="transparent"/><circle class="r" cx="${x}" cy="${y}" r="16"/><circle class="c" cx="${x}" cy="${y}" r="16"/><text x="${x}" y="${y}" style="font-size:16px">${i+1}</text></g>`};
const svg=(vb,t,x)=>`<svg class="pmz" viewBox="${vb}" role="img" aria-label="${t}">${x}</svg>`;
const kopf=(c,a,b)=>`<div class="pmh" style="background:${c}"><span>${a}</span><small>${b}</small></div>`;
const knopf='<button type="button" class="pmb" data-blatt><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/></svg>Ganzes Blatt ansehen</button>';
const det=(c,t,x,o)=>`<details${o?' open':''}><summary><i style="background:${c}"></i>${t}</summary><div class="in2">${x}</div></details>`;
const ul=a=>`<ul>${a.map(x=>`<li>${x}</li>`).join('')}</ul>`,dl=a=>`<dl>${a.map(([x,y])=>`<div><dt>${x}</dt><dd>${y}</dd></div>`).join('')}</dl>`;
const leg=a=>`<div class="pml">${a.map(([i,t])=>`<span>${i}${t}</span>`).join('')}</div>`,zs=id=>`<svg viewBox="0 0 40 40" aria-hidden="true"><use href="#${id}"/></svg>`,zi=x=>`<svg viewBox="0 0 26 22" aria-hidden="true">${x}</svg>`;

/* ---- Bürogeschoss, gedreht (E = 480) ---- */
const OB=[131,306,481,656],UN=[150,325,620];
const tuer=(x,o)=>o?`M${x} 210v-32A32 32 0 0 1 ${x+32} 210`:`M${x} 270v32A32 32 0 0 0 ${x+32} 270`;
const haus=(w1,w2,tr,fl)=>{const st=[];for(let y=300;y<=428;y+=12)st.push(`M408 ${y}h48M464 ${y}h48`);return`<rect x="60" y="30" width="700" height="420" fill="#fff"/>${fl}
 ${tr?`<path d="${st.join('')}" stroke="${w1}" fill="none"/><path d="M460 300v128M404 440h112" stroke="${w1}" stroke-width="1.6"/>`:''}
 <path d="M60 210H760M60 270H760M235 30V210M410 30V210M585 30V210M280 270V450M400 270V450M520 270V450" stroke="${w1}" stroke-width="4" fill="none"/>
 <path d="${OB.map(x=>`M${x} 210h32`).join('')}${UN.map(x=>`M${x} 270h32`).join('')}M445 270h30" stroke="#fff" stroke-width="6"/>
 <rect x="60" y="30" width="700" height="420" fill="none" stroke="${w2}" stroke-width="8"/><path d="M60 222v36M760 222v36M445 450h30" stroke="#fff" stroke-width="10"/>
 ${tr?`<path d="${OB.map(x=>tuer(x,1)).join('')}${UN.map(x=>tuer(x,0)).join('')}M445 270v32A30 30 0 0 0 475 270M60 222h-26A26 26 0 0 0 60 248M760 222h26A26 26 0 0 1 760 248M475 450v26A30 30 0 0 1 445 450" fill="none" stroke="${w1}" stroke-width="1.5"/>`:''}`};
const ar=(x,y,r=0)=>`<path d="M-11 -3h10v-6l12 9-12 9v-6h-10z" fill="${G}" transform="translate(${x} ${y}) rotate(${r}) scale(1.45)"/>`;
const halo=(c,f)=>`font-weight="600" fill="${c}" stroke="${f}" stroke-width="5" paint-order="stroke" stroke-linejoin="round"`;

function frpM(){
 const p=rot(480,haus(K,K,1,L('weg',`<rect x="60" y="210" width="700" height="60" fill="${LG}"/><rect x="400" y="270" width="120" height="180" fill="${LG}"/>`))+L('weg',ar(98,240,180)+ar(200,240,180)+ar(275,240,180)+ar(545,240)+ar(640,240)+ar(715,240)+ar(460,249,90)+ar(437,352,90)))
 +`${raum(362,105,'BÜRO 1')}${raum(362,278,'BÜRO 2')}${raum(362,455,'BÜRO 3')}${raum(362,632,'BÜRO 4')}${raum(110,215,'BESPRECHUNG')}${raum(110,372,'TECHNIK')}${raum(110,684,'PAUSENRAUM')}`
 +L('weg',`<path class="path" d="M240 32V2H-20V852H-8M240 788V852H72M0 460H-20" style="opacity:.75"/>${S('s-e001',292,28,38)}${S('s-e002',292,794,38)}${S('s-e002',8,502,34)}`)
 +L('tuer',rot(480,`<path d="M445 270v32A30 30 0 0 0 475 270${tuer(325,0)}" fill="none" stroke="${R}" stroke-width="3"/><path d="${OB.map(x=>tuer(x,1)).join('')}${tuer(150,0)}${tuer(620,0)}" fill="none" stroke="${K}" stroke-width="3"/>`)
  +T(172,347,'T30-RS',16,`${E_} ${halo(R,'#fff')}`)+T(172,466,'T30-RS',16,`${E_} ${halo(R,LG)}`)+OB.map(x=>T(309,x+23,'ds',17,halo(K,'#fff'))).join('')+[150,620].map(x=>T(171,x+23,'ds',17,`${E_} ${halo(K,'#fff')}`)).join(''))
 +L('fl',S('s-f001',186,110)+S('s-f001',186,712)+S('s-f001',58,312)+S('s-f002',294,552))
 +L('bm',S('s-f005',294,92)+S('s-f005',294,728)+S('s-f005',56,498,32))
 +S('s-e003',186,580)+S('s-sie',240,148,34)
 +L('sam',S('s-e007',32,852,68)+T(74,890,'Sammelstelle',17,`font-weight="600" fill="${G}"`))
 +H(0,240,340)+H(1,76,434)+H(2,146,728)+H(3,338,716)+H(4,72,820);
 const ver=[['1. Brand melden',['Handmelder betätigen oder Notruf 112','Wo brennt es? Was brennt?','Auf Rückfragen warten']],['2. In Sicherheit bringen',['Gefährdete Personen warnen','Türen schließen','Gekennzeichneten Fluchtwegen folgen','Aufzug nicht benutzen','Sammelstelle aufsuchen']],['3. Löschversuch unternehmen',['Feuerlöscher oder Löschschlauch benutzen','Nur ohne Eigengefährdung']]];
 const unf=[['1. Unfall melden',['Notruf 112','Wo? Was? Wie viele Verletzte?','Auf Rückfragen warten']],['2. Erste Hilfe leisten',['Unfallstelle absichern','Verletzte versorgen']],['3. Weitere Maßnahmen',['Rettungsdienst einweisen','Anweisungen beachten']]];
 const li=a=>a.map(([h,x])=>`<h5>${h}</h5>${ul(x)}`).join('');
 return[kopf(G,'Flucht- und Rettungsplan','Erdgeschoss')+`<div class="pmw">${svg('-30 -6 508 906','Flucht- und Rettungsplan eines Bürogeschosses, hochkant, mit einblendbaren Ebenen',p)}</div>`+knopf,
 det(R,'Verhalten im Brandfall',li(ver))+det(G,'Verhalten bei Unfällen',li(unf))+det('#b9b6ae','Legende',leg([[zs('s-e001'),'Notausgang'],[zs('s-e007'),'Sammelstelle'],[zs('s-e003'),'Erste Hilfe'],[zs('s-sie'),'Standort'],[zs('s-f001'),'Feuerlöscher'],[zs('s-f002'),'Löschschlauch'],[zs('s-f005'),'Brandmelder'],[zi(`<rect x="1" y="1" width="24" height="20" fill="${LG}" stroke="${G}"/>`),'Rettungsweg'],['<b>ds</b>','dichtschließend'],[`<b style="color:${R}">T30-RS</b>`,'feuerhemmend, rauchdicht, selbstschließend']]))]}

/* ---- Lageplan, gedreht (E = 560) ---- */
const sq=(x,y,t,c,w=46,r)=>`<g${r?` transform="rotate(-90 ${x} ${y})"`:''}><rect x="${x-w/2}" y="${y-14}" width="${w}" height="28" fill="#fff" stroke="${c}" stroke-width="2.4"/>${T(x,y+5.5,t,15,`${M} fill="${K}"`)}</g>`;
const hy=(x,y,t)=>`<circle cx="${x}" cy="${y}" r="18" fill="#fff" stroke="${B}" stroke-width="3"/>${T(x,y+5,t,14,`${M} fill="${B}" font-weight="500"`)}`;
const tri=(x,y,r)=>`<path d="M-12 -12L12 0-12 12z" fill="${K}" transform="translate(${x} ${y}) rotate(${r})"/>`;
function fwpM(){
 const stu=(x,y0,y1)=>{let d='';for(let i=8;i<62;i+=12)d+=`M${y0} ${x+i}H${y1}`;return d};
 const p=`<defs><pattern id="mfh" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0v9" stroke="${R}" stroke-width="1.6" opacity=".45"/></pattern><pattern id="mgh" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><path d="M0 0v8" stroke="${R}" stroke-width="2" opacity=".4"/></pattern></defs>
 <rect x="6" y="20" width="64" height="804" fill="#CFCFCF"/><path d="M46 40V804" stroke="#fff" stroke-width="2.4" stroke-dasharray="22 16"/>${T(30,620,'MUSTERSTRASSE',14,`${M} fill="#5f5d57" letter-spacing=".1em" transform="rotate(-90 30 620)"`)}
 <rect x="70" y="80" width="390" height="720" fill="#FBF0BE"/><rect x="180" y="170" width="250" height="520" fill="#EFE6CF" stroke="${K}" stroke-width="5"/><rect x="180" y="690" width="140" height="100" fill="#EFE6CF" stroke="${K}" stroke-width="4"/>
 <rect x="184" y="292" width="86" height="62" fill="#A9D8AE" stroke="${K}" stroke-width="2"/><rect x="348" y="560" width="78" height="62" fill="#A9D8AE" stroke="${K}" stroke-width="2"/><path d="${stu(292,188,266)}${stu(560,352,422)}" stroke="${K}" stroke-width=".9"/>
 ${T(227,374,'TR 1',14,`${M} fill="#444"`)}${T(387,642,'TR 2',14,`${M} fill="#444"`)}<path d="M182 430H428" stroke="${R}" stroke-width="7"/>${T(420,420,'Brandwand',14,`${E_} fill="${R}"`)}
 ${T(345,232,'BÜROGEBÄUDE',16,`${M} fill="#444"`)}${T(345,254,'EG + 2 OG · Büro',14,`${M} fill="#666"`)}${T(250,752,'LAGER',15,`${M} fill="#444"`)}`
 +L('zuf',`<rect x="70" y="94" width="360" height="58" fill="#CFCFCF"/><rect x="200" y="94" width="210" height="58" fill="url(#mfh)" stroke="${R}" stroke-width="1.6" stroke-dasharray="6 4"/><rect x="76" y="380" width="70" height="220" fill="#CFCFCF"/><rect x="76" y="380" width="70" height="220" fill="url(#mfh)" stroke="${R}" stroke-width="1.6" stroke-dasharray="6 4"/>${T(290,129,'Aufstellfläche',16,`${M} ${halo(K,'#CFCFCF')}`)}${T(117,508,'Bewegungsfläche',16,`${M} ${halo(K,'#CFCFCF')} transform="rotate(-90 117 508)"`)}<path d="M-20 -6h21v-9l19 15-19 15v-9h-21z" fill="#2E9E3F" transform="translate(112 123)"/>`)
 +L('zug',`${tri(163,470,0)}${tri(298,160,90)}${sq(218,470,'BMZ',R,48)}${sq(272,470,'FIBS',R,48)}${sq(163,520,'FSD',R,46,1)}${T(192,512,'Hauptzugang',15,`font-weight="600" fill="${K}"`)}${T(298,196,'Nebenzugang',14,`${M} fill="${K}"`)}`)
 +L('was',`${hy(96,250,'UH')}${hy(96,735,'UH')}${hy(250,54,'ÜH')}<path d="M182 323h-14" stroke="${B}" stroke-width="2.4"/><rect x="152" y="312" width="16" height="22" fill="${B}"/>${T(146,320,'Einspeisung',13,`${E_} fill="${B}"`)}${T(146,336,'trocken',13,`${E_} fill="${B}"`)}`)
 +L('abs',`${sq(162,626,'G','#D9A300',28)}${sq(162,658,'W',B,28)}${sq(162,690,'E',K,28)}${T(142,654,'Haupt-',13,`${E_} fill="#444"`)}${T(142,670,'absperrung',13,`${E_} fill="#444"`)}`)
 +L('gef',`<rect x="182" y="692" width="136" height="96" fill="url(#mgh)"/>${S('s-w001',214,716,38)}<rect x="196" y="735" width="108" height="46" fill="#EFE6CF"/>${T(250,753,'LAGER',15,`${M} fill="#444"`)}${T(250,773,'Gefahrstoffe',14,`${M} fill="${R}"`)}<rect x="332" y="462" width="88" height="84" fill="none" stroke="${R}" stroke-width="1.8" stroke-dasharray="5 4"/>${T(376,509,'PV-Anlage',14,`${M} fill="${R}"`)}`)
 +H(0,215,123)+H(1,318,500)+H(2,140,250)+H(3,110,700)+H(4,296,714);
 return[kopf('#111','Feuerwehrplan','Übersichtsplan')+`<div class="pmw">${svg('0 14 466 816','Feuerwehrplan als Übersichtsplan, hochkant, mit einblendbaren Ebenen',p)}</div>`+knopf,
 det('#2b2b2c','Angaben zum Objekt',dl([['Name','Beispielgebäude'],['Adresse','Musterstraße 1'],['Nutzung','Büro, Verwaltung, Lager'],['Geschosse','EG + 2 OG'],['Brandmeldeanlage','Vollschutz'],['BMZ, FIBS','Hauptzugang EG'],['Löschwasser','Hydranten an der Straße'],['Sprinkleranlage','nicht vorhanden']]))
 +det(B,'Blattübersicht',dl([['Blatt 1','Übersichtsplan'],['Blatt 2 bis 4','Geschosspläne'],['Blatt 5','Sonderplan Lager']]))
 +det('#b9b6ae','Legende',leg([[zi(`<path d="M4 1L24 11 4 21z" fill="${K}"/>`),'Zugang Feuerwehr'],[zi('<path d="M0 7h13V0l12 11-12 11v-7H0z" fill="#2E9E3F"/>'),'Zufahrt Feuerwehr'],['<b>BMZ</b>','Brandmelder&shy;zentrale'],['<b>FSD</b>','Schlüsseldepot'],['<b>FIBS</b>','Informations&shy;system'],[zi(`<path d="M0 11h26" stroke="${R}" stroke-width="6"/>`),'Brandwand'],[zi('<rect width="26" height="22" fill="#CFCFCF"/>'),'befahrbar'],[zi('<rect width="26" height="22" fill="#FBF0BE" stroke="#cbb96a"/>'),'nicht befahrbar'],[zi(`<rect width="26" height="22" fill="#A9D8AE" stroke="${K}"/>`),'Treppenraum'],[zi(`<circle cx="13" cy="11" r="9.5" fill="#fff" stroke="${B}" stroke-width="2.6"/>`),'Hydrant']]))]}

function flkM(){
 const Y='#FFE600',W='#1E8E3E';
 const v=rot(480,haus('#a5a5a5','#6f6f6f',0,''))
 +[['BÜRO 1',125],['BÜRO 2',300],['BÜRO 3',475],['BÜRO 4',650]].map(([t,y])=>raum(362,y,t)).join('')+raum(110,175,'BESPRECHUNG')+raum(110,645,'PAUSENRAUM')
 +L('ziel',`<rect x="33" y="282" width="175" height="116" fill="${Y}" fill-opacity=".5" stroke="${K}" stroke-width="3"/>${T(100,338,'TECHNIK',17,`${M} fill="${K}" font-weight="600"`)}${T(100,360,'MG 12',15,`${M} fill="${K}"`)}`)
 +L('weg',`<path class="lkp" d="M92 460H240V341H196" fill="none" stroke="${W}" stroke-width="8" stroke-dasharray="14 9"/><path d="M-14 -16L14 0-14 16z" fill="${W}" transform="translate(180 341) rotate(180)"/>`)
 +L('start',`<rect x="36" y="444" width="56" height="32" fill="#fff" stroke="${R}" stroke-width="3"/>${T(64,466,'BMZ',17,`${M} fill="${K}" font-weight="600"`)}${T(40,504,'Start: Hauptzugang',15,`fill="${K}" font-weight="600"`)}`)
 +H(0,138,428)+H(1,276,400)+H(2,180,378);
 const me=(x,y,n,zd)=>`<circle cx="${x}" cy="${y}" r="20" fill="${Y}" stroke="${K}" stroke-width="2.6"/>${zd?`<path d="M${x-14} ${y-14}l28 28M${x+14} ${y-14}l-28 28" stroke="${K}" stroke-width="2.2"/>`:''}${T(x+27,y+6,`12/${n}${zd?' ZD':''}`,17,`fill="${K}" font-weight="500"`)}`;
 const d=`<rect x="24" y="44" width="270" height="360" fill="#fff" stroke="${K}" stroke-width="6"/><path d="M114 44h64" stroke="#fff" stroke-width="8"/><path d="M114 44v44A44 44 0 0 0 158 44" fill="none" stroke="${K}" stroke-width="1.6"/>${T(146,28,'Zugang vom Flur',14,`${M} fill="#666"`)}<rect x="238" y="262" width="50" height="134" fill="#eee" stroke="#999"/>${T(263,334,'UV',15,`${M} fill="#666"`)}`
 +L('mld',me(70,150,1)+me(190,150,2)+me(70,290,3)+me(98,362,4,1))
 +L('bes',`<rect x="40" y="262" width="186" height="130" fill="none" stroke="${R}" stroke-width="2" stroke-dasharray="6 4"/>${S('s-w001',330,120,40)}${['Zwischen-','decke:','Revisions-','öffnung','beachten'].map((t,i)=>T(304,166+i*19,t,15,`fill="${R}"${i<2?' font-weight="600"':''}`)).join('')}`)
 +H(3,130,212)+H(4,330,284);
 return[kopf('#111','<span style="color:#FFE600">12</span>&ensp;Feuerwehr-Laufkarte','Erdgeschoss')+`<div class="pmw"><p>Vorderseite: Laufweg</p>${svg('22 50 436 720','Laufkarte Vorderseite mit Laufweg von der Brandmelderzentrale zum Technikraum',v)}</div><div class="pmw"><p>Rückseite: Detailplan Meldebereich</p>${svg('10 6 376 410','Laufkarte Rückseite mit den Melderpositionen im Technikraum',d)}</div>`+knopf,
 det(W,'Laufweg in Worten','<ol><li>Standort BMZ: Hauptzugang Erdgeschoss</li><li>Vom Eingang geradeaus in den Flur, dann links</li><li>Erste Tür links: Technik</li><li>Schlüssel im Feuerwehr-Schlüsseldepot (FSD)</li></ol>')
 +det(R,'Angaben zur Meldergruppe',dl([['Meldergruppe','12'],['Gebäude','Beispielgebäude'],['Geschoss','Erdgeschoss'],['Raum','Technik'],['Melderart','Rauch, automatisch'],['Melderanzahl','4'],['Besondere Gefahren','elektrische Anlage']]))
 +det('#b9b6ae','Legende',leg([['<b>BMZ</b>','Brandmelder&shy;zentrale'],[zi(`<path d="M0 7h13V0l12 11-12 11v-7H0z" fill="${W}"/>`),'Laufweg'],[zi(`<rect x="1" y="1" width="24" height="20" fill="${Y}" fill-opacity=".5" stroke="${K}" stroke-width="1.6"/>`),'Meldebereich'],[zi(`<circle cx="13" cy="11" r="9.5" fill="${Y}" stroke="${K}" stroke-width="2"/>`),'automatischer Melder'],['<b>ZD</b>','Melder in Zwischendecke']]))]}

function bsoM(){
 const k=(id,c,t,z,a)=>`<div class="pmk ly${OFF(id)}" data-l="${id}" style="display:block;padding:0"><h4 style="background:${c}">${t}</h4><div>${z.map(zs).join('')}</div>${ul(a)}</div>`;
 return[kopf(R,'Brandschutzordnung','Teil A')+k('ver','#3a3a3a','Brände verhüten',['s-p003','s-p002'],['Feuer, offenes Licht und Rauchen verboten','Elektrische Geräte nach Gebrauch abschalten','Brennbares nicht in Fluchtwegen lagern'])
 +`<p style="margin:14px 4px 4px;font-size:17px;font-weight:500">Verhalten im Brandfall: Ruhe bewahren</p>`
 +k('mel',R,'Brand melden',['s-f005','s-f006'],['Notruf <b>112</b>, Handfeuermelder betätigen','Wer meldet? Was ist passiert? Wo ist es passiert?'])
 +k('sic',G,'In Sicherheit bringen',['s-e001','s-e007'],['Gefährdete Personen warnen, Hilflose mitnehmen, Türen schließen','Gekennzeichneten Fluchtwegen folgen, Aufzug nicht benutzen','Sammelstelle aufsuchen, auf Anweisungen achten'])
 +k('lo',R,'Löschversuch unternehmen',['s-f001','s-f002'],['Feuerlöscher oder Wandhydrant benutzen','Nur ohne eigene Gefährdung'])+knopf,'']}

window.PLANM={frp:frpM,fwp:fwpM,flk:flkM,bso:bsoM};

/* ---- Ganzes Blatt als Vollbild: zwei Finger, Ziehen, Doppeltippen. Gezoomt wird über die viewBox, damit alles scharf bleibt. ---- */
window.blattAuf=(titel,inhalt,zurueck)=>{
 let d=document.getElementById('blatt');if(!d){d=document.createElement('dialog');d.id='blatt';d.setAttribute('aria-labelledby','blt');document.body.append(d)}
 const ic=p=>`<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${p}"/></svg>`;
 d.innerHTML=`<div class="blk"><b id="blt">${titel}</b><button type="button" class="rb" data-b="-" aria-label="Verkleinern">${ic('M6 12h12')}</button><button type="button" class="rb" data-b="+" aria-label="Vergrößern">${ic('M12 6v12M6 12h12')}</button><button type="button" class="rb" data-b="x" aria-label="Schließen">${ic('M6 6l12 12M18 6 6 18')}</button></div><div class="bls">${inhalt}<div class="blh">Mit zwei Fingern vergrößern oder das Handy drehen</div></div>`;
 const st=d.querySelector('.bls'),s=st.querySelector('svg'),hi=d.querySelector('.blh');let x=0,y=0,w=1200,bw=0;
 const ma=()=>({W:st.clientWidth||1,H:st.clientHeight||1}),fit=()=>{const{W,H}=ma();return Math.max(1200,848*W/H)};
 const setz=()=>{const{W,H}=ma(),f=fit(),rand=40;w=Math.max(200,Math.min(f,w));const h=w*H/W;x=w>=1200+rand?(1200-w)/2:Math.max(-rand/2,Math.min(x,1200+rand/2-w));y=h>=848+rand?(848-h)/2:Math.max(-rand/2,Math.min(y,848+rand/2-h));s.setAttribute('viewBox',`${x} ${y} ${w} ${h}`)};
 const ganz=()=>{w=fit();x=y=0;setz()};
 const zoom=(f,px,py)=>{const{W}=ma(),r=st.getBoundingClientRect(),u=(px-r.left)/W,v=(py-r.top)/W,ax=x+u*w,ay=y+v*w;w=Math.max(200,Math.min(fit(),w/f));x=ax-u*w;y=ay-v*w;setz();hi.classList.add('aus')};
 const P=new Map();let tp=0,tx=0,ty=0,bew=0;
 st.onpointerdown=e=>{st.setPointerCapture(e.pointerId);P.set(e.pointerId,[e.clientX,e.clientY]);if(P.size===1)bew=0};
 st.onpointermove=e=>{const a=P.get(e.pointerId);if(!a)return;const n=[e.clientX,e.clientY];if(P.size===1){const k=w/ma().W;bew+=Math.abs(n[0]-a[0])+Math.abs(n[1]-a[1]);x-=(n[0]-a[0])*k;y-=(n[1]-a[1])*k;P.set(e.pointerId,n);setz()}
  else if(P.size===2){bew=99;const o=[...P].find(q=>q[0]!==e.pointerId)[1],l0=Math.hypot(a[0]-o[0],a[1]-o[1])||1,l1=Math.hypot(n[0]-o[0],n[1]-o[1])||1,k=w/ma().W;x-=(n[0]-a[0])/2*k;y-=(n[1]-a[1])/2*k;P.set(e.pointerId,n);zoom(l1/l0,(n[0]+o[0])/2,(n[1]+o[1])/2)}};
 st.onpointerup=st.onpointercancel=e=>{const war=P.size;P.delete(e.pointerId);if(e.type!=='pointerup'||war!==1||bew>10)return;const t=Date.now();if(t-tp<320&&Math.hypot(e.clientX-tx,e.clientY-ty)<40){tp=0;w<fit()*.9?ganz():zoom(3,e.clientX,e.clientY)}else{tp=t;tx=e.clientX;ty=e.clientY}};
 st.onwheel=e=>{e.preventDefault();zoom(e.deltaY<0?1.2:1/1.2,e.clientX,e.clientY)};
 const mitte=f=>{const r=st.getBoundingClientRect();zoom(f,r.left+r.width/2,r.top+r.height/2)};
 d.querySelector('[data-b="+"]').onclick=()=>mitte(1.6);d.querySelector('[data-b="-"]').onclick=()=>mitte(1/1.6);d.querySelector('[data-b=x]').onclick=()=>d.close();
 const ro=new ResizeObserver(()=>{const{W}=ma();if(W!==bw){bw=W;ganz()}else setz()});
 d.onclose=()=>{ro.disconnect();d.innerHTML='';document.documentElement.style.overflow='';zurueck&&zurueck.focus({preventScroll:true})};
 document.documentElement.style.overflow='hidden';d.showModal();ro.observe(st);ganz();d.querySelector('[data-b=x]').focus();setTimeout(()=>hi.classList.add('aus'),4500)};
})();
