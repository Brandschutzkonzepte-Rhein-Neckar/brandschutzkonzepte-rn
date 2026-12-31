/* Dateianhänge für die Formulare. Die Dateien gehen direkt in den geschützten Speicher (Supabase, Frankfurt), nicht über die Webseite. */
(()=>{
const URL_='https://nljozjjggxmislalmuvf.supabase.co/functions/v1/anhang',KEY='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5sam96ampnZ3htaXNsYWxtdXZmIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTgyMTg1MjYsImV4cCI6MjExMzc5NDUyNn0.f1XFIX-hvgbpdgIu97R41B3o0nPgN8GTqC4GIkOWxTY';
const ART=['pdf','dwg','dxf','ifc','jpg','jpeg','png','webp','heic','heif','tif','tiff','docx','xlsx'],MB=1048576,MAX=10,EIN=25,GES=60;
const TYP={pdf:'application/pdf',jpg:'image/jpeg',jpeg:'image/jpeg',png:'image/png',webp:'image/webp',heic:'image/heic',heif:'image/heif',tif:'image/tiff',tiff:'image/tiff',docx:'application/vnd.openxmlformats-officedocument.wordprocessingml.document',xlsx:'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'};
const ext=n=>(n.match(/\.([a-z0-9]+)$/i)||['',''])[1].toLowerCase(),gr=b=>b<MB?Math.max(1,Math.round(b/1024))+' KB':(b/MB).toLocaleString('de-DE',{maximumFractionDigits:1})+' MB';
window.Anhang=el=>{
 let L=[],fertig=null,zu=false;
 el.innerHTML=`<div class="ah-z"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 11.5l-8.2 8.2a5 5 0 0 1-7.1-7.1l8.5-8.5a3.3 3.3 0 0 1 4.7 4.7l-8.4 8.4a1.7 1.7 0 0 1-2.4-2.4l7.7-7.6"/></svg><span><b>Dateien auswählen oder hierher ziehen</b><small>Grundrisse, Fotos oder Schreiben als PDF, DWG, DXF, IFC, Bild, Word oder Excel. Bis ${MAX} Dateien, je ${EIN} MB, zusammen ${GES} MB.</small></span><input type="file" multiple aria-label="Dateien anhängen" accept="${ART.map(x=>'.'+x).join(',')},image/*"></div><ul class="ah-l" aria-live="polite"></ul><span class="ah-e" role="alert"></span>`;
 const z=el.querySelector('.ah-z'),inp=el.querySelector('input'),ul=el.querySelector('ul'),er=el.querySelector('.ah-e');
 const zeig=()=>{ul.textContent='';L.forEach((f,i)=>{const li=document.createElement('li');li.innerHTML='<i></i><span></span><small></small><button type="button"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg></button><em></em>';li.children[0].textContent=ext(f.name).toUpperCase();li.children[1].textContent=f.name;li.children[2].textContent=gr(f.size);const b=li.children[3];b.setAttribute('aria-label',f.name+' entfernen');b.onclick=()=>{if(zu)return;L.splice(i,1);fertig=null;er.textContent='';zeig();inp.focus()};ul.append(li)})};
 const dazu=fs=>{if(zu)return;const m=[];for(const f of fs){
   if(!ART.includes(ext(f.name))){m.push(`„${f.name}“ hat ein Format, das wir hier nicht annehmen.`);continue}
   if(!f.size){m.push(`„${f.name}“ ist leer.`);continue}
   if(f.size>EIN*MB){m.push(`„${f.name}“ ist größer als ${EIN} MB.`);continue}
   if(L.some(x=>x.name===f.name&&x.size===f.size))continue;
   if(L.length>=MAX){m.push(`Mehr als ${MAX} Dateien sind nicht möglich.`);break}
   if(L.reduce((s,x)=>s+x.size,f.size)>GES*MB){m.push(`Mit „${f.name}“ wären es mehr als ${GES} MB.`);continue}
   L.push(f)}fertig=null;er.textContent=m.join(' ')+(m.length?' Größere oder andere Dateien können Sie uns per E-Mail senden.':'');zeig()};
 inp.onchange=()=>{dazu([...inp.files]);inp.value=''};
 ['dragenter','dragover'].forEach(k=>z.addEventListener(k,e=>{e.preventDefault();z.classList.add('ov')}));['dragleave','drop'].forEach(k=>z.addEventListener(k,e=>{e.preventDefault();z.classList.remove('ov')}));z.addEventListener('drop',e=>dazu([...e.dataTransfer.files]));
 const put=(u,f,i)=>new Promise((ja,nein)=>{const x=new XMLHttpRequest(),em=ul.children[i]&&ul.children[i].lastElementChild;x.open('PUT',u);x.setRequestHeader('Content-Type',TYP[ext(f.name)]||'application/octet-stream');x.upload.onprogress=e=>{if(em&&e.lengthComputable)em.style.width=e.loaded/e.total*100+'%'};x.onload=()=>{if(x.status<300){if(em)em.style.width='100%';ja()}else nein(new Error('upload '+x.status))};x.onerror=()=>nein(new Error('netz'));x.send(f)});
 return{
  get anzahl(){return L.length},
  /* lädt alles hoch und liefert den Textblock für die Anfrage; wirft bei Fehlern */
  async senden(){if(!L.length)return'';if(fertig)return fertig;zu=true;er.textContent='';
   try{const r=await fetch(URL_,{method:'POST',headers:{'Content-Type':'application/json',apikey:KEY,Authorization:'Bearer '+KEY},body:JSON.stringify({dateien:L.map(f=>({name:f.name,groesse:f.size}))})});if(!r.ok)throw new Error('anhang '+r.status);const j=await r.json();
    let n=0;const lauf=async()=>{while(n<L.length){const i=n++;await put(j.ziele[i],L[i],i)}};await Promise.all([lauf(),lauf(),lauf()]);
    return fertig=['Angehängte Dateien:',...L.map(f=>`– ${f.name.slice(0,120)} (${gr(f.size)})`),'Ablage: '+j.ablage].join('\n')}
   catch(e){ul.querySelectorAll('em').forEach(x=>x.style.width=0);er.textContent='Die Dateien konnten nicht hochgeladen werden. Bitte versuchen Sie es noch einmal oder entfernen Sie die Dateien und senden Sie sie uns per E-Mail.';e.anhang=1;throw e}
   finally{zu=false}},
  leeren(){L=[];fertig=null;er.textContent='';zeig()}}};
})();
