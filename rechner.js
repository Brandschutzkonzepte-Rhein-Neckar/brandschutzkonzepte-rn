/* ============================================================
   PREISE – alle Werte netto in Euro. Nur hier ändern.
   ============================================================ */
const PREISE={
 frp:{erster:179,weiterer:129,update:89},                    // Flucht- und Rettungspläne
 fwp:{uebersicht:199,geschoss:139,sonder:139,text:399,update:89}, // Feuerwehrpläne; text = Textteil und Abstimmung
 lk:{staffel:[[20,45],[50,39],[Infinity,35]],abstimmung:149}, // Laufkarten: bis 20 Stück, bis 50, darüber (je Karte)
 bso:{ab:990,abc:1690},                                      // Brandschutzordnung, Begehung inklusive
 zeichnen:0.40,   // Aufschlag, wenn Grundrisse nachgezeichnet werden
 begehung:149,    // Pauschale, Anfahrt kommt dazu
 express:0.50,    // Aufschlag für 48 Stunden
 mwst:0.19
};
/* Faktor je Gebäudeart und Leistung: 1 = Grundpreis, 1.5 = +50 %.
   Reihenfolge: Flucht-/Rettungsplan, Feuerwehrplan, Laufkarten, Brandschutzordnung */
const GEB={
 buero:['Büro und Verwaltung',1,1,1,1,'<path d="M6 21V4h12v17M3 21h18M10 8h1M13 8h1M10 12h1M13 12h1M10.5 21v-4h3v4"/>'],
 praxis:['Arztpraxis',1,1,1,1,'<path d="M7 3v5a4 4 0 0 0 8 0V3M11 12v3a5 5 0 0 0 9 0v-2"/><circle cx="20" cy="11" r="2"/>'],
 laden:['Laden und Einzelhandel',1,1,1,1,'<path d="M4 9l1.5-5h13L20 9M4 9h16M5 9v12h14V9M9 21v-6h6v6"/>'],
 wohnen:['Wohnhaus',1,1,1,1,'<path d="M3 11l9-7 9 7M5 10v11h14V10M10 21v-6h4v6"/>'],
 gastro:['Restaurant und Gastronomie',1.15,1.15,1,1.15,'<path d="M7 3v7a2 2 0 0 0 4 0V3M9 12v9M16 3c-2 2-2 7 0 9v9"/>'],
 werkstatt:['Werkstatt und Handwerk',1.15,1.15,1,1.15,'<path d="M14 6a4 4 0 0 1 6 4l-2-1-2 2 1 2a4 4 0 0 1-5-5zM12.5 10.5L4 19l2 2 8.5-8.5"/>'],
 lager:['Lager und Logistik',1.15,1.15,1,1.15,'<path d="M3 21V9l9-5 9 5v12M7 21v-8h10v8M7 17h10"/>'],
 industrie:['Industrie und Produktion',1.3,1.3,1,1.3,'<path d="M3 21V11l5 3v-3l5 3v-3l4 2.5V4h3v17zM7 18h1M11 18h1M15 18h1"/>'],
 schule:['Schule',1.3,1.3,1,1.3,'<path d="M2 9l10-5 10 5-10 5zM6 11.5V17c3 2.5 9 2.5 12 0v-5.5M22 9v6"/>'],
 kita:['Kita',1.3,1.3,1,1.3,'<rect x="3" y="12" width="8" height="8"/><rect x="13" y="12" width="8" height="8"/><circle cx="12" cy="7" r="3.5"/>'],
 hotel:['Hotel und Pension',1.5,1.5,1,1.5,'<path d="M3 19v-13M3 15h18v4M21 15v-2a4 4 0 0 0-4-4H9v6"/><circle cx="6" cy="11" r="1.5"/>'],
 pflege:['Pflegeheim',1.75,1.75,1,1.75,'<path d="M12 20s-8-4.5-8-10.5A4 4 0 0 1 12 7a4 4 0 0 1 8 2.5C20 15.5 12 20 12 20z"/>'],
 klinik:['Klinik und Krankenhaus',2,2,1,1.75,'<rect x="4" y="4" width="16" height="16" rx="2"/><path d="M12 8v8M8 12h8"/>'],
 versamm:['Versammlungsstätte',2,2,1,1.75,'<circle cx="7" cy="8" r="2.5"/><circle cx="17" cy="8" r="2.5"/><circle cx="12" cy="6" r="2.5"/><path d="M2 19c0-4 2-6 5-6M22 19c0-4-2-6-5-6M7 19c0-5 2-8 5-8s5 3 5 8z"/>']
};
/* ============================================================ */
const $=id=>document.getElementById(id),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const AR='<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 8h11M9 4l4 4-4 4"/></svg>';
const LEI={frp:{n:'Flucht- und Rettungsplan',h:'fluchtplan',i:0,sv:'Flucht- und Rettungspläne',k:'Aushang nach DIN ISO 23601'},fwp:{n:'Feuerwehrplan',h:'feuerwehrplan',i:1,sv:'Feuerwehrpläne',k:'Für die Feuerwehr nach DIN 14095'},lk:{n:'Feuerwehrlaufkarten',h:'laufkarten',i:2,sv:'Feuerwehrlaufkarten',k:'Zur Brandmeldeanlage nach DIN 14675'},bso:{n:'Brandschutzordnung',h:'brandschutzordnung',i:3,sv:'Brandschutzordnung',k:'Teil A, B und C nach DIN 14096'}};
const FR={
 art:['Was brauchen Sie?',[['neu','Neu erstellen'],['upd','Bestehende Pläne aktualisieren']]],
 umf:['Worum geht es?',[['ges','Gesamtes Objekt','Alle Etagen'],['ein','Eine Nutzungseinheit','z. B. eine Praxis im Haus']]],
 gr:['Wie groß ist die Grundfläche aller Etagen zusammen?',[['bis','Bis 5.000 m²'],['ueb','Über 5.000 m²','Individuelles Angebot']]],
 unt:['Welche Grundrisse haben Sie?',[['cad','DWG, DXF oder PDF aus dem CAD'],['scan','Scan, Foto oder Skizze','Wir zeichnen nach'],['kein','Keine Unterlagen','Aufmaß vor Ort nötig']]],
 teil:['Welche Teile brauchen Sie?',[['ab','Teil A und B','Aushang und Regeln für alle Beschäftigten'],['abc','Teil A, B und C','Zusätzlich für Personen mit Brandschutzaufgaben']]]
};
const EX={beg:['Begehung und Aufmaß vor Ort'],exp:['Express in 48 Stunden','Ab vollständigen Unterlagen'],druck:['Druck und Montage','Preis nach Format und Menge']};
const ZL={et:['Etagen','mit Keller, falls genutzt',30],we:['Ausgänge je Etage','Treppenhäuser und Notausgänge',8],so:['Sonderpläne','z. B. Photovoltaik oder Abwasser',10,0],mg:['Meldergruppen','steht in der Meldergruppenliste',500]};
const S={l:'frp',geb:'buero',art:'neu',umf:'ges',unt:'cad',teil:'ab',gr:'bis',ex:[],et:2,we:1,so:0,mg:12};
const eu=n=>Math.round(n).toLocaleString('de-DE')+' €',euc=n=>n.toLocaleString('de-DE',{minimumFractionDigits:2,maximumFractionDigits:2})+' €',pl=(n,a,b)=>`${n} ${n===1?a:b}`;
function rechne(s=S){
 const P=PREISE,L=[],g=GEB[s.geb],f=g[1+LEI[s.l].i],upd=s.art==='upd'&&['frp','fwp'].includes(s.l),plan=s.l!=='bso',beg=plan&&(s.ex.includes('beg')||!upd&&s.unt==='kein');let sum=0,fix=0,hint='';
 const add=(t,v)=>{sum+=v;L.push([t,v])};
 if(s.l==='frp'){const n=s.et*s.we;if(upd)add(pl(n,'Plan aktualisieren','Pläne aktualisieren'),n*P.frp.update);else{add('Erster Plan',P.frp.erster);if(n>1)add(pl(n-1,'weiterer Plan','weitere Pläne'),(n-1)*P.frp.weiterer)}hint=`${pl(n,'Plan','Pläne')}: je Etage ein Aushang pro Ausgang oder Treppenhaus.`}
 if(s.l==='fwp'){if(upd){add('Übersichtsplan aktualisieren',P.fwp.update);add(pl(s.et+s.so,'Plan aktualisieren','weitere Pläne aktualisieren'),(s.et+s.so)*P.fwp.update);hint='Textteil und Abstimmung mit der Feuerwehr klären wir nach Umfang der Änderungen.'}else{add('Übersichtsplan',P.fwp.uebersicht);add(pl(s.et,'Geschossplan','Geschosspläne'),s.et*P.fwp.geschoss);if(s.so)add(pl(s.so,'Sonderplan','Sonderpläne'),s.so*P.fwp.sonder);fix=P.fwp.text;hint='Ein Feuerwehrplan besteht aus Übersichtsplan, Geschossplänen und Textteil. Was nötig ist, legt die Brandschutzdienststelle fest.'}}
 if(s.l==='lk'){let r=s.mg,a=0,v=0;P.lk.staffel.forEach(([b,p])=>{const n=Math.min(r,b-a);v+=n*p;r-=n;a=b});add(pl(s.mg,'Laufkarte','Laufkarten'),v);fix=P.lk.abstimmung;hint='Je Meldergruppe brauchen Sie eine Laufkarte. Ab der 21. Karte sinkt der Stückpreis.'}
 if(s.l==='bso'){add(s.teil==='ab'?'Teil A und B':'Teil A, B und C',P.bso[s.teil]);L.push(['Begehung vor Ort','inklusive']);hint='Erstellt mit unserem Sachverständigen, abgestimmt auf Ihr Gebäude. Ob Teil C nötig ist, hängt von Gebäude, Nutzung und Auflagen ab.'}
 const auf=(t,x)=>{if(x)add(t,Math.round(sum*x))};
 if(plan&&!upd&&s.unt!=='cad')auf(s.unt==='kein'?'Grundrisse neu zeichnen':'Grundrisse nachzeichnen',P.zeichnen);
 auf(`Mehraufwand ${g[0]}`,f-1);
 if(fix)add(s.l==='fwp'?'Textteil und Abstimmung':'Abstimmung mit der Feuerwehr',fix);
 if(s.ex.includes('exp'))auf('Express in 48 Stunden',P.express);
 if(beg)add('Begehung und Aufmaß, zzgl. Anfahrt',P.begehung);
 return{ind:s.l==='fwp'&&s.gr==='ueb',L,netto:sum,brutto:sum*(1+P.mwst),beg,upd,plan,hint,gross:sum>5000};
}
function fuerMail(){const s=S,r=rechne(),n=(k,v)=>FR[k][1].find(o=>o[0]===v)[1],L=[`Leistung: ${LEI[s.l].n}`,`Gebäudeart: ${GEB[s.geb][0]}`];
 if(['frp','fwp'].includes(s.l))L.push(`Art: ${n('art',s.art)}`);if(s.l==='frp')L.push(`Umfang: ${n('umf',s.umf)}`,`Etagen: ${s.et}, Ausgänge je Etage: ${s.we}`);if(s.l==='fwp')L.push(`Etagen: ${s.et}, Sonderpläne: ${s.so}`,`Grundfläche: ${n('gr',s.gr)}`);if(s.l==='lk')L.push(`Meldergruppen: ${s.mg}`);if(s.l==='bso')L.push(`Umfang: ${n('teil',s.teil)}`);
 if(r.plan&&!r.upd)L.push(`Grundrisse: ${n('unt',s.unt)}`);L.push(`Extras: ${(x=>x.length?x.map(e=>EX[e][0]).join('; '):'keine')(s.ex.filter(e=>!(s.l==='bso'&&e==='beg')))}`);if(r.ind)return[...L,'','Individuelles Angebot gewünscht, kein Richtpreis angezeigt.'];L.push('',...r.L.map(([t,v])=>`– ${t}: ${typeof v==='number'?eu(v):v}`),`Richtpreis: ${eu(r.netto)} netto, ${euc(r.brutto)} inkl. MwSt.`);return L}
const wahl=k=>`<fieldset data-k="${k}"><legend id="l-${k}">${FR[k][0]}</legend><div class="ops" role="radiogroup" aria-labelledby="l-${k}">${FR[k][1].map(([v,t,h])=>`<button type="button" class="op" role="radio" data-v="${v}"><i></i><span>${t}${h?`<small>${h}</small>`:''}</span></button>`).join('')}</div></fieldset>`;
const zahl=K=>`<fieldset><legend>Wie groß ist es?</legend><div class="zz">${K.map(k=>{const[t,h,mx,mn=1]=ZL[k];return`<div><label for="z-${k}">${t}<small>${h}</small></label><div class="zs"><button type="button" data-z="${k}" data-d="-1" aria-label="${t}: weniger">−</button><input id="z-${k}" type="number" inputmode="numeric" min="${mn}" max="${mx}"><button type="button" data-z="${k}" data-d="1" aria-label="${t}: mehr">+</button></div></div>`}).join('')}</div></fieldset>`;
function form(){
 const l=S.l;$('rf').innerHTML=`<fieldset data-k="geb"><legend id="l-geb">Um welches Gebäude geht es?</legend><div class="gb" role="radiogroup" aria-labelledby="l-geb">${Object.entries(GEB).map(([k,g])=>`<button type="button" class="gt" role="radio" data-v="${k}"><svg viewBox="0 0 24 24" aria-hidden="true">${g[5]}</svg><span>${g[0]}</span></button>`).join('')}</div></fieldset>`
 +(l==='frp'?wahl('art')+wahl('umf')+zahl(['et','we']):l==='fwp'?wahl('art')+zahl(['et','so'])+wahl('gr'):l==='lk'?zahl(['mg']):wahl('teil'))+(l==='bso'?'':wahl('unt'))
 +`<fieldset data-k="ex"><legend id="l-ex">Was kommt dazu?</legend><div class="ops" role="group" aria-labelledby="l-ex">${Object.entries(EX).filter(([v])=>!(l==='bso'&&v==='beg')).map(([v,[t,h]])=>`<button type="button" class="op m" role="checkbox" data-v="${v}"><i></i><span>${t}${h?`<small>${h}</small>`:''}</span></button>`).join('')}</div></fieldset>`;
 $('tabs').querySelectorAll('button').forEach(b=>{const on=b.dataset.l===l;b.setAttribute('aria-selected',on);b.tabIndex=on?0:-1});$('rf').setAttribute('aria-labelledby','t-'+l);zeig()}
function zeig(){
 const r=rechne(),f=$('rf');f.querySelectorAll('[data-v]').forEach(b=>{const k=b.closest('[data-k]').dataset.k,v=b.dataset.v,on=k==='ex'?S.ex.includes(v)||(v==='beg'&&r.beg):S[k]===v;b.setAttribute('aria-checked',on);if(k!=='ex')b.tabIndex=on?0:-1;if(v==='beg')b.disabled=r.beg&&!S.ex.includes('beg')});
 const u=f.querySelector('[data-k=unt]');if(u)u.hidden=r.upd;Object.keys(ZL).forEach(k=>{const i=$('z-'+k);if(i)i.value=S[k]});
 $('pt').textContent=LEI[S.l].n;$('pp').textContent=eu(r.netto);$('pb').textContent=`netto, ${euc(r.brutto)} inkl. 19 % MwSt.`;
 $('pl').innerHTML=r.L.map(([t,v])=>`<li><span>${t}</span><span>${typeof v==='number'?eu(v):v}</span></li>`).join('')+(S.ex.includes('druck')?'<li><span>Druck und Montage</span><span>auf Anfrage</span></li>':'');
 $('ph').textContent=r.hint+(r.gross?' Bei dieser Größe erstellen wir Ihnen gern ein individuelles Angebot.':'');$('mp').textContent=eu(r.netto);
 const mk=$('mb').querySelector('small');mk.hidden=r.ind;if(r.ind){$('pp').textContent=$('mp').textContent='Individuell';$('pb').textContent='Ihr persönliches Angebot';$('pl').innerHTML='';$('ph').textContent='Bei großen Gebäuden hängt der Aufwand stark von Aufbau und Technik ab. Schicken Sie uns Ihre Angaben, wir kalkulieren das für Sie.'}
 $('zf').innerHTML=`<b>${LEI[S.l].n}, ${esc(GEB[S.geb][0])}:</b> ${eu(r.netto)} netto, ${euc(r.brutto)} inkl. MwSt.`;if(r.ind)$('zf').innerHTML=`<b>${LEI[S.l].n}, ${esc(GEB[S.geb][0])}:</b> individuelles Angebot`}
const setz=(k,v)=>{const[,,mx,mn=1]=ZL[k];S[k]=Math.max(mn,Math.min(mx,Math.round(+v)||mn));zeig()};
const tab=(l,fok)=>{S.l=l;form();history.replaceState(null,'','#'+LEI[l].h);if(fok)$('t-'+l).focus()};
const pfeil=e=>['ArrowDown','ArrowRight'].includes(e.key)?1:['ArrowUp','ArrowLeft'].includes(e.key)?-1:0;
$('tabs').innerHTML=Object.entries(LEI).map(([k,v])=>`<button type="button" role="tab" id="t-${k}" data-l="${k}" aria-controls="rf"><b>${v.n}</b><small>${v.k}</small></button>`).join('');
$('tabs').onclick=e=>{const b=e.target.closest('[data-l]');if(b)tab(b.dataset.l)};
$('tabs').onkeydown=e=>{const d=pfeil(e);if(!d)return;e.preventDefault();const K=Object.keys(LEI);tab(K[(K.indexOf(S.l)+d+K.length)%K.length],true)};
$('rf').onsubmit=e=>e.preventDefault();
$('rf').addEventListener('click',e=>{const z=e.target.closest('[data-z]');if(z)return setz(z.dataset.z,S[z.dataset.z]+(+z.dataset.d));const b=e.target.closest('[data-v]');if(!b)return;const k=b.closest('[data-k]').dataset.k,v=b.dataset.v;
 if(k==='ex')S.ex=S.ex.includes(v)?S.ex.filter(x=>x!==v):[...S.ex,v];else{if(k==='umf'&&S.umf!==v)S.et=v==='ein'?1:Math.max(2,S.et);S[k]=v}zeig()});
$('rf').addEventListener('keydown',e=>{const b=e.target.closest('[role=radio]'),d=pfeil(e);if(!b||!d)return;e.preventDefault();const o=[...b.parentNode.children],n=o[(o.indexOf(b)+d+o.length)%o.length];n.click();n.focus()});
$('rf').addEventListener('change',e=>{if(e.target.id.startsWith('z-'))setz(e.target.id.slice(2),e.target.value)});
$('rf').addEventListener('focusin',e=>{if(e.target.matches('input'))e.target.select()});
const von=()=>Object.keys(LEI).find(k=>'#'+LEI[k].h===location.hash);
addEventListener('hashchange',()=>{const l=von();if(l&&l!==S.l){S.l=l;form()}});
S.l=von()||'frp';form();
/* Preisleiste auf dem Handy, solange das Ergebnis nicht zu sehen ist */
if('IntersectionObserver'in window){let a=true,b=false;const up=()=>$('mb').classList.toggle('an',b&&!a);new IntersectionObserver(x=>{a=x[0].isIntersecting||x[0].boundingClientRect.top<0;up()}).observe($('pr'));new IntersectionObserver(x=>{b=x[0].isIntersecting;up()}).observe($('rf'))}
/* Anfrage */
$('af').onsubmit=e=>{e.preventDefault();const v=i=>$(i).value.trim(),bad=[],set=(i,m)=>{$('e-'+i).textContent=m;$('a-'+i).setAttribute('aria-invalid','true');bad.push(i)};
 ['name','mail','ds'].forEach(i=>{$('e-'+i).textContent='';$('a-'+i).removeAttribute('aria-invalid')});if($('a-web').value)return;
 if(v('a-name').length<2)set('name','Bitte geben Sie Ihren Namen an.');if(!/^[^\s@<>,;"]+@[^\s@<>,;".]+(\.[^\s@<>,;".]+)*\.[^\s@<>,;".]{2,}$/.test(v('a-mail')))set('mail','Bitte prüfen Sie Ihre E-Mail-Adresse, z. B. name@firma.de.');if(!$('a-ds').checked)set('ds','Bitte bestätigen Sie die Datenschutzhinweise.');
 if(bad.length){$('a-'+bad[0]).focus();return}
 const T=['Anfrage aus dem Preisrechner','',`Name: ${v('a-name')}`];if(v('a-firma'))T.push(`Unternehmen: ${v('a-firma')}`);T.push(`E-Mail: ${v('a-mail')}`);if(v('a-tel'))T.push(`Telefon: ${v('a-tel')}`);if(v('a-ort'))T.push(`Ort des Gebäudes: ${v('a-ort')}`);T.push('',...fuerMail());if(v('a-msg'))T.push('','Nachricht:',v('a-msg'));
 const b=$('as'),t=b.innerHTML,nm=v('a-name');b.disabled=true;b.textContent='Wird gesendet …';$('ae').hidden=true;
 fetch('/api/anfrage',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:nm,email:v('a-mail'),firma:v('a-firma'),telefon:v('a-tel'),leistung:LEI[S.l].sv,quelle:'Webseite · Preisrechner',text:T.join('\n'),web:$('a-web').value})})
 .then(r=>{if(!r.ok)throw r;$('af').hidden=true;const d=$('ad');d.hidden=false;d.innerHTML=`<h3>Vielen Dank, ${esc(nm)}.</h3><p>Ihre Anfrage ist bei uns eingegangen. Wir melden uns mit einem Angebot bei Ihnen.</p>`;d.focus()})
 .catch(()=>{$('ae').hidden=false}).finally(()=>{b.disabled=false;b.innerHTML=t})};
