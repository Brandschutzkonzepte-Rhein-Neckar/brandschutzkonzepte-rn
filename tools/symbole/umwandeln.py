# Wandelt das gekaufte Paket "Symbole für Brandschutzpläne" (RM Rudolf Müller, ISBN 978-3-86235-110-7) in eine Paketdatei für die Formenbibliothek um.
# Aufruf: python3 umwandeln.py <entpackter Ordner> <Zieldatei.json>
# Die Symbole selbst sind lizenziert und gehören NICHT in dieses Repository.
import sys,glob,os,re,json,pymupdf,ezdxf
from ezdxf import path as zp
from fontTools.pens.basePen import BasePen
Z,A=sys.argv[1:3];S=os.path.join(Z,'symbole')
r=lambda v:('%.2f'%v).rstrip('0').rstrip('.').replace('-0','0') if abs(v)<.005 else ('%.2f'%v).rstrip('0').rstrip('.')
P=lambda p:r(p[0])+' '+r(p[1])
col=lambda c:'#%02x%02x%02x'%tuple(round(max(0,min(1,v))*255) for v in c) if c is not None else None
def matmul(a,b):return(a[0]*b[0]+a[1]*b[2],a[0]*b[1]+a[1]*b[3],a[2]*b[0]+a[3]*b[2],a[2]*b[1]+a[3]*b[3],a[4]*b[0]+a[5]*b[2]+b[4],a[4]*b[1]+a[5]*b[3]+b[5])
import xml.etree.ElementTree as ET
def mtx(t):
    m=(1,0,0,1,0,0)
    for f,a in re.findall(r'(\w+)\(([^)]*)\)',t or ''):
        a=[float(x) for x in re.split(r'[ ,]+',a.strip())]
        q=tuple(a) if f=='matrix' else (1,0,0,1,a[0],a[1] if len(a)>1 else 0) if f=='translate' else (a[0],0,0,a[-1],0,0) if f=='scale' else None
        if q is None:raise ValueError(t)
        m=matmul(q,m)
    return m
def pfad(d,m):
    T=re.findall(r'[A-Za-z]|-?\d*\.?\d+(?:e-?\d+)?',d);o=[];i=0;c=None;x=y=sx=sy=0;pts=[]
    ab=lambda u,v:(m[0]*u+m[2]*v+m[4],m[1]*u+m[3]*v+m[5])
    while i<len(T):
        if T[i].isalpha():c=T[i];i+=1
        if c in'Zz':o.append('Z');x,y=sx,sy;continue
        n={'M':2,'L':2,'H':1,'V':1,'C':6}[c];a=[float(v) for v in T[i:i+n]];i+=n
        if c=='H':a=[a[0],y]
        if c=='V':a=[x,a[0]]
        q=[ab(a[k],a[k+1]) for k in range(0,len(a),2)];pts+=q;o.append(('C' if c=='C' else 'M' if c=='M' else 'L')+' '.join(P(z) for z in q));x,y=a[-2:]
        if c=='M':sx,sy=x,y;c='L'
    return ''.join(o),pts
def aus_pdf(f,weg=()):
    svg=pymupdf.open(f)[0].get_svg_image(text_as_path=True);R=ET.fromstring(svg);D={e.get('id'):e for e in R.iter() if e.get('id')};o=[];box=[1e9,1e9,-1e9,-1e9]
    def geh(e,m,st):
        t=e.tag.split('}')[1]
        if t in('defs','clipPath','mask'):return
        m=matmul(mtx(e.get('transform')),m);st=dict(st)
        for k in('fill','stroke','stroke-width','fill-rule','stroke-linecap','stroke-linejoin','stroke-dasharray','stroke-miterlimit','fill-opacity'):
            if e.get(k) is not None:st[k]=e.get(k)
        if t=='use':
            h=e.get('{http://www.w3.org/1999/xlink}href') or e.get('href');q=D[h[1:]];m=matmul((1,0,0,1,float(e.get('x') or 0),float(e.get('y') or 0)),m)
            if any(w[0]-.6<=m[4]<=w[2]+.6 and w[1]-.6<=m[5]<=w[3]+.6 for w in weg):return
            for k in ([q] if q.tag.endswith('path') else list(q)):geh(k,m,st)
            return
        if t=='path':
            d,p=pfad(e.get('d'),m)
            if not p:return
            fi=st.get('fill','#000');sk=st.get('stroke');w=0;s=abs(m[0]*m[3]-m[1]*m[2])**.5;a=f'<path d="{d}" fill="{fi}"'
            if st.get('fill-rule')=='evenodd':a+=' fill-rule="evenodd"'
            if sk and sk!='none':
                w=float(st.get('stroke-width',1))*s;a+=f' stroke="{sk}" stroke-width="{r(max(w,.05))}"'
                for k in('stroke-linecap','stroke-linejoin'):
                    if st.get(k) not in(None,'butt','miter'):a+=f' {k}="{st[k]}"'
                if st.get('stroke-dasharray') not in(None,'none'):a+=' stroke-dasharray="'+' '.join(r(float(v)*s) for v in re.split(r'[ ,]+',st['stroke-dasharray']))+'"'
            o.append(a+'/>');h=w/2
            box[0]=min(box[0],min(q[0] for q in p)-h);box[1]=min(box[1],min(q[1] for q in p)-h);box[2]=max(box[2],max(q[0] for q in p)+h);box[3]=max(box[3],max(q[1] for q in p)+h)
        elif t=='image':raise LookupError
        else:
            for k in e:geh(k,m,st)
    geh(R,(1,0,0,1,0,0),{});pg=pymupdf.open(f)[0].rect;box=[max(box[0],0),max(box[1],0),min(box[2],pg.width),min(box[3],pg.height)]
    return box,''.join(o)
FARBE={'#237f52':'#298a40','#ecece7':'#f0f0f0','#9b2423':'#a3171a','#005387':'#002e7a','#f9a800':'#e8bf28','#2b2b2c':'#1a1a1a'} # Farben wie in den PDF-Zeichen
def nah(c):
    h=min(FARBE,key=lambda k:sum((int(k[1+2*i:3+2*i],16)-c[i])**2 for i in range(3)));return FARBE[h] if sum((int(h[1+2*i:3+2*i],16)-c[i])**2 for i in range(3))<700 else col([v/255 for v in c])
def aus_dxf(doc,name):
    o=[];box=[1e9,1e9,-1e9,-1e9];B=doc.blocks[name]
    L=[doc.layers.get(e.dxf.layer) if e.dxf.layer in doc.layers else None for e in B]
    for e,l in zip(B,L):
        if e.dxftype()!='HATCH':raise LookupError(e.dxftype())
        c=e.rgb or (l.rgb if l is not None and e.dxf.color==256 else None) or ezdxf.colors.aci2rgb(e.dxf.color if e.dxf.color!=256 else l.color)
        d=''
        for p in zp.from_hatch(e):
            v=list(p.flattening(.000004))
            if len(v)<3:continue
            q=[(a.x*6000,-a.y*6000) for a in v];d+='M'+'L'.join(P(z) for z in q)+'Z'
            box[0]=min(box[0],min(z[0] for z in q));box[1]=min(box[1],min(z[1] for z in q));box[2]=max(box[2],max(z[0] for z in q));box[3]=max(box[3],max(z[1] for z in q))
        o.append(((box[2]-box[0]),f'<path d="{d}" fill="{nah(c)}" fill-rule="evenodd"/>',max(z[0] for z in q)-min(z[0] for z in q)))
    o=[t[1] for t in sorted(o,key=lambda t:-t[2])]
    return box,''.join(o)
# Beispielwerte in den Zeichen (z. B. 90, +2, 3,8 m) werden zu eintragbaren Feldern: [Bezeichnung, Textstücke im PDF, fester Zusatz]
F_=lambda *a:list(a)
WERT={**{k:F_(('Feuerwiderstand, z. B. 90',[0],'')) for k in('FW02','FW11','FW12','FW14','FW15')},**{k:F_(('Oberstes Geschoss, z. B. +2',[0],''),('Unterstes Geschoss, z. B. -2',[1],'')) for k in('FW16','FW17','FW79')},'FW18':F_(('Treppenraum, z. B. T1',[0],''),('Oberstes Geschoss, z. B. 3',[1],''),('Unterstes Geschoss, z. B. UG',[2],'')),**{k:F_(('Inhalt in m³, z. B. 100',[0,1],' m³')) for k in('FW34','FW36','FW37')},'FW63':F_(('Menge, z. B. 200 L',[1],''),('Mittel, z. B. AFFF',[2],'')),'FW76':F_(('Durchfahrtshöhe in m, z. B. 3,8',[0,1,2],' m')),'FW77':F_(('Durchfahrtsbreite in m, z. B. 2,5',[0,1,2],' m')),'FW78':F_(('Gesamtmasse in t, z. B. 7,5',[0,1],' t')),'LK14':F_(('Etage, z. B. EG',[0],'')),'LK16':F_(('Geschosse, z. B. EG-2.OG',[0],''),('Melder, z. B. 18/1-18/3',[1],'')),'LK18':F_(('Gruppe/Melder, z. B. 12/1',[0],''))}
def spans(f):return[s for b in pymupdf.open(f)[0].get_text('dict')['blocks'] for l in b.get('lines',[]) for s in l['spans'] if s['text'].strip()]
UML=[('Oeffnung','Öffnung'),('oeffnung','öffnung'),('fuer','für'),('oeffnet','öffnet'),('loesch','lösch'),('Loesch','Lösch'),('Tuer','Tür'),('tuer','tür'),('Druecken','Drücken'),('druecken','drücken'),('Waerme','Wärme'),('Spruehflut','Sprühflut'),('Schluessel','Schlüssel'),('Gebaeude','Gebäude'),('gebaeude','gebäude'),('Haende','Hände'),('waehrend','während'),('lueften','lüften'),('belueftung','belüftung'),('Belueftung','Belüftung'),('aussenstehender','außenstehender'),('Geraet','Gerät'),('geraet','gerät'),('bekaempfung','bekämpfung'),('ausloese','auslöse'),('Ausloese','Auslöse'),('spuel','spül'),('Vorlaeufige','Vorläufige'),('beeintraechtigte','beeinträchtigte'),('schliessen','schließen'),('gefaehr','gefähr'),('aetzend','ätzend'),('brandfoerdernd','brandfördernd'),('gefaehrlich','gefährlich'),('ueber_','über_'),('ueberirdisch','überirdisch'),('ueberflur','überflur'),('Ueberflur','Überflur'),('Oberflaechen','Oberflächen'),('behaelter','behälter'),('hoehung','höhung'),('durchfahrtshoehe','durchfahrtshöhe'),('hoehe','höhe'),('masse','masse'),('stationaerer','stationärer'),('Uebertragung','Übertragung'),('Ueberwachung','Überwachung'),('schliessung','schließung'),('rueck','rück'),('explosionsfaehig','explosionsfähig'),('Huelle','Hülle'),('Schutzhuette','Schutzhütte'),('gefaehrdung','gefährdung'),('allg_','allgemeines '),('gesundheitsgef_','gesundheitsgefährdenden '),('umweltgef_','umweltgefährdenden '),('grossbrandgef_Gebiet','großbrandgefährdetem Gebiet'),('versch_','verschiedene '),('Atmosphaere','Atmosphäre'),('links_45','schräg links'),('rechts_45','schräg rechts'),('raeume_verlauf','räume im Verlauf'),('Flucht_Rett','Flucht- und Rett'),('erreichbare_Gesch','erreichbare Geschosse'),('FW_','Feuerwiderstand '),('_mit_','_mit_')]
def titel(b):
    for a,c in UML:b=b.replace(a,c)
    return re.sub(r'\s+',' ',b.replace('_',' ')).strip()
# vereinfachte Zeichen der Bibliothek, die durch das Original ersetzt werden
OHNE={'FW40','FW64','FW67','FW7273','FW74','FW75','FWBEDIENSTELLE','FWNORDPFEIL','LK08','LK09','LK10','LK12','LK13','LK15','LK17','LK18'}
ERS={'FW23':'fiz','FW26':'fbf','FW24':'fbf2','FW25':'fsd','FW03':'fwaufz','FW04A':'rwa','FW44':'uh','FW45':'oh','FW53':'spz','FW56':'lmz','FW70':'pv','FW30':'fse','FW27':'gfa','FW19':'alst','FW29':'hsch','FW68':'gas','FW69':'wass','FW74':'hzuf','FW75':'nzuf'}
out={};feh=[];doc=ezdxf.readfile(glob.glob(S+'/02*/DXF/*.dxf')[0])
for o_,vor in(('01_DIN_14095','FW'),('02_ASR_A1-3_DIN_7010',''),('03_DIN_14675','LK')):
    for f in sorted(glob.glob(f'{S}/{o_}/PDF/*.pdf')):
        b=os.path.basename(f)[:-4];m=re.match(r'^(D-[EPW]\d{3}|[EFMPW]\d{3}[a-e]?|\d\d(?:-\d\d)?[a-z]?)_(.*)$',b);nr,na=(m[1],m[2]) if m else('',b)
        code=(vor+nr if vor else nr).upper().replace('-','') if nr else (vor or 'Z')+re.sub('[^A-Za-z]','',b)[:12].upper()
        w=[];weg=[]
        if code in WERT:
            T=spans(f)
            for l,ix,zu in WERT[code]:
                B=[T[i]['bbox'] for i in ix];weg+=B;x0=min(v[0] for v in B);x1=max(v[2] for v in B);t=T[ix[0]];bs=l.split('z. B. ')[-1];w.append([l,round((x0+x1)/2,2),round(t['origin'][1],2),round(t['size']*({'FW76':.78,'FW77':.7,'FW78':.8}.get(code,1)),2),round(x1-x0+(3 if zu else 2),1),zu,bs])
        try:box,s=aus_pdf(f,weg)
        except LookupError:
            try:box,s=aus_dxf(doc,nr)
            except Exception as e:feh.append((b,repr(e)));continue
        for v in weg:box=[min(box[0],v[0]),min(box[1],v[1]),max(box[2],v[2]),max(box[3],v[3])]
        q=lambda v:r(v);g='FW' if vor=='FW' else 'LK' if vor=='LK' else (nr.replace('D-','')[0] if nr else 'X')
        # gleiche Pixelkoordinaten auf 0,0 beziehen bleibt über viewBox erhalten
        out[code]={'n':titel(na),'nr':nr,'g':g,'b':f'{q(box[0])} {q(box[1])} {q(box[2]-box[0])} {q(box[3]-box[1])}','s':s,**({'e':ERS[code]} if ERS.get(code) else {}),**({'w':w} if w else {})}
        x0,y0,bw,bh=[float(v) for v in out[code]['b'].split()]
        if g in 'EF':out[code]['s']=f'<rect x="{r(x0+bw*.01)}" y="{r(y0+bh*.01)}" width="{r(bw*.98)}" height="{r(bh*.98)}" fill="#f0f0f0"/>'+out[code]['s'] # helle Teile sind teils ausgespart
        if g in 'MP':out[code]['s']=f'<circle cx="{r(x0+bw/2)}" cy="{r(y0+bh/2)}" r="{r(bw*.48)}" fill="#f0f0f0"/>'+out[code]['s']
        if g in('FW','LK') and code not in OHNE:out[code]['s']=(f'<circle cx="{r(x0+bw/2)}" cy="{r(y0+bh/2)}" r="{r(bw*.47)}" fill="#ffffff"/>' if code in('FW76','FW77','FW78') else f'<rect x="{r(x0)}" y="{r(y0)}" width="{r(bw)}" height="{r(bh)}" fill="#ffffff"/>')+out[code]['s']
json.dump({'art':'bkrn-symbole','v':1,'titel':'Symbole für Brandschutzpläne','quelle':'RM Rudolf Müller Medien, ISBN 978-3-86235-110-7, Stand August 2025','lizenz':'Nutzung nur in eigenen Plänen. Keine Weitergabe oder Unterlizenzierung an Dritte.','z':out},open(A,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
print(len(out),'Symbole',os.path.getsize(A)//1024,'KB','Fehler',feh)
