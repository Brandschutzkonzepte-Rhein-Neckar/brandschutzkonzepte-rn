Tests zum vektorbasierten PDF-Import (Entwicklungsaufgabe 1.2)
Nur lokal ausführen. Kunden-PDFs gehören NICHT ins Repository; die Skripte erwarten sie in einem lokalen Ordner (vh.py, P=...).
kette.js / vergl.py   Technische Kette: lesen, filtern, einbetten, Bildvergleich mit MuPDF und Poppler
synth.py / synth.js   Sonderfälle: verschachtelte Gruppen, ausgeschaltete Ebenen, Anmerkungen, nicht eingebettete Schriften
t1.py  Hauptabnahme (Referenzplan) mit echten Klicks
t2.py  alle Testdateien in Originalgröße, Export gegen Original
t3.py  Messen, Umrechnen, Ebenen, mehrere Seiten, Fehlerfälle
t4.py  echte lokale Datenbank (tools/datenbank-test), zwei Geräte, Verhalten der Version 1.1.4
t5.py  Tablet- und Handybreite (Bilder)
t6.py  Kundenausgabe gegen Arbeitsstand: was ist wirklich noch in der Datei
t7.py  Versionsschutz: 1.1.4, Zwischenstand und zuvor veröffentlichter Stand auf derselben lokalen Datenbank
t8.py  ausgelieferte Testumgebung (tools/testumgebung) mit echten Sicherheitsregeln, Mac- und iPad-Größe
d2.py + aussen.py  Kundenausgabe aller Testdateien, unabhängig mit MuPDF und Poppler geprüft
t9.py  Grundriss automatisch erstellen: Geometrie, Bearbeitbarkeit, Maßstab
t10.py  Vollständigkeit: Treppen, Aufzüge, Balkone, dünne Wände, Maßstab, Export
t11.py  Pläne verschiedener Büros: übernehmen, exportieren (Pläne liegen nicht im Repo)
