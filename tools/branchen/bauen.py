import html,json,os,re,sys
sys.dont_write_bytecode=True
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
from inhalt import *
R=os.path.dirname(os.path.dirname(H));B='https://brandschutzkonzepte-rn.de';D='2026-12-31';DT='31. Dezember 2026'
SV={'k':('Brandschutzkonzept','Text und Pläne für Neubau, Umbau und neue Nutzung'),'g':('Brandschutzgutachten','Bewertung von Bestand, Mängeln und Abweichungen'),'fb':('Fachbauleitung Brandschutz','Kontrolle der Ausführung auf der Baustelle'),'frp':('Flucht- und Rettungspläne','Aushang für jedes Geschoss und jeden Standort'),'fwp':('Feuerwehrpläne','Pläne und Textteil für die Einsatzkräfte'),'flk':('Feuerwehrlaufkarten','Wege von der Brandmelderzentrale zum Melder'),'bso':('Brandschutzordnung','Teil A, B und C passend zu Ihrem Gebäude'),'bsb':('Externer Brandschutzbeauftragter','Laufende Betreuung und regelmäßige Rundgänge'),'gb':('Gefährdungsbeurteilung','Brandgefahren erkennen und Maßnahmen festlegen'),'fl':('Ausstattung mit Feuerlöschern','Passende Löscher in ausreichender Zahl'),'bs':('Begleitung bei der Brandschau','Vorbereitung, Termin und Umgang mit Mängeln')}
RATG={'brandschutzkonzept':('Zeichnung eines Bürogebäudes, das aus einem Bauplan herauswächst','Brandschutzkonzept: Pflicht, Inhalt und Ablauf','Wann ein Konzept verlangt wird, was darin steht und wie es entsteht.'),
'nutzungsaenderung-brandschutznachweis':('Zeichnung zur Nutzungsänderung eines Gebäudes','Nutzungsänderung und Brandschutznachweis','Was Sie klären sollten, bevor Sie umbauen oder einen Vertrag unterschreiben.'),
'feuerwehrplan-din-14095':('Zeichnung zum Feuerwehrplan','Feuerwehrplan nach DIN 14095','Wer ihn braucht, was hineingehört und welche Vorgaben in der Region gelten.'),
'flucht-und-rettungsplan':('Zeichnung einer Person im Flur vor einem Grundriss mit orange markiertem Fluchtweg','Flucht- und Rettungsplan: Pflicht, Vorschriften und Kosten','Wann Arbeitgeber einen Plan aushängen müssen und was er zeigen muss.'),
'brandverhuetungsschau-maengel':('Zeichnung von zwei Personen mit Klemmbrett vor einer durch Kartons versperrten Tür','Mängel bei der Brandverhütungsschau: Was jetzt zu tun ist','Bericht erhalten, Frist läuft: So gehen Sie Schritt für Schritt vor.'),
'brandschutzordnung-teil-a-b-c':('Zeichnung von Aushang, Heft und Ordner','Brandschutzordnung Teil A, B und C: Was muss hinein?','Welche Teile Sie brauchen und was darin stehen muss.')}
PF='<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 8h11M9 4l4 4-4 4"/></svg>'
e=lambda s:html.escape(s,quote=True)
roh=lambda s:html.unescape(re.sub('<[^>]+>','',s)).replace('\u00ad','')
ORG={"@type":"Organization","@id":B+"/#firma","name":"Brandschutzkonzepte Rhein-Neckar","url":B+"/","logo":{"@type":"ImageObject","url":B+"/logo.png"}}
def kopf(titel,desc,url,bild,alt,graph):
    return f'''<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titel)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{B}{url}"><link rel="icon" href="/logo.png">
<meta property="og:type" content="website"><meta property="og:locale" content="de_DE"><meta property="og:site_name" content="Brandschutzkonzepte Rhein-Neckar"><meta property="og:title" content="{e(titel)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{B}{url}"><meta property="og:image" content="{B}{bild}"><meta property="og:image:alt" content="{e(alt)}"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/ratgeber/ratgeber.css?v=3"><link rel="stylesheet" href="/branchen/branchen.css?v=2">
<script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@graph":[ORG]+graph},ensure_ascii=False,separators=(',',':'))}</script>
</head><body>
<a class="sk" href="#main">Zum Inhalt springen</a>
<header><div class="in"><a class="lo" href="/" aria-label="Brandschutzkonzepte Rhein-Neckar, zur Startseite"><img src="/logo.png" alt="Brandschutzkonzepte Rhein-Neckar"><span>Brandschutzkonzepte<small>Rhein-Neckar</small></span></a><nav aria-label="Hauptnavigation"><a href="/#leistungen">Leistungen</a><a href="/branchen"{' aria-current="page"' if url=='/branchen' else ''}>Branchen</a><a href="/#ablauf">Ablauf</a><a href="/rechner">Rechner</a><a href="/ratgeber">Ratgeber</a><a href="/#kontakt">Kontakt</a></nav><a class="btn k sm" href="/#kontakt">Projekt anfragen</a></div></header>
'''
FUSS='''<footer><div class="in"><span>© 2026 Brandschutzkonzepte Rhein-Neckar</span><nav aria-label="Fußzeile"><a href="/">Startseite</a><a href="/branchen">Branchen</a><a href="/rechner">Preisrechner</a><a href="/ratgeber">Ratgeber</a><a href="/#kontakt">Kontakt</a><a href="/impressum">Impressum</a><a href="/datenschutz">Datenschutz</a></nav></div></footer>
</body></html>
'''
def bc(*p):return {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":B+u} for i,(n,u) in enumerate(p)]}
def seite(s):
    url='/branchen/'+s['slug'];b,w,h,alt=s['bild'];an=f'/?branche={s["slug"]}#kontakt'
    sec=[]
    def S(i,t,x,c=''):sec.append((i,t,f'<section id="{i}"{c}><h2>{t}</h2>{x}</section>'))
    S('situationen','Typische Situationen','<div class="tw"><table><thead><tr><th scope="col">Ihre Situation</th><th scope="col">So unterstützen wir Sie</th></tr></thead><tbody>'+''.join(f'<tr><th scope="row">{a}</th><td>{c}</td></tr>' for a,c in s['sit'])+'</tbody></table></div>')
    S('leistungen','Passende Leistungen','<ul class="lg">'+''.join(f'<li><b>{SV[k][0]}</b><span>{SV[k][1]}</span></li>' for k in s['ltg'])+'</ul>')
    for n,(t,x) in enumerate(s['regeln'],1):S(f'regel-{n}',t,x)
    S('ablauf','So läuft die Zusammenarbeit','<ol>'+''.join(f'<li><b>{a}:</b> {c}</li>' for a,c in s['ablauf'])+'</ol>')
    S('betreuung',*s['dauer'])
    if s['ref']:S('referenzen','Passende Referenzen','<div class="rfl">'+''.join(f'<div><h3>{REF[r][0]}</h3><p>{REF[r][1]}</p></div>' for r in s['ref'])+'</div>')
    S('fragen','Häufige Fragen',''.join(f'<h3>{a}</h3><p>{c}</p>' for a,c in s['faq']),' class="fa"')
    S('quellen','Quellen','<ul>'+''.join(f'<li><a href="{e(Q[q][0])}" target="_blank" rel="noopener">{e(Q[q][1])}</a></li>' for q in s['q'])+f'</ul><p class="nt">Stand: <time datetime="{D}">{DT}</time>. Diese Seite dient der allgemeinen Orientierung und ersetzt keine fachliche oder rechtliche Prüfung im Einzelfall. Vorschriften können sich ändern und unterscheiden sich je nach Bundesland und Gemeinde.</p>',' class="so"')
    g=[{"@type":"Service","name":roh(s['h1']),"description":s['desc'],"url":B+url,"provider":{"@id":B+"/#firma"},"areaServed":"Metropolregion Rhein-Neckar und Pfalz","audience":{"@type":"Audience","audienceType":s['name']}},
       {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":roh(a),"acceptedAnswer":{"@type":"Answer","text":roh(c)}} for a,c in s['faq']]},bc(('Startseite','/'),('Branchen','/branchen'),(s['name'],url))]
    t=kopf(s['titel'],s['desc'],url,b,alt,g)
    t+=f'''<main id="main"><div class="in"><nav class="bc" aria-label="Brotkrumen"><a href="/">Startseite</a><span>/</span><a href="/branchen">Branchen</a><span>/</span>{s['name']}</nav>
<article><div class="ah" style="padding-top:28px"><div><h1>{s['h1']}</h1><p class="ld">{s['ld']}</p><p class="kn"><a class="btn o" href="{an}">{s['cta']} {PF}</a><a class="btn" href="/rechner">Preis schätzen</a></p></div><figure class="bi"><img src="{b}" alt="{e(alt)}" width="{w}" height="{h}" fetchpriority="high"></figure></div>
<div class="g"><nav class="toc" aria-label="Inhalt"><p>Inhalt</p><ul>{''.join(f'<li><a href="#{i}">{x}</a></li>' for i,x,_ in sec)}</ul></nav><div><div class="kz"><h2>Kurz gesagt</h2><ul>{''.join(f'<li>{k}</li>' for k in s['kurz'])}</ul></div>
{chr(10).join(x for _,_,x in sec)}</div></div></article>
<div class="cta"><div><h2>{s['ctat']}</h2><p>{s['ctap']}</p></div><a class="btn o" href="{an}">{s['cta']} {PF}</a></div>
<section class="rl"><h2>Passend dazu</h2><div class="cards">'''
    for m in s['mehr']:
        a,x,y=RATG[m];t+=f'<a class="card" href="/ratgeber/{m}"><img src="/ratgeber/img/{m}-zeichnung.webp" alt="{a}" width="1600" height="1000" loading="lazy"><div><h3>{x}</h3><p>{y}</p><span class="m">Weiterlesen {PF}</span></div></a>'
    t+='</div></section>\n<section class="rl"><h2>Weitere Branchen</h2><ul class="wb">'+''.join(f'<li><a href="/branchen/{o["slug"]}">{o["name"]}</a></li>' for o in SEITEN if o is not s)+'</ul></section></div></main>\n'+FUSS
    open(f'{R}/branchen/{s["slug"]}.html','w').write(t)
for s in SEITEN:seite(s)
ti='Brandschutz nach Branche | Brandschutzkonzepte Rhein-Neckar';de='Brandschutz für Architekten, Immobilienverwaltungen, Gewerbe, Büro, öffentliche Einrichtungen, Gesundheitswesen und Gastronomie in der Region.'
t=kopf(ti,de,'/branchen',SEITEN[0]['bild'][0],SEITEN[0]['bild'][3],[{"@type":"CollectionPage","name":"Brandschutz nach Branche","description":de,"url":B+"/branchen","inLanguage":"de"},bc(('Startseite','/'),('Branchen','/branchen'))])
t+='<main id="main"><div class="in"><nav class="bc" aria-label="Brotkrumen"><a href="/">Startseite</a><span>/</span>Branchen</nav><div class="hero"><span class="idx">Branchen</span><h1>Brandschutz, der zu Ihrem <em>Gebäude</em> passt</h1><p>Eine Halle braucht anderen Schutz als ein Hotel oder ein Wohnhaus. Wählen Sie Ihren Bereich und sehen Sie, was typischerweise nötig ist und wie wir Sie unterstützen.</p></div><div class="cards">'
for i,s in enumerate(SEITEN):
    b,w,h,alt=s['bild'];t+=f'<a class="card bk" href="/branchen/{s["slug"]}"><img src="{b}" alt="{e(alt)}" width="{w}" height="{h}"{" loading=lazy" if i>2 else ""}><div><h2>{s["name"]}</h2><p>{s["karte"]}</p><span class="m">Mehr erfahren {PF}</span></div></a>'
t+=f'</div><div class="cta"><div><h2>Ihr Bereich ist nicht dabei?</h2><p>Schildern Sie uns kurz Gebäude, Nutzung und Anlass. Wir sagen Ihnen, ob und wie wir helfen können.</p></div><a class="btn o" href="/#kontakt">Projekt anfragen {PF}</a></div></div></main>\n'+FUSS
open(R+'/branchen/index.html','w').write(t)
p=R+'/sitemap.xml';x=open(p).read();x=re.sub(r'<url><loc>[^<]*/branchen[^\n]*\n','',x)
x=x.replace('</urlset>',''.join(f'<url><loc>{B}{u}</loc><lastmod>{D}</lastmod></url>\n' for u in ['/branchen']+['/branchen/'+s['slug'] for s in SEITEN])+'</urlset>');open(p,'w').write(x)
