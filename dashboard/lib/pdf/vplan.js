/* Vektor-Hintergrund aus PDF (Aufgabe 1.2). Braucht pdf-lib (PDFLib). Läuft vollständig im Browser.
   Grundsatz: Das Original-PDF bleibt unverändert. Es wird nicht in Zeichnungsobjekte umgewandelt, sondern nur gelesen:
   - lesen():   Seite auswerten. Jede sichtbare Zeichenanweisung bekommt eine laufende Nummer, Farbe, Ebene und Lage (mm auf dem angezeigten Blatt, Ursprung oben links).
   - filtern(): neue einseitige PDF-Fassung, in der ausgeblendete Anweisungen fehlen. Alles andere bleibt Byte für Byte gleich.
   - einbetten(): gefilterte Seite als Vektor-Objekt unter eine Seite des Export-PDFs legen.
   VERSION gehört zur Nummerierung. Ändert sich die Zählweise, muss sie erhöht werden, sonst passen gespeicherte Einzelauswahlen nicht mehr. */
(function(G){'use strict';
const VERSION=1,MM=25.4/72;
const mul=(a,b)=>[a[0]*b[0]+a[2]*b[1],a[1]*b[0]+a[3]*b[1],a[0]*b[2]+a[2]*b[3],a[1]*b[2]+a[3]*b[3],a[0]*b[4]+a[2]*b[5]+a[4],a[1]*b[4]+a[3]*b[5]+a[5]];
const L=()=>G.PDFLib;
class VErr extends Error{constructor(code,msg){super(msg);this.code=code}}
/* ---- Zerleger für Inhaltsströme ---- */
const WS=new Uint8Array(256),DL=new Uint8Array(256);[0,9,10,12,13,32].forEach(c=>WS[c]=1);for(const c of'()<>[]{}/%')DL[c.charCodeAt(0)]=1;
const latin=(u,a,b)=>{let s='';for(let i=a;i<b;i++)s+=String.fromCharCode(u[i]);return s};
function* ops(u){let p=0,N=u.length,A=[],s0=-1,bad=0;
 const val=()=>{ /* ein Wert ab p; undefined = Operator */
  const c=u[p];
  if(c==47){let q=++p;while(p<N&&!WS[u[p]]&&!DL[u[p]])p++;let n=latin(u,q,p);if(n.includes('#'))n=n.replace(/#([0-9a-f]{2})/gi,(_,h)=>String.fromCharCode(parseInt(h,16)));return{n}}
  if(c==40){const q=++p,B=[];let d=1;while(p<N){let ch=u[p++];if(ch==92){ch=u[p++];if(ch==110)B.push(10);else if(ch==114)B.push(13);else if(ch==116)B.push(9);else if(ch==98)B.push(8);else if(ch==102)B.push(12);else if(ch>=48&&ch<56){let v=ch-48;for(let k=0;k<2&&u[p]>=48&&u[p]<56;k++)v=v*8+u[p++]-48;B.push(v&255)}else if(ch==13){if(u[p]==10)p++}else if(ch!=10)B.push(ch);continue}if(ch==40)d++;else if(ch==41&&!--d)break;B.push(ch)}return{b:B}}
  if(c==60&&u[p+1]==60){p+=2;const D={};for(;;){skip();if(p>=N)break;if(u[p]==62&&u[p+1]==62){p+=2;break}const k=val();skip();const v=val();if(!k||k.n===undefined){bad++;if(k===undefined&&v===undefined){p++}continue}D[k.n]=v}return{d:D}}
  if(c==60){p++;const B=[];let h=-1;while(p<N&&u[p]!=62){const v=parseInt(String.fromCharCode(u[p++]),16);if(v!=v)continue;if(h<0)h=v;else{B.push(h*16+v);h=-1}}p++;if(h>=0)B.push(h*16);return{b:B}}
  if(c==91){p++;const R=[];for(;;){skip();if(p>=N)break;if(u[p]==93){p++;break}const v=val();if(v===undefined){bad++;kw()}else R.push(v)}return R}
  if((c>=48&&c<58)||c==45||c==43||c==46){const q=p++;let e=0;while(p<N&&((u[p]>=48&&u[p]<58)||u[p]==46||u[p]==45)){p++}const v=parseFloat(latin(u,q,p));return v==v?v:0}
  return undefined};
 const kw=()=>{const q=p;while(p<N&&!WS[u[p]]&&!DL[u[p]])p++;if(p==q)p++;return latin(u,q,p)};
 const skip=()=>{while(p<N){if(WS[u[p]])p++;else if(u[p]==37){while(p<N&&u[p]!=10&&u[p]!=13)p++}else break}};
 for(;;){skip();if(p>=N)break;const at=p;if(s0<0)s0=at;const v=val();if(v!==undefined){A.push(v);continue}
  const o=kw();if(o=='true'||o=='false'||o=='null'){A.push(o=='true');continue}
  if(o=='BI'){const D={};for(;;){skip();if(p>=N)break;if(u[p]==73&&u[p+1]==68&&(WS[u[p+2]]||p+2>=N)){p+=3;break}const k=val();skip();const w=val();if(k===undefined||k.n===undefined){bad++;p++;continue}D[k.n]=w}
   /* Ende der Bilddaten: „EI“ zwischen Leerzeichen, danach muss wieder lesbarer Inhalt folgen */
   let f=-1;for(let i=p;i<N-1;i++)if(u[i]==69&&u[i+1]==73&&(i==p||WS[u[i-1]])&&(i+2>=N||WS[u[i+2]])){let ok=1;for(let j=i+2;j<Math.min(N,i+14);j++)if(u[j]>126||(u[j]<32&&!WS[u[j]])){ok=0;break}if(ok){f=i;break}}
   if(f<0)throw new VErr('inhalt','Eingebettetes Bild ohne Ende');p=f+2;yield{o:'BI',a:[D],s:s0,e:p,q:at};A=[];s0=-1;continue}
  yield{o,a:A,s:s0,e:p,q:at};A=[];s0=-1}
 if(bad)yield{o:'!',a:[bad],s:N,e:N,q:N}}
/* ---- Farben ---- */
const h2=v=>Math.max(0,Math.min(255,Math.round(v*255))).toString(16).padStart(2,'0'),rgb=(r,g,b)=>'#'+h2(r)+h2(g)+h2(b),cmyk=(c,m,y,k)=>rgb((1-c)*(1-k),(1-m)*(1-k),(1-y)*(1-k));
/* ---- Seite lesen ---- */
async function laden(bytes){const P=L();let doc;try{doc=await P.PDFDocument.load(bytes,{ignoreEncryption:true,updateMetadata:false,throwOnInvalidObject:false})}catch(e){throw new VErr('defekt','Die PDF-Datei ist beschädigt oder kein gültiges PDF.')}
 if(doc.isEncrypted)throw new VErr('verschluesselt','Die PDF-Datei ist verschlüsselt oder mit Rechten geschützt.');return doc}
const nm=x=>x&&x.decodeText?x.decodeText():x&&x.asString?x.asString().slice(1):'';
const num=x=>x&&x.asNumber?x.asNumber():0;
const strm=(ctx,s)=>{const P=L();if(s instanceof P.PDFRawStream){try{return P.decodePDFRawStream(s).decode()}catch(e){throw new VErr('filter','Der Inhalt der Seite ist mit einem nicht unterstützten Verfahren gepackt.')}}if(s&&s.getUnencodedContents)return s.getUnencodedContents();if(s&&s.getContents)return s.getContents();throw new VErr('inhalt','Seiteninhalt nicht lesbar')};
function inhalt(doc,node){const P=L(),ctx=doc.context,c=node.Contents(),A=[];if(!c)return new Uint8Array(0);const add=s=>{const x=ctx.lookup(s);if(x)A.push(strm(ctx,x))};if(c instanceof P.PDFArray)for(let i=0;i<c.size();i++)add(c.get(i));else add(c);
 const n=A.reduce((s,x)=>s+x.length+1,0),o=new Uint8Array(n);let q=0;A.forEach(x=>{o.set(x,q);q+=x.length;o[q++]=10});return o}
/* angezeigte Seite: Größe in mm und Matrix PDF-Punkte -> mm (oben links) */
function blatt(page){const b=page.getCropBox(),m=page.getMediaBox(),x0=Math.max(b.x,m.x),y0=Math.max(b.y,m.y),x1=Math.min(b.x+b.width,m.x+m.width),y1=Math.min(b.y+b.height,m.y+m.height),r=((page.getRotation().angle%360)+360)%360,uu=num(page.node.lookup(L().PDFName.of('UserUnit')))||1,k=MM*uu,w=(x1-x0)*k,h=(y1-y0)*k;
 const M=r==90?[0,k,k,0,-y0*k,-x0*k]:r==180?[-k,0,0,k,x1*k,-y0*k]:r==270?[0,-k,-k,0,y1*k,x1*k]:[k,0,0,-k,-x0*k,y1*k];return{w:r%180?h:w,h:r%180?w:h,m:M,box:[x0,y0,x1,y1],rot:r,uu}}
/* Ebenen mit Sichtbarkeit laut Voreinstellung */
function ebenen(doc){const P=L(),N=P.PDFName,cat=doc.catalog,oc=cat.lookup(N.of('OCProperties')),E=[],by=new Map();if(!(oc instanceof P.PDFDict))return{E,by};const D=oc.lookup(N.of('D')),off=new Set(),on=new Set(),base=D instanceof P.PDFDict?nm(D.lookup(N.of('BaseState'))):'';const set=(k,s)=>{const a=D instanceof P.PDFDict&&D.lookup(N.of(k));if(a instanceof P.PDFArray)for(let i=0;i<a.size();i++)s.add(String(a.get(i)))};set('OFF',off);set('ON',on);
 const g=oc.lookup(N.of('OCGs'));if(g instanceof P.PDFArray)for(let i=0;i<g.size();i++){const r=g.get(i),d=doc.context.lookup(r);if(!(d instanceof P.PDFDict))continue;const n=d.lookup(N.of('Name')),k=String(r);by.set(k,E.length);E.push({name:n&&n.decodeText?n.decodeText():'Ebene '+(i+1),aus:off.has(k)||(base=='OFF'&&!on.has(k)),n:0})}return{E,by}}
function lesen(doc,page){const P=L(),N=P.PDFName,ctx=doc.context,B=blatt(page),{E:LAY,by}=ebenen(doc),EL=[],W=new Map(),H=[];const warn=(k,t)=>W.set(k,{t,n:(W.get(k)?.n||0)+1});
 const dget=(d,k)=>d instanceof P.PDFDict?d.lookup(N.of(k)):undefined,raw=(d,k)=>d instanceof P.PDFDict?d.get(N.of(k)):undefined;
 const layOf=(ref)=>{if(!ref)return-1;const k=String(ref);if(by.has(k))return by.get(k);const d=ctx.lookup(ref);if(!(d instanceof P.PDFDict))return-1;if(nm(dget(d,'Type'))=='OCMD'){let g=raw(d,'OCGs');const arr=ctx.lookup(g);const R=arr instanceof P.PDFArray?arr.asArray():g?[g]:[];const I=R.map(x=>by.get(String(x))).filter(x=>x!=null);if(dget(d,'VE')||(I.length>1&&!/^(AnyOn)?$/.test(nm(dget(d,'P')))))warn('ocmd','Ebenen mit zusammengesetzten Sichtbarkeitsregeln: Sichtbarkeit bitte prüfen');const v=I.find(x=>!LAY[x].aus);return v!=null?v:I.length?I[0]:-1}return-1};
 /* Schrift: Zeichenbreiten, damit ausgeblendeter Text wirklich entfernt werden kann */
 const FC=new Map(),font=(res,name)=>{const r=raw(dget(res,'Font'),name),k=String(r||'?'+name);if(FC.has(k))return FC.get(k);const f=ctx.lookup(r),o={ok:false,by:1,w:()=>.5,k:.001};FC.set(k,o);if(!(f instanceof P.PDFDict))return o;const st=nm(dget(f,'Subtype'));
  const emb=d=>{const fd=dget(d,'FontDescriptor');return!!(fd&&(raw(fd,'FontFile')||raw(fd,'FontFile2')||raw(fd,'FontFile3')))};
  if(st=='Type0'){const df=dget(f,'DescendantFonts'),c=df&&ctx.lookup(df.get(0));o.by=2;const enc=dget(f,'Encoding'),en=enc instanceof P.PDFName?nm(enc):'';if(c){if(!emb(c))H.push(nm(dget(f,'BaseFont')));const T=new Map(),wa=dget(c,'W'),dw=raw(c,'DW')?num(dget(c,'DW')):1000;if(wa instanceof P.PDFArray)for(let i=0;i<wa.size();){const a=num(wa.lookup(i)),x=wa.lookup(i+1);if(x instanceof P.PDFArray){for(let j=0;j<x.size();j++)T.set(a+j,num(x.lookup(j)));i+=2}else{const z=num(wa.lookup(i+2));for(let q=a;q<=num(x);q++)T.set(q,z);i+=3}}o.w=v=>T.has(v)?T.get(v)/1000:dw/1000;o.ok=en=='Identity-H'}return o}
  const wa=dget(f,'Widths'),fc=num(dget(f,'FirstChar'));if(st!='Type3'&&!emb(f))H.push(nm(dget(f,'BaseFont')));let k3=.001;if(st=='Type3'){const fm=dget(f,'FontMatrix');if(fm)k3=num(fm.lookup(0))}
  if(wa instanceof P.PDFArray){const w=wa.asArray().map(x=>num(ctx.lookup(x))*k3),fd=dget(f,'FontDescriptor'),mw=fd?num(dget(fd,'MissingWidth'))*k3:0;o.w=v=>w[v-fc]??mw;o.ok=true}return o};
 const csOf=(res,name)=>{if(/^(DeviceGray|G|CalGray)$/.test(name))return{t:'g'};if(/^(DeviceRGB|RGB|CalRGB)$/.test(name))return{t:'rgb'};if(/^(DeviceCMYK|CMYK)$/.test(name))return{t:'cmyk'};if(name=='Pattern')return{t:'pat'};return csObj(dget(dget(res,'ColorSpace'),name))};
 const csObj=c=>{if(c instanceof P.PDFName)return csOf(null,nm(c));if(!(c instanceof P.PDFArray))return{t:'?'};const t=nm(c.lookup(0));if(t=='ICCBased'){const s=c.lookup(1),n=num(s&&s.dict&&s.dict.lookup(N.of('N')));return{t:n==1?'g':n==4?'cmyk':'rgb'}}if(t=='CalRGB')return{t:'rgb'};if(t=='CalGray')return{t:'g'};if(t=='Pattern')return{t:'pat'};if(t=='Separation')return{t:'sep',n:nm(c.lookup(1)),alt:csObj(c.lookup(2)),fn:c.lookup(3)};if(t=='Lab')return{t:'lab'};return{t:'?',n:t}};
 const colOf=(cs,a)=>{const v=a.filter(x=>typeof x=='number');if(cs.t=='pat'||a.some(x=>x&&x.n!==undefined))return'Muster';if(cs.t=='g')return rgb(v[0],v[0],v[0]);if(cs.t=='rgb')return rgb(v[0],v[1],v[2]);if(cs.t=='cmyk')return cmyk(v[0],v[1],v[2],v[3]);
  if(cs.t=='sep'){const f=cs.fn&&(cs.fn.dict||cs.fn);if(f instanceof P.PDFDict&&num(dget(f,'FunctionType'))==2){const c0=dget(f,'C0'),c1=dget(f,'C1');if(c1){const A=c1.asArray().map((x,i)=>{const z=c0?num(ctx.lookup(c0.get(i))):0;return z+(num(ctx.lookup(x))-z)*v[0]});return colOf(cs.alt,A)}}return'Sonderfarbe '+cs.n}
  if(cs.t=='lab')return rgb(v[0]/100,v[0]/100,v[0]/100);return'Sonstige'};
 function lauf(u,res,lay0,tiefe,S0){ /* gibt die Schnittstellen dieses Stroms zurück; Gruppen erben den Zustand des Aufrufers */
  const C=[];let S=S0||{m:B.m,f:'#000000',s:'#000000',fc:{t:'g'},sc:{t:'g'},w:1,F:null,fs:0,tc:0,tw:0,th:1,ts:0,tr:0,tl:0,cl:null},st=[],mc=[],path=null,ps=-1,clip=false,cx=0,cy=0,sx=0,sy=0,tm=null,lm=null;
  const pt=(x,y)=>{const m=S.m;return[m[0]*x+m[2]*y+m[4],m[1]*x+m[3]*y+m[5]]},cur=()=>{for(let i=mc.length-1;i>=0;i--)if(mc[i]>=0)return mc[i];return lay0};
  const bb=P=>{let a=1e9,b=1e9,c=-1e9,d=-1e9;for(let i=0;i<P.length;i+=2){const x=P[i],y=P[i+1];if(x!=x)continue;if(x<a)a=x;if(x>c)c=x;if(y<b)b=y;if(y>d)d=y}return[a,b,c,d]},ist=(a,b)=>b?[Math.max(a[0],b[0]),Math.max(a[1],b[1]),Math.min(a[2],b[2]),Math.min(a[3],b[3])]:a;
  const push=(k,b,x,cut)=>{const l=cur(),g=S.w*Math.hypot(S.m[0],S.m[1])/(MM*B.uu)*MM*B.uu,e={i:EL.length,k,b:ist(b,S.cl),l,...x};if(k=='p'&&x.s!=null)e.w=g;if(e.b[2]<e.b[0]-g-.01||e.b[3]<e.b[1]-g-.01||e.b[2]<-.01||e.b[3]<-.01||e.b[0]>B.w+.01||e.b[1]>B.h+.01)e.x=1;EL.push(e);if(l>=0)LAY[l].n++;C.push({i:e.i,...cut});return e};
  const quad=(x0,y0,x1,y1)=>{const q=[pt(x0,y0),pt(x1,y0),pt(x1,y1),pt(x0,y1)];return[...q[0],...q[1],...q[2],...q[3],...q[0]]};
  const show=(op,arr,vor)=>{if(!tm){warn('text','Text außerhalb eines Textblocks');return}const F=S.F||{w:()=>.5,by:1,ok:false};let adv=0;for(const x of arr){if(typeof x=='number'){adv-=x/1000*S.fs;continue}const b=x&&x.b||[];for(let i=0;i<b.length;i+=F.by){const c=F.by==2?b[i]*256+(b[i+1]||0):b[i];adv+=F.w(c)*S.fs+S.tc+(F.by==1&&c==32?S.tw:0)}}const T=mul(S.m,mul(tm,[S.th,0,0,1,0,S.ts])),q=(x,y)=>[T[0]*x+T[2]*y+T[4],T[1]*x+T[3]*y+T[5]],a=-.22*S.fs,c=.78*S.fs,P=[...q(0,a),...q(adv,a),...q(adv,c),...q(0,c),...q(0,a)];
   push('t',bb(P),{f:S.tr%4==1?S.s:S.f,P,...(S.tr%4==3?{x:1}:{})},{t:1,s:op.s,e:op.e,vor,adv,ok:F.ok&&S.fs!=0,fs:S.fs,tr:S.tr});if(S.fs)tm=mul(tm,[1,0,0,1,adv*S.th,0])};
  for(const op of ops(u)){const a=op.a;switch(op.o){
   case'q':st.push({...S});break;case'Q':if(st.length)S=st.pop();else warn('gq','Unausgeglichene Zustandsklammern');break;
   case'cm':if(a.length>=6)S.m=mul(S.m,a);break;case'w':S.w=a[0]||0;break;
   case'm':if(!path){path=[];ps=op.s}if(path.length)path.push(NaN,NaN);sx=cx=a[0];sy=cy=a[1];path.push(...pt(cx,cy));break;
   case'l':if(!path){path=[];ps=op.s}cx=a[0];cy=a[1];path.push(...pt(cx,cy));break;
   case'c':case'v':case'y':{if(!path){path=[];ps=op.s}const[x1,y1,x2,y2,x3,y3]=op.o=='c'?a:op.o=='v'?[cx,cy,...a]:[a[0],a[1],a[2],a[3],a[2],a[3]];for(let i=1;i<=8;i++){const t=i/8,r=1-t;path.push(...pt(r*r*r*cx+3*r*r*t*x1+3*r*t*t*x2+t*t*t*x3,r*r*r*cy+3*r*r*t*y1+3*r*t*t*y2+t*t*t*y3))}cx=x3;cy=y3;break}
   case'h':if(path){cx=sx;cy=sy;path.push(...pt(cx,cy))}break;
   case're':{if(!path){path=[];ps=op.s}if(path.length)path.push(NaN,NaN);const[x,y,w,h]=a;path.push(...quad(x,y,x+w,y+h));sx=cx=x;sy=cy=y;break}
   case'W':case'W*':clip=true;break;
   case'n':if(clip&&path&&path.length)S.cl=ist(bb(path),S.cl);path=null;clip=false;break;
   case'f':case'F':case'f*':case'S':case's':case'B':case'B*':case'b':case'b*':{if(path){if(/[sb]/.test(op.o))path.push(...pt(sx,sy));const fi=/[fFbB]/.test(op.o),sr=/[sSbB]/.test(op.o);push('p',bb(path),{f:fi?S.f:null,s:sr?S.s:null,P:path},{p:1,ps,s:op.s,e:op.e,o:op.o,clip});if(clip)S.cl=ist(bb(path),S.cl)}path=null;clip=false;break}
   case'g':S.fc={t:'g'};S.f=colOf(S.fc,a);break;case'G':S.sc={t:'g'};S.s=colOf(S.sc,a);break;case'rg':S.fc={t:'rgb'};S.f=colOf(S.fc,a);break;case'RG':S.sc={t:'rgb'};S.s=colOf(S.sc,a);break;case'k':S.fc={t:'cmyk'};S.f=colOf(S.fc,a);break;case'K':S.sc={t:'cmyk'};S.s=colOf(S.sc,a);break;
   case'cs':S.fc=csOf(res,a[0]&&a[0].n);S.f=S.fc.t=='cmyk'||/^(g|rgb)$/.test(S.fc.t)?'#000000':S.fc.t=='sep'?colOf(S.fc,[1]):'Muster';break;case'CS':S.sc=csOf(res,a[0]&&a[0].n);S.s=S.sc.t=='sep'?colOf(S.sc,[1]):S.sc.t=='pat'?'Muster':'#000000';break;
   case'sc':case'scn':S.f=colOf(S.fc,a);break;case'SC':case'SCN':S.s=colOf(S.sc,a);break;
   case'gs':{const g=dget(dget(res,'ExtGState'),a[0]&&a[0].n);if(g){const w=raw(g,'LW');if(w)S.w=num(ctx.lookup(w));if(raw(g,'Font'))warn('gsf','Schriftwahl über Grafikzustand: Textlage kann ungenau sein')}break}
   case'BT':tm=[1,0,0,1,0,0];lm=tm;break;case'ET':tm=null;break;
   case'Tf':S.F=font(res,a[0]&&a[0].n);S.fs=a[1]||0;break;case'Tc':S.tc=a[0]||0;break;case'Tw':S.tw=a[0]||0;break;case'Tz':S.th=(a[0]??100)/100;break;case'TL':S.tl=a[0]||0;break;case'Ts':S.ts=a[0]||0;break;case'Tr':S.tr=a[0]||0;break;
   case'Td':if(tm){lm=mul(lm,[1,0,0,1,a[0],a[1]]);tm=lm}break;case'TD':if(tm){S.tl=-a[1];lm=mul(lm,[1,0,0,1,a[0],a[1]]);tm=lm}break;case'Tm':if(tm&&a.length>=6){lm=a.slice(0,6);tm=lm}break;case'T*':if(tm){lm=mul(lm,[1,0,0,1,0,-S.tl]);tm=lm}break;
   case'Tj':show(op,[a[0]],'');break;case'TJ':show(op,Array.isArray(a[0])?a[0]:[],'');break;
   case"'":if(tm){lm=mul(lm,[1,0,0,1,0,-S.tl]);tm=lm}show(op,[a[0]],'T* ');break;
   case'"':S.tw=a[0]||0;S.tc=a[1]||0;if(tm){lm=mul(lm,[1,0,0,1,0,-S.tl]);tm=lm}show(op,[a[2]],`${S.tw} Tw ${S.tc} Tc T* `);break;
   case'BI':{const P_=quad(0,0,1,1);push('b',bb(P_),{P:P_},{d:1,s:op.s,e:op.e});break}
   case'sh':{const b=S.cl||[0,0,B.w,B.h];push('v',b,{f:'Verlauf',P:[b[0],b[1],b[2],b[1],b[2],b[3],b[0],b[3],b[0],b[1]]},{d:1,s:op.s,e:op.e});break}
   case'Do':{const xr=raw(dget(res,'XObject'),a[0]&&a[0].n),x=ctx.lookup(xr);if(!x||!x.dict){warn('xo','Fehlendes Objekt in der Datei');break}const d=x.dict,ty=nm(d.lookup(N.of('Subtype'))),ol=layOf(d.get(N.of('OC')));if(ol>=0)mc.push(ol);
     if(ty=='Image'){const P_=quad(0,0,1,1);push('b',bb(P_),{P:P_,px:[num(d.lookup(N.of('Width'))),num(d.lookup(N.of('Height')))]},{d:1,s:op.s,e:op.e})}
     else if(ty=='Form'&&tiefe<8){const fm=d.lookup(N.of('Matrix')),FM=fm?fm.asArray().map(z=>num(ctx.lookup(z))):[1,0,0,1,0,0],sv=S;S={...S,m:mul(S.m,FM)};const bx=d.lookup(N.of('BBox'));let cl=S.cl;if(bx){const q=bx.asArray().map(z=>num(ctx.lookup(z)));cl=ist(bb(quad(q[0],q[1],q[2],q[3])),S.cl)}
      const fr=d.lookup(N.of('Resources'))||res,von=EL.length,sub=lauf(strm(ctx,x),fr,cur(),tiefe+1,{...S,cl});C.push({form:x,ref:xr,name:a[0].n,s:op.s,e:op.e,von,bis:EL.length,...sub});S=sv}
     else if(ty=='Form')warn('tief','Sehr tief verschachtelte Gruppen bleiben unverändert sichtbar');
     else{warn('xo2','Nicht unterstützter Objekttyp '+ty);}
     if(ol>=0)mc.pop();break}
   case'BDC':{let l=-1;if(a[0]&&a[0].n=='OC'&&a[1]&&a[1].n!==undefined){l=layOf(raw(dget(res,'Properties'),a[1].n));C.push({oc:1,s:op.s,e:op.e})}mc.push(l);break}case'BMC':mc.push(-1);break;case'EMC':mc.pop();break;
   case'!':warn('syn','Unklare Stellen im Seiteninhalt');break;
   case'J':case'j':case'M':case'd':case'ri':case'i':case'MP':case'DP':case'BX':case'EX':case'd0':case'd1':break;
   default:warn('op','Unbekannte Anweisungen im Seiteninhalt')}}
  return{u,C,res}}
 const u=inhalt(doc,page.node),baum=lauf(u,page.node.Resources(),-1,0);
 const an=page.node.Annots(),na=an?an.size():0;if(na)warn('anm',`${na} ${na==1?'Anmerkung oder Formularfeld wird':'Anmerkungen oder Formularfelder werden'} nicht übernommen`);
 const hf=[...new Set(H)].map(s=>s.replace(/^[A-Z]{6}\+/,''));if(hf.length)warn('fnt','Nicht eingebettete Schriften ('+hf.slice(0,4).join(', ')+(hf.length>4?' …':'')+'): Die Darstellung hängt vom Gerät ab');
 const aus=LAY.filter(l=>l.aus&&l.n);if(aus.length)warn('aus',`Im Original ausgeschaltete Ebenen bleiben ausgeblendet: ${aus.slice(0,4).map(l=>l.name).join(', ')}${aus.length>4?' …':''}`);
 const nP=EL.filter(e=>e.k=='p'&&!e.x).length,nT=EL.filter(e=>e.k=='t'&&!e.x).length,IM=EL.filter(e=>e.k=='b'&&!e.x),fl=B.w*B.h,bi=Math.min(1,IM.reduce((s,e)=>s+Math.max(0,e.b[2]-e.b[0])*Math.max(0,e.b[3]-e.b[1]),0)/fl);
 const art=bi>.5&&nP<200?'raster':IM.length&&bi>.02?'gemischt':nP+nT?'vektor':IM.length?'raster':'leer';
 return{v:VERSION,B,EL,LAY,baum,warn:[...W.values()].map(w=>w.t),art,nP,nT,nB:IM.length,bild:bi}}
/* ---- Sichtbarkeit: 0 weg, 1 Füllung, 2 Linie, 3 beides. Reihenfolge: einzeln eingeblendet > einzeln ausgeblendet > Bereich > Farbe > Ebene ---- */
function maske(R,c){c=c||{};const an=new Set(c.an||[]),aus=new Set(c.aus||[]),far=new Set(c.far||[]),leb=new Set(c.leb||[]),lan=new Set(c.lan||[]),ber=c.ber||[],T=.06,M=new Uint8Array(R.EL.length);
 for(const e of R.EL){let v=e.k=='p'?(e.f!=null?1:0)|(e.s!=null?2:0):3;const l=e.l>=0?R.LAY[e.l]:null;
  if(an.has(e.i)){M[e.i]=v;continue}
  if(aus.has(e.i)||(l&&(l.aus?!lan.has(l.name):leb.has(l.name)))||ber.some(b=>b.t?e.b[2]>b.r[0]&&e.b[0]<b.r[2]&&e.b[3]>b.r[1]&&e.b[1]<b.r[3]:e.b[0]>=b.r[0]-T&&e.b[1]>=b.r[1]-T&&e.b[2]<=b.r[2]+T&&e.b[3]<=b.r[3]+T)){continue}
  if(far.size){if(e.k=='p'){if(v&1&&far.has('F'+e.f))v&=~1;if(v&2&&far.has('L'+e.s))v&=~2}else if(e.k=='t'){if(far.has('T'+e.f))v=0}else if(e.k=='b'){if(far.has('B'))v=0}else if(far.has('F'+e.f))v=0}
  M[e.i]=v}return M}
/* ---- Inhaltsstrom ohne die ausgeblendeten Anweisungen ---- */
const enc=s=>{const u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u};
const voll=e=>e.k=='p'?(e.f!=null?1:0)|(e.s!=null?2:0):3;
function schreiben(R,T,M,ctx,neu){const u=T.u,out=[];let p=0,rest=0;const cut=(a,b,t)=>{if(a>p)out.push(u.subarray(p,a));if(t)out.push(enc(t));p=b};
 for(const c of T.C){if(c.oc){cut(c.s,c.e,'/Ebene BMC');continue}
  if(c.form){let ch=false;for(let i=c.von;i<c.bis;i++)if(M[i]!=voll(R.EL[i])){ch=true;break}const oc=T_hatOC(c);if(!ch&&!oc)continue;let alle=c.bis>c.von;for(let i=c.von;i<c.bis;i++)if(M[i]){alle=false;break}if(alle){cut(c.s,c.e,'');continue}const r=schreiben(R,c,M,ctx,neu);rest+=r.rest;cut(c.s,c.e,neu(c,r.u,T));continue}
  const m=M[c.i],full=voll(R.EL[c.i]);if(m==full)continue;
  if(c.p){if(!m){if(c.clip)cut(c.s,c.e,'n');else cut(c.ps,c.e,'')}else{const o=c.o,h=/^b/.test(o)?'h ':'',st=/\*/.test(o)?'*':'';cut(c.s,c.e,m==2?h+'S':h+'f'+st)}}
  else if(c.t){if(c.tr>=4){cut(c.s,c.e,`7 Tr ${latin(u,c.s,c.e)} ${c.tr} Tr`);rest++}else if(c.ok)cut(c.s,c.e,`${c.vor}[${(-c.adv/c.fs*1000).toFixed(3)}] TJ`);else{cut(c.s,c.e,`3 Tr ${latin(u,c.s,c.e)} ${c.tr} Tr`);rest++}}
  else cut(c.s,c.e,'')}
 if(p<u.length)out.push(u.subarray(p));const n=out.reduce((s,x)=>s+x.length+1,0),o=new Uint8Array(n);let q=0;out.forEach(x=>{o.set(x,q);q+=x.length;o[q++]=32});return{u:o,rest}}
const T_hatOC=c=>c.C.some(x=>x.oc||(x.form&&T_hatOC(x)))||!!(c.form&&c.form.dict&&c.form.dict.get(L().PDFName.of('OC')));
/* Einseitiges PDF nur mit dem sichtbaren Inhalt. Rückgabe {bytes,rest}; rest = Texte, die nur unsichtbar statt entfernt sind */
async function filtern(doc,nr,R0,cfg){const P=L(),N=P.PDFName,out=await P.PDFDocument.create({updateMetadata:false}),[pg]=await out.copyPages(doc,[nr]);out.addPage(pg);['Annots','AA','Metadata','PieceInfo','Thumb','B','StructParents','Tabs'].forEach(k=>pg.node.delete(N.of(k)));
 const R=lesen(out,pg);if(R.EL.length!=R0.EL.length)throw new VErr('zaehlung','Interner Fehler: Elemente der Kopie passen nicht zum Original');
 R.LAY=R0.LAY;for(let i=0;i<R.EL.length;i++)R.EL[i].l=R0.EL[i].l;
 const M=maske(R0,cfg),ctx=out.context;let z=0;
 const neu=(c,u,T)=>{const d=c.form.dict.clone(ctx);['Length','Filter','DecodeParms','OC'].forEach(k=>d.delete(N.of(k)));const o={};d.entries().forEach(([k,v])=>o[k.asString().slice(1)]=v);const s=ctx.flateStream(u,o),ref=ctx.register(s);let xo=T.res.lookup(N.of('XObject'));const name='VP'+(++z);xo.set(N.of(name),ref);return`/${name} Do`};
 const r=schreiben(R,R.baum,M,ctx,neu);pg.node.set(N.of('Contents'),ctx.register(ctx.flateStream(r.u)));
 return{bytes:await out.save({useObjectStreams:false}),rest:r.rest,doc:out,B:R0.B}}
/* Gefilterte Seite unter Seite „ziel“ legen. lage: {x,y mm auf dem Blatt, k Faktor (1 = Originalgröße), cut:[x0,y0,x1,y1] mm im Original, op} */
async function einbetten(ziel,zNr,quelle,B,lage){const P=L(),N=P.PDFName,zp=ziel.getPage(zNr),ctx=ziel.context,[cp]=await ziel.copyPages(quelle,[0]),u=inhalt(ziel,cp.node),res=cp.node.Resources(),grp=cp.node.lookup(N.of('Group')),op=lage.op??1,H=zp.getHeight(),q=1/MM;
 const dict={Type:'XObject',Subtype:'Form',FormType:1,BBox:B.box.map(v=>P.PDFNumber.of(v))};if(res)dict.Resources=res;/* Transparenz: volle Deckkraft ohne eigene Gruppe (sonst zeichnen manche Programme Haarlinien blasser); der Farbraum der Originalseite gilt dann für die Zielseite */
 if(op<1)dict.Group=grp||ctx.obj({S:'Transparency'});else if(grp&&!zp.node.get(N.of('Group')))zp.node.set(N.of('Group'),grp);
 const ref=ctx.register(ctx.flateStream(u,dict)),[a,b,c,d]=lage.cut,k=lage.k,n=v=>(+v.toFixed(5)).toString();
 /* Seiten teilen sich im Export-PDF eine Ressourcenliste: Namen je Seite eindeutig, sonst überschreibt eine Seite die andere */
 zp.node.normalize();const R=zp.node.Resources();let xo=R.lookup(N.of('XObject'));if(!xo){xo=ctx.obj({});R.set(N.of('XObject'),xo)}xo.set(N.of('PlanHG'+zNr),ref);let gs='';if(op<1){let eg=R.lookup(N.of('ExtGState'));if(!eg){eg=ctx.obj({});R.set(N.of('ExtGState'),eg)}eg.set(N.of('PlanOp'+zNr),ctx.obj({ca:op,CA:op}));gs=`/PlanOp${zNr} gs `}
 const M=mul([q*k,0,0,-q*k,q*(lage.x-a*k),H-q*(lage.y-b*k)],B.m);
 const t=`q ${n(q*lage.x)} ${n(H-q*(lage.y+(d-b)*k))} ${n(q*(c-a)*k)} ${n(q*(d-b)*k)} re W n ${gs}${M.map(v=>(+v.toFixed(8)).toString()).join(' ')} cm /PlanHG${zNr} Do Q\n`;
 const s=ctx.register(ctx.stream(t)),alt=zp.node.get(N.of('Contents')),ar=ctx.obj([s]);const o=ctx.lookup(alt);if(o instanceof P.PDFArray)o.asArray().forEach(x=>ar.push(x));else if(alt)ar.push(alt);zp.node.set(N.of('Contents'),ar)}
/* Treffer unter einem Punkt (mm), oberstes zuerst */
function treffer(R,M,x,y,tol){const hit=[];for(let j=R.EL.length-1;j>=0;j--){const e=R.EL[j];if(e.x||(M&&!M[j])||x<e.b[0]-tol||x>e.b[2]+tol||y<e.b[1]-tol||y>e.b[3]+tol)continue;const P=e.P;if(e.k!='p'){hit.push(e);continue}
  let inn=false,nah=1e9;for(let i=0,sx=P[0],sy=P[1];i+3<P.length;i+=2){const ax=P[i],ay=P[i+1],bx=P[i+2],by=P[i+3];if(ax!=ax){sx=bx;sy=by;continue}if(bx!=bx)continue;const dx=bx-ax,dy=by-ay,l=dx*dx+dy*dy,t=l?Math.max(0,Math.min(1,((x-ax)*dx+(y-ay)*dy)/l)):0;nah=Math.min(nah,Math.hypot(ax+t*dx-x,ay+t*dy-y));if((ay>y)!=(by>y)&&x<(bx-ax)*(y-ay)/(by-ay)+ax)inn=!inn}
  if(nah<=tol+(e.w||0)/2||(e.f!=null&&inn))hit.push(e)}return hit}
/* Farbliste mit Anzahl */
function farben(R){const F=new Map(),add=(k,c,t)=>{const o=F.get(k)||{k,c,t,n:0};o.n++;F.set(k,o)};for(const e of R.EL){if(e.x)continue;if(e.k=='p'){if(e.f!=null)add('F'+e.f,e.f,'Fläche');if(e.s!=null)add('L'+e.s,e.s,'Linie')}else if(e.k=='t')add('T'+e.f,e.f,'Text');else if(e.k=='b')add('B','','Bild');else add('F'+e.f,e.f,'Verlauf')}return[...F.values()].sort((a,b)=>b.n-a.n)}
G.VPlan={VERSION,laden,lesen,maske,filtern,einbetten,treffer,farben,blatt,VErr,ops};
})(typeof window!='undefined'?window:globalThis);
