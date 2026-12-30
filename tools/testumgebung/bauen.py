#!/usr/bin/env python3
"""Baut die isolierte Testumgebung: bauen.py <zielordner> <ordner mit three.min.js, OrbitControls.js, dxf-parser.js>
Nimmt dashboard/ aus dem Arbeitsstand und ersetzt Anmeldung, Datenbank und Dateiablage durch speicher.js."""
import sys,os,re,shutil,json,subprocess
Z,E=sys.argv[1:3];R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));T=os.path.join(R,'tools/testumgebung/')
git=lambda *a:subprocess.run(['git','-C',R,*a],capture_output=True,text=True).stdout.strip()
stand=git('rev-parse','--short','HEAD')+('+' if git('status','--porcelain','dashboard') else '')
for n in os.listdir(Z) if os.path.isdir(Z) else []:
  if n!='.git': p=os.path.join(Z,n);shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
D=os.path.join(Z,'dashboard');os.makedirs(D+'/extern');shutil.copytree(R+'/dashboard/lib',D+'/lib');shutil.copytree(R+'/fonts',Z+'/fonts')
for f in os.listdir(R+'/dashboard'):
  if f.endswith('.png'): shutil.copy(R+'/dashboard/'+f,D)
shutil.copy(R+'/logo.png',Z)
for f in('three.min.js','OrbitControls.js','dxf-parser.js'): shutil.copy(os.path.join(E,f),D+'/extern/')
s=open(R+'/dashboard/index.html',encoding='utf-8').read()
a=s.index('<script>window.BKRN_SB=');b=s.index('</script>',s.index('/* Brandschutzkonzepte Rhein-Neckar – Dashboard auf eigenem Hosting'))+9
s=s[:a]+'<script src="/dashboard/speicher.js?v='+stand+'"></script>'+s[b:]
def ers(x,y):
  global s
  assert x in s,x;s=s.replace(x,y)
ers('https://cdn.jsdelivr.net/npm/three@0.147.0/build/three.min.js','/dashboard/extern/three.min.js');ers('https://cdn.jsdelivr.net/npm/three@0.147.0/examples/js/controls/OrbitControls.js','/dashboard/extern/OrbitControls.js');ers('https://cdn.jsdelivr.net/npm/dxf-parser@1.1.2/dist/dxf-parser.js','/dashboard/extern/dxf-parser.js')
ers('nljozjjggxmislalmuvf','testumgebung');s=re.sub(r'Wähle dein Profil[^<]*verknüpft\.','Wähle dein Profil. Ein Passwort gibt es in der Testumgebung nicht.',s);s=re.sub(r'Die Anmeldung läuft sicher über[^<]*eingeloggt bist\.','Das Profil gilt nur in diesem Browser.',s);assert 'Claude-Konto –' not in s
s=re.sub(r'<link href="https://fonts\.googleapis[^>]*>','',s)
s=re.sub(r'<link rel="(manifest|preconnect)"[^>]*>','',s)
css=re.search(r"<style>(@font-face.*?)</style>",open(R+'/index.html',encoding='utf-8').read(),re.S).group(1)
s=s.replace('</head>','<style>'+css+'</style></head>',1) if '</head>' in s else s.replace('<style>','<style>'+css+'</style><style>',1)
s=re.sub(r'<title>.*?</title>','<title>TEST – BKRN Dashboard</title>',s,count=1)
open(D+'/index.html','w',encoding='utf-8').write(s);open(D+'/speicher.js','w',encoding='utf-8').write(open(T+'speicher.js',encoding='utf-8').read().replace('__STAND__',stand))
CSP="default-src 'self'; script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval' blob:; style-src 'self' 'unsafe-inline'; img-src 'self' blob: data:; font-src 'self' blob: data:; connect-src 'self' blob: data:; worker-src 'self' blob:; frame-src blob:; object-src 'none'; form-action 'none'; base-uri 'self'; frame-ancestors 'none'"
json.dump({"framework":None,"buildCommand":None,"cleanUrls":True,"redirects":[{"source":"/","destination":"/dashboard","permanent":False}],"headers":[{"source":"/(.*)","headers":[{"key":"Content-Security-Policy","value":CSP},{"key":"X-Robots-Tag","value":"noindex, nofollow"},{"key":"X-Content-Type-Options","value":"nosniff"},{"key":"Referrer-Policy","value":"no-referrer"},{"key":"Cache-Control","value":"no-cache"}]}]},open(Z+'/vercel.json','w'),indent=1)
open(Z+'/robots.txt','w').write('User-agent: *\nDisallow: /\n')
open(Z+'/README.txt','w',encoding='utf-8').write('Isolierte Testumgebung, erzeugt aus tools/testumgebung/bauen.py (Stand '+stand+'). Nicht von Hand ändern.\nKeine Datenbank, keine Schlüssel, keine Kundendaten. Daten liegen nur im Browser der Nutzer.\n')
alles=''.join(open(os.path.join(w,f),encoding='utf-8',errors='ignore').read() for w,_,F in os.walk(Z) if '.git' not in w for f in F if f.endswith(('.html','.js','.json','.txt')) and 'lib' not in w)
for x in('nljozjj','supabase.co','eyJhbGci'): assert x not in alles,x+' gefunden'
print('gebaut',stand,sum(os.path.getsize(os.path.join(w,f)) for w,_,F in os.walk(Z) if '.git' not in w for f in F)//1024,'KB')
