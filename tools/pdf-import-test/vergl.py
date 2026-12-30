import pymupdf,sys,glob,os,subprocess,io
from PIL import Image,ImageChops
import numpy as np
A=sys.argv[1:]
for q in A:
  a,b=q.split('=');X=pymupdf.open(a);Y=pymupdf.open(b);W=[]
  for i in range(len(X)):
    for r in('mupdf','poppler'):
      s=1600/max(X[i].rect.width,X[i].rect.height)
      if r=='mupdf': I=[Image.frombytes('RGB',(p.width,p.height),p.samples) for p in(d[i].get_pixmap(matrix=pymupdf.Matrix(s,s),annots=False) for d in(X,Y))]
      else:
        if i>4: continue
        I=[]
        for f in(a,b): I.append(Image.open(io.BytesIO(subprocess.run(['pdftoppm','-cropbox','-f',str(i+1),'-l',str(i+1),'-scale-to','1600','-png',f],capture_output=True).stdout)).convert('RGB'))
      if I[0].size!=I[1].size: I[1]=I[1].resize(I[0].size)
      D=np.asarray(ImageChops.difference(*I)).max(2);W.append((r,i+1,round(float((D>40).mean()*100),3),int(D.max())))
  bad=[w for w in W if w[2]>.05];print(os.path.basename(b),'Seiten',len(X),'max. Abweichung',max(w[2] for w in W),'% ; auffällig:',bad[:6])
