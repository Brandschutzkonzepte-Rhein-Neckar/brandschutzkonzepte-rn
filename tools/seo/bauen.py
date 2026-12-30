"""Vor jeder Veröffentlichung: python3 tools/seo/bauen.py
1. Branchenseiten erzeugen  2. Startseite vorrendern  3. Vorschaubilder  4. Sitemap  5. SEO-Prüfung (bricht bei Fehlern ab)"""
import collections,glob,html,json,os,re,subprocess,sys
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));os.chdir(R)
B='https://brandschutzkonzepte-rn.de'
lies=lambda f:open(f,encoding='utf-8').read()
def schreib(f,t):
    if not os.path.exists(f) or lies(f)!=t:open(f,'w',encoding='utf-8').write(t);print('geändert:',f)
subprocess.run([sys.executable,'tools/branchen/bauen.py'],check=True)
seiten=sorted(f for f in glob.glob('**/*.html',recursive=True) if f.split('/')[0] not in('dashboard','tools','node_modules','supabase','api') and 'name="robots" content="noindex' not in lies(f))
url=lambda f:'/'+re.sub(r'(^|/)index$','',f[:-5])
# Startseite: Inhalte, die sonst erst JavaScript erzeugt, fest ins HTML schreiben
from playwright.sync_api import sync_playwright
IDS=['lcards','qual','bento','ci','fl1','fc','pr']
def vorrendern():
    t=lies('index.html');leer=re.sub(r'<!--vor-->.*?<!--/vor-->','',t,flags=re.S)
    def r(x):
        p=x.request.url
        if p==B+'/':return x.fulfill(body=leer,content_type='text/html; charset=utf-8')
        f='.'+p[len(B):].split('?')[0]
        return x.fulfill(path=f) if p.startswith(B) and os.path.isfile(f) else x.abort()
    with sync_playwright() as p:
        ex='/usr/bin/google-chrome';b=p.chromium.launch(**({'executable_path':ex} if os.path.exists(ex) else {}));s=b.new_page();s.route('**/*',r);s.goto(B+'/')
        h=s.evaluate("ids=>ids.map(i=>{const c=document.getElementById(i).cloneNode(true);c.querySelectorAll('.track').forEach(x=>x.remove());c.querySelectorAll('.vis').forEach(x=>x.classList.remove('vis'));return c.innerHTML})",IDS);b.close()
    for i,x in zip(IDS,h):
        assert x.strip(),i
        m=re.search(rf'<(\w+)[^>]*\bid="{i}"[^>]*>(<div class="track".*?</div>)?',leer);assert m,i
        leer=leer[:m.end()]+'<!--vor-->'+x.strip()+'<!--/vor-->'+leer[m.end():]
    schreib('index.html',leer)
vorrendern()
# Kopfzeile und Handy-Menü der Startseite auf alle Unterseiten übernehmen
x=lies('index.html');i=x.index('<header id="hd">');KOPF=x[i:x.index('<main id="main">')].strip()
KOPF=KOPF.replace('src="logo.png"','src="/logo.png"').replace('href="#top"','href="/"').replace('href="#branchen"','href="/branchen"').replace('href="#','href="/#')
for f in [s for s in seiten if s!='index.html']+['404.html']:
    t=lies(f);u=url(f).rstrip('/');k=KOPF
    for z in('/branchen','/rechner','/ratgeber'):
        if u==z or u.startswith(z+'/'):k=k.replace(f'<a href="{z}">',f'<a href="{z}" aria-current="{"page" if u==z else "true"}">',1)
    t=re.sub(r'<!--kopf-->.*?<!--/kopf-->|<header>.*?</header>',lambda m:'<!--kopf-->'+k+'<!--/kopf-->',t,count=1,flags=re.S);assert '<!--kopf-->' in t,f
    if '/kopf.css' not in t:t=t.replace('</head>','<link rel="stylesheet" href="/kopf.css?v=1"><script src="/kopf.js?v=1" defer></script></head>',1)
    schreib(f,t)
# Vorschaubilder 1200x630 als JPG, weil nicht jeder Dienst WebP anzeigt
STD={'index.html':'/img/plaene-warm.webp','rechner.html':'/ratgeber/img/flucht-und-rettungsplan-zeichnung.webp','impressum.html':'/img/plaene-warm.webp','datenschutz.html':'/img/plaene-warm.webp'}
os.makedirs('img/og',exist_ok=True)
for f in seiten:
    t=lies(f);m=re.search(r'<meta property="og:image" content="([^"]+)">',t)
    q=m.group(1).replace(B,'') if m else STD[f]
    if not q.startswith('/img/og/'):
        z='/img/og/'+os.path.splitext(os.path.basename(q))[0]+'.jpg'
        if not os.path.exists('.'+z):
            im=Image.open('.'+q).convert('RGB');W=Image.new('RGB',(1200,630),im.getpixel((3,3)));s=min(1200/im.width,630/im.height);im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS);W.paste(im,((1200-im.width)//2,(630-im.height)//2));W.save('.'+z,quality=86,optimize=True)
        neu=f'<meta property="og:image" content="{B}{z}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
        t=t.replace(m.group(0),neu) if m else t.replace('<meta property="og:type"',neu+'<meta property="og:type"',1)
        schreib(f,t)
# Sitemap: jede indexierbare Seite, Datum nur wenn die Seite selbst eines nennt
z=[]
for f in sorted(seiten,key=lambda f:(url(f).count('/') if url(f)!='/' else 0,url(f))):
    t=lies(f);d=re.findall(r'"dateModified":"(\d{4}-\d\d-\d\d)',t) or re.findall(r'<time datetime="(\d{4}-\d\d-\d\d)',t)
    z.append(f'<url><loc>{B}{url(f).rstrip("/") or "/"}</loc>'+(f'<lastmod>{max(d)}</lastmod>' if d else '')+'</url>')
schreib('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+'\n'.join(z)+'\n</urlset>\n')
# Prüfung
F=[];dop=collections.defaultdict(list);ziele=collections.defaultdict(set)
for f in seiten:
    s=re.sub(r'<script(?! type="application/ld).*?</script>','',lies(f),flags=re.S);u=url(f).rstrip('/') or '/'
    g=lambda r:html.unescape((re.findall(r,s,re.S)or[''])[0])
    ti,d,c=g('<title>(.*?)</title>'),g('<meta name="description" content="(.*?)"'),g('rel="canonical" href="(.*?)"')
    def x(ok,t):ok or F.append(f'{f}: {t}')
    x(10<=len(ti)<=65,f'Titel {len(ti)} Zeichen');x(50<=len(d)<=165,f'Beschreibung {len(d)} Zeichen');x(c==B+u,f'Canonical {c}')
    dop[ti].append(f);dop[d].append(f)
    lv=[int(n) for n in re.findall(r'<h([1-6])[ >]',s)];x(lv.count(1)==1,'H1 nicht genau einmal');x(all(b<=a+1 for a,b in zip(lv,lv[1:])),'Überschriftenebene übersprungen')
    for i in re.findall('<img[^>]*>',s):
        x('alt="' in i,'Bild ohne alt: '+i[:90])
    for k in('title','description','url','image','type'):x(f'property="og:{k}"' in s,'og:'+k+' fehlt')
    x('<main' in s and '<header' in s and '<footer' in s,'Seitenstruktur');x('width=device-width' in s,'Viewport')
    x(u=='/' or 'BreadcrumbList' in s,'BreadcrumbList fehlt')
    for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>',s,re.S):json.loads(j)
    for h in re.findall(r'<a [^>]*href="([^"]+)"',s):
        if h.startswith('/'):
            p=h.split('#')[0].split('?')[0];ziele[p.rstrip('/') or '/'].add(f)
            x(any(os.path.isfile('.'+e) for e in(p,p.rstrip('/')+'.html',p.rstrip('/')+'/index.html')),'toter Link '+h)
for k,v in dop.items():
    if len(v)>1:F.append(f'doppelt {v}: {k}')
for f in seiten:
    u=url(f).rstrip('/') or '/'
    if not ziele[u]-{f}:F.append(f'{f}: keine interne Verlinkung')
print('\n'.join(F) or f'SEO-Prüfung in Ordnung, {len(seiten)} Seiten');sys.exit(bool(F))
