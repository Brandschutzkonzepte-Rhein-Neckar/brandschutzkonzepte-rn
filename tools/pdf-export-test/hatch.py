import asyncio,re,subprocess,sys
from playwright.async_api import async_playwright
from PIL import Image
import numpy as np
X0,Y0,W,H=float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]);DPI=1200;K=DPI/25.4
pdf=sys.argv[1]
async def main():
  s=open('/tmp/vt/spike_A3q.svg').read().replace('font-family="LiberationSans"','font-family="Liberation Sans"')
  s=re.sub(r'viewBox="0 0 [\d.]+ [\d.]+" width="[\d.]+mm" height="[\d.]+mm"',f'viewBox="{X0} {Y0} {W} {H}" width="{W*K}px" height="{H*K}px"',s,count=1)
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=await b.new_page(viewport={'width':int(W*K),'height':int(H*K)})
    await pg.set_content('<html><body style="margin:0">'+s+'</body></html>');await pg.wait_for_timeout(500);await pg.screenshot(path='/tmp/vt/h_ref.png');await b.close()
asyncio.run(main())
subprocess.run(['pdftoppm','-r',str(DPI),'-f','1','-l','1','-x',str(int(X0*K)),'-y',str(int(Y0*K)),'-W',str(int(W*K)),'-H',str(int(H*K)),'-png','-singlefile',pdf,'/tmp/vt/h_pdf'])
a=Image.open('/tmp/vt/h_ref.png').convert('RGB');c=Image.open('/tmp/vt/h_pdf.png').convert('RGB').resize(a.size)
o=Image.new('RGB',(a.width*2+20,a.height),'blue');o.paste(a,(0,0));o.paste(c,(a.width+20,0));o.save('/tmp/vt/h_cmp.png')
# Anteil Strichpixel und mittlere Farbe der Strichpixel
for n,im in (('Editor/Browser',a),('PDF',c)):
  A=np.asarray(im).astype(int);m=(A.sum(2)<600)&(abs(A[:,:,0]-A[:,:,1])>40) if 'red' in sys.argv else (A.sum(2)<600)
  print(n,'Anteil Strich %.3f'%m.mean(),'Farbe',A[m].mean(0).round() if m.any() else None)
for n,im in (('Editor/Browser',a),('PDF',c)):
  A=np.asarray(im).astype(int);row=A[A.shape[0]//2];m=(row.sum(1)<600)&((abs(row[:,0]-row[:,1])>40) if 'red' in sys.argv else True)
  runs=[];cur=0
  for v in m:
    if v: cur+=1
    elif cur: runs.append(cur);cur=0
  starts=[i for i in range(1,len(m)) if m[i] and not m[i-1]]
  per=np.diff(starts).mean()/K if len(starts)>2 else None
  print(n,'Streifen in Zeile',len(runs),'Abstand waagrecht %.3f mm'%per if per else '', 'Streifenbreite waagrecht %.3f mm'%(np.mean(runs)/K) if runs else '')
