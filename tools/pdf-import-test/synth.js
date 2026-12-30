const fs=require('fs');globalThis.PDFLib=require('pdf-lib');require('/home/claude/brandschutzkonzepte-rn/dashboard/lib/pdf/vplan.js');const V=VPlan;(async()=>{const go=async(f,o,c)=>{const d=await V.laden(fs.readFileSync(f)),R=V.lesen(d,d.getPage(0)),F=await V.filtern(d,0,R,typeof c=='function'?c(R):c);fs.writeFileSync(o,F.bytes);return[R,F]};
let[R]=await go('synth.pdf','out/s0.pdf',{});console.log(R.art,R.warn,R.LAY,R.EL.map(e=>e.i+e.k+(e.f||'')+(e.s||'')+(e.l>=0?'@'+e.l:'')).join(' '));
let r=await go('synth.pdf','out/s1.pdf',{far:['F#ff0000','T#ff0000']});console.log('rot weg, Rest unsichtbar statt entfernt:',r[1].rest);
await go('synth.pdf','out/s2.pdf',{far:['L#000000','L#00ff00'],leb:['Sichtbar'],lan:['Versteckt']});
await go('/home/claude/vi/pdf/EG.pdf','out/e1.pdf',{far:['F#00a851']});
await go('/home/claude/vi/pdf/EG.pdf','out/e2.pdf',{ber:[{r:[334,5,419,250]},{r:[0,251.9,420,297]}]});
await go('/home/claude/vi/pdf/EG.pdf','out/e3.pdf',R=>({far:['F#f50000','L#f50000'],an:R.EL.filter(e=>e.s=='#f50000'&&e.b[2]-e.b[0]>5&&e.b[1]>60).map(e=>e.i)}));
})()
