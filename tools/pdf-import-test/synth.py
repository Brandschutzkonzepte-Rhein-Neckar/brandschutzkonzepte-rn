import pymupdf
d=pymupdf.open();p=d.new_page(width=595,height=842)
f=p.insert_font(fontname='LS',fontfile='/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf')
p.insert_text((50,760),'x',fontname='helv',fontsize=5);p.insert_text((60,760),'y',fontname='LS',fontsize=5)
on=d.add_ocg('Sichtbar',on=True);off=d.add_ocg('Versteckt',on=False);p.draw_rect((400,700,420,720),fill=(0,1,0),oc=on);p.draw_rect((430,700,450,720),fill=(0,0,1),oc=off)
p.add_text_annot((300,300),'Notiz')
s=b'''q 1 0 0 1 300 400 cm /G1 Do Q
1 0 0 rg 0 0 0 RG 3 w 50 50 80 80 re B 0.5 g 150 50 m 230 50 l 190 130 l b
q 250 50 40 40 re W 0 0.6 0 rg f 0 0 1 rg 240 40 30 30 re f Q
BT 1 0 0 rg /LS 14 Tf 50 300 Td (rot) Tj 0 g (schwarz) Tj 1 0 0 rg [(ro)-50(t2)] TJ 0 g (ende) Tj 0 -20 TD (Zeile2) Tj T* 1 0 0 rg (r3) Tj 0 g ET
BT /helv 14 Tf 50 200 Td 1 0 0 rg (helvrot) Tj 0 g (helvschwarz) Tj ET
0 0 0 1 k 50 500 20 20 re f % Kommentar ) (
q 40 0 0 40 100 500 cm BI /W 2 /H 2 /CS /RGB /BPC 8 ID \xff\x00\x00EI \x00\xff\x00\x00\x00\xff EI Q
'''
d.save('syn0.pdf')
import pikepdf
from pikepdf import Name,Dictionary,Array
P=pikepdf.open('syn0.pdf');g=P.pages[0]
def form(b,box,res,**k): t=P.make_stream(b);t.Type=Name.XObject;t.Subtype=Name.Form;t.BBox=Array(box);t.Resources=res;[setattr(t,a,v) for a,v in k.items()];return t
g2=form(b'1 0 0 rg 10 10 30 30 re f 0 0 1 rg 50 10 30 30 re f',[0,0,100,100],Dictionary())
g1=form(b'0 1 0 RG 4 w 10 150 m 150 150 l S q 1 0 0 1 0 0 cm /I Do Q q 1 0 0 1 0 60 cm /I Do Q',[0,0,200,200],Dictionary(XObject=Dictionary(I=g2)),Matrix=Array([1,0,0,1,5,5]))
if '/XObject' not in g.Resources: g.Resources.XObject=Dictionary()
g.Resources.XObject.G1=g1
g.contents_add(P.make_stream(s));P.save('synth.pdf')
