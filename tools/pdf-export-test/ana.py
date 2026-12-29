import pymupdf,sys,glob,json
MM=72/25.4
out={}
for f in sorted(glob.glob(sys.argv[1] if len(sys.argv)>1 else 'out_*.pdf')):
  d=pymupdf.open(f);pg=d[0];W,H=pg.rect.width/MM,pg.rect.height/MM
  dr=pg.get_drawings();tx=pg.get_text('dict');spans=[s for b in tx['blocks'] if b['type']==0 for l in b['lines'] for s in l['spans'] if s['text'].strip()]
  imgs=pg.get_images(full=True)
  r={'seite_mm':[round(W,2),round(H,2)],'vektorpfade':len(dr),'textspans':len(spans),'bilder':len(imgs)}
  # Referenzlinien: waagrecht, y≈200/205/210 mm, x 30..130
  ref=[]
  for p in dr:
    for it in p['items']:
      if it[0]=='l':
        a,b=it[1],it[2]
        if abs(a.y-b.y)<.01 and abs(a.y/MM-200)<.6 or (abs(a.y-b.y)<.01 and abs(a.y/MM-205)<.6) or (abs(a.y-b.y)<.01 and abs(a.y/MM-210)<.6):
          ref.append((round(a.y/MM,3),round(abs(b.x-a.x)/MM,4),round(min(a.x,b.x)/MM,3),round((p.get('width') or 0)/MM,3)))
  r['referenzlinien(y,laenge,x0,strich)']=sorted(set(ref))
  # Bemaßung: Text mit 10,00
  r['bemassungstext']=[s['text'] for s in spans if '10,00' in s['text']]
  dimln=[]
  for p in dr:
    for it in p['items']:
      if it[0]=='l':
        a,b=it[1],it[2]
        if abs(a.y-b.y)<.01 and 215<a.y/MM<224 and abs(b.x-a.x)/MM>90: dimln.append((round(a.y/MM,3),round(abs(b.x-a.x)/MM,4)))
  r['massline']=sorted(set(dimln))
  col={s['text']:hex(s['color']) for s in spans if s['text'] in ('Büro 1','Sie sind hier','Sammelstelle') or 'm²' in s['text'] or s['text'].endswith(' m')}
  r['textfarben']=col
  out[f.split('/')[-1]]=r
print(json.dumps(out,indent=1,ensure_ascii=False))
