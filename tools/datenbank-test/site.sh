#!/bin/bash
# site.sh <datei> <ordner>: echte Seite mit echtem Supabase-Client, aber Adresse der lokalen Testdatenbank
mkdir -p $2/dashboard && rm -rf $2/dashboard/lib && cp -r /home/claude/brandschutzkonzepte-rn/dashboard/lib $2/dashboard/ && cp /home/claude/brandschutzkonzepte-rn/logo.png $2/ 
python3 - "$1" "$2" <<'P'
import sys,json
L=open(sys.argv[1],encoding='utf-8').read().split('\n');k=open('/tmp/sbt/anon.txt').read()
i=next(i for i,l in enumerate(L) if l.startswith('<script>window.BKRN_SB='));L[i]='<script>window.BKRN_SB='+json.dumps({'url':'http://localhost:54321','key':k,'logo':'/logo.png'})+'</script>'
import re
L=[l.replace("SBP='nljozjjggxmislalmuvf'","SBP='lokal'") for l in L]
assert 'nljozjjggxmislalmuvf' not in '\n'.join(L),'Produktivadresse noch enthalten'
for i in range(len(L)-1):
  if L[i].strip()=='}' and L[i+1].strip().startswith('</script>') and i>590: L[i]='window.__t=s=>eval(s);}';break
open(sys.argv[2]+'/dashboard/index.html','w',encoding='utf-8').write('\n'.join(L));print('site ok')
P
