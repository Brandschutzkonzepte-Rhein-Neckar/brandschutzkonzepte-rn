# Unabhängige Kontrolle der Kundenausgabe mit fremden Programmen (MuPDF, Poppler)
import pymupdf,glob,subprocess,sys,numpy as np
from PIL import Image
P='/home/claude/vi/pdf/';ok=n=0
for f in sorted(glob.glob('/tmp/vi/end_*_1.pdf')+glob.glob('/tmp/vi/end_*_0.pdf')):
  _,F,s,c=f.split('/')[-1][:-4].split('_');c=c=='1';d=pymupdf.open(f);g=d[0];o=pymupdf.open(P+F+'.pdf')[int(s)];r=o.rect;C=pymupdf.Rect(.12*r.width,.1*r.height,.7*r.width,.62*r.height) if c else r
  W=[w for w in g.get_text('words',clip=pymupdf.INFINITE_RECT())];raus=[w[4] for w in W if c and not pymupdf.Rect(w[:4]).intersects(C)]
  D=[p for p in g.get_drawings() if c and not(pymupdf.Rect(p['rect'])+(-1,-1,1,1)).intersects(C) ]
  roh=subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True,text=True).stdout;ow={w[4] for w in o.get_text('words') if len(w[4])>4 and not pymupdf.Rect(w[:4]).intersects(C)}-{w[4] for w in o.get_text('words',clip=C)};leck=[w for w in ow if w in roh.split()] if c else []
  m=pymupdf.Matrix(2,2);a,b=[(lambda q:np.asarray(Image.frombytes('RGB',(q.width,q.height),q.samples)).astype(int))(x.get_pixmap(matrix=m,clip=C,annots=False)) for x in(o,g)];h=min(a.shape[0],b.shape[0]);w=min(a.shape[1],b.shape[1]);ab=(np.abs(a[3:h-3,3:w-3]-b[3:h-3,3:w-3]).max(2)>70).mean()*100
  k=not raus and not D and not leck and ab<.02 and not any('/OCG' in d.xref_object(x) or '/Metadata' in d.xref_object(x) for x in range(1,d.xref_length()));ok+=k;n+=1
  print('OK  ' if k else 'FEHL',F,'S.'+str(int(s)+1),'Ausschnitt' if c else 'ganz','| Text außerhalb',len(raus),raus[:4],'Zeichnung außerhalb',len(D),'Wörter in Poppler',leck[:4],'| Bildabweichung %.4f %%'%ab)
print(ok,'von',n)
