import pymupdf
from PIL import Image,ImageChops
import numpy as np
def im(f,s=1.4): p=pymupdf.open(f)[0].get_pixmap(matrix=pymupdf.Matrix(s,s),annots=False);return Image.frombytes('RGB',(p.width,p.height),p.samples)
L=['synth.pdf','out/s0.pdf','out/s1.pdf','out/s2.pdf'];I=[im(x) for x in L];W=Image.new('RGB',(I[0].width*4,I[0].height))
for i,x in enumerate(I): W.paste(x,(i*I[0].width,0))
W.save('synth.png');print('synth ohne Filter gleich',ImageChops.difference(I[0],I[1]).getbbox())
for f in L: print(f,pymupdf.open(f)[0].get_text('words')and[(w[4],round(w[0],1)) for w in pymupdf.open(f)[0].get_text('words')])
o=np.asarray(im('/home/claude/vi/pdf/EG.pdf',3)).astype(int)
for f,m in(('out/e1.pdf','grün'),('out/e2.pdf','Schriftfeld/Legende'),('out/e3.pdf','rot')):
  n=np.asarray(im(f,3)).astype(int);D=np.abs(n-o).max(2)>30;g=(o[...,1]-o[...,0]>40);r=(o[...,0]-o[...,1]>40);y,x=np.where(D);print(f,m,'geändert %.2f%%'%(D.mean()*100),'davon vorher grün %.3f'%(g[D].mean()),'vorher rot %.3f'%(r[D].mean()),'Bereich mm',(x.min()/3*25.4/72).round(),(y.min()/3*25.4/72).round(),(x.max()/3*25.4/72).round(),(y.max()/3*25.4/72).round())
Image.fromarray(np.asarray(im('out/e1.pdf',2))).save('e1.png')
