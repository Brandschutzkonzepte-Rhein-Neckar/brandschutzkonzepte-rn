import pymupdf,sys
MM=72/25.4
for f,ox,oy in [('plan_pruefblatt_a4_vec.pdf',22,45),('plan_pruefblatt_a3_vec.pdf',60,60)]:
  pg=pymupdf.open('./'+f)[0];print('==',f,'Seite',round(pg.rect.width/MM,3),'x',round(pg.rect.height/MM,3),'mm')
  H=V=None;sq=None;lw={}
  for p in pg.get_drawings():
    for it in p['items']:
      if it[0]=='l':
        a,b=it[1],it[2];ax,ay,bx,by=a.x/MM,a.y/MM,b.x/MM,b.y/MM
        if abs(ay-by)<1e-3 and abs(ay-(oy+8))<.01 and abs(bx-ax)>90: H=(round(min(ax,bx),4),round(abs(bx-ax),4),round(p['width']/MM,4))
        if abs(ax-bx)<1e-3 and abs(ax-ox)<.01 and abs(by-ay)>90: V=(round(min(ay,by),4),round(abs(by-ay),4))
        if abs(ay-by)<1e-3 and abs(ax-(ox+125))<.01 and abs(bx-ax)>39: lw[round(ay-oy,2)]=round(p['width']/MM,4)
      if it[0]=='re':
        r=it[1]
        if abs(r.width/MM-50)<.5: sq=(round(r.x0/MM,4),round(r.y0/MM,4),round(r.width/MM,4),round(r.height/MM,4))
  print(' waagrecht (x0, Länge, Strich):',H,'\n senkrecht (y0, Länge):',V,'\n Quadrat (x,y,b,h):',sq,'\n Linienstärken:',[lw[k] for k in sorted(lw)])
  fs=sorted({round(s['size']/MM,2) for b in pg.get_text('dict')['blocks'] for l in b.get('lines',[]) for s in l['spans'] if s['text'].startswith('Schriftgröße')})
  print(' Schriftgrößen im PDF (mm):',fs)
  print(' Flächen-Transparenzen:',sorted({round(p.get('fill_opacity') or 1,3) for p in pg.get_drawings() if p.get('fill') and p['type']=='f' and p.get('fill_opacity') not in (None,1.0)}))
