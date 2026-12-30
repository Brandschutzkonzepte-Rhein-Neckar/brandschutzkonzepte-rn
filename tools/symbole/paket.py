"""Packt Symbole (JSON aus umwandeln.py) und alle Originaldateien in EINE Datei für „Paket laden“ im Plan-Editor.
Aufruf: paket.py <entpackter Ordner> <sym.json> <Ziel.zip>. Das Ergebnis ist lizenziert und gehört nicht ins Repo."""
import sys,json,glob,os,re,zipfile
Z,J,A=sys.argv[1:4];S=Z+'/symbole';j=json.load(open(J,encoding='utf8'));d={};pak=[];L=[]
def add(f):
    n=os.path.relpath(f,S if f.startswith(S+'/') else Z).replace(os.sep,'/');assert re.fullmatch(r'[\w./() -]+',n,re.A),n;L.append((f,n));return n
for o,vor,t in(('01_DIN_14095','FW','Feuerwehrplan (DIN 14095 / DIN 14034-6)'),('02_ASR_A1-3_DIN_7010','','Flucht- und Rettungsplan (ASR A1.3 / DIN EN ISO 7010)'),('03_DIN_14675','LK','Feuerwehr-Laufkarte (DIN 14675)')):
    for f in sorted(glob.glob(f'{S}/{o}/PDF/*.pdf')):
        b=os.path.basename(f)[:-4];m=re.match(r'^(D-[EPW]\d{3}|[EFMPW]\d{3}[a-e]?|\d\d(?:-\d\d)?[a-z]?)_(.*)$',b);nr=m[1] if m else ''
        c=(vor+nr).upper().replace('-','') if nr else (vor or 'Z')+re.sub('[^A-Za-z]','',b)[:12].upper()
        assert c in j['z'] and c not in d,c;d[c]={'pdf':add(f),'jpg':add(f'{S}/{o}/JPG/{b}.jpg')}
    pak.append({'n':t,'dxf':add(glob.glob(f'{S}/{o}/DXF/*.dxf')[0]),'dwg':add(glob.glob(f'{S}/{o}/DWG/*.dwg')[0])})
assert set(d)==set(j['z'])
info=add(glob.glob(Z+'/symbole_*.pdf')[0])
with zipfile.ZipFile(A,'w',zipfile.ZIP_STORED) as z:
    z.writestr('bkrn.json',json.dumps({**j,'dat':{'v':1,'ordner':'978-3-86235-110-7_2025-08','d':d,'pak':pak,'info':info}},ensure_ascii=False,separators=(',',':')))
    for f,n in L:z.write(f,n)
print(len(d),'Symbole',len(L),'Dateien',os.path.getsize(A)//1048576,'MB')
