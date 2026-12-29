Prüfmittel für Aufgabe 1.1 (Vektor-PDF-Export). Wird nicht ausgeliefert (tools/ steht in .vercelignore).
fixture.js  – Testzeichnung mit allen Formtypen (mkTest(fmt, or, {taf, crop, bg})). Enthält drei 100-mm-Referenzlinien
              (0,25 / 0,5 / 1,0 mm) und eine Bemaßung über 10.000 mm bei Maßstab 1:100.
ana.py      – misst mit PyMuPDF (alle PDF-Transformationen angewendet) Seitengröße, Vektorpfade, Texte, Bilder,
              Länge der Referenzlinien und Abstand der Maßhilfslinien.
