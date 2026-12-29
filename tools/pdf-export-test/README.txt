Prüfmittel für Aufgabe 1.1 (Vektor-PDF-Export). Wird nicht ausgeliefert (tools/ steht in .vercelignore).
fixture.js  – Testzeichnung mit allen Formtypen (mkTest(fmt, or, {taf, crop, bg})). Enthält drei 100-mm-Referenzlinien
              (0,25 / 0,5 / 1,0 mm) und eine Bemaßung über 10.000 mm bei Maßstab 1:100.
ana.py      – misst mit PyMuPDF (alle PDF-Transformationen angewendet) Seitengröße, Vektorpfade, Texte, Bilder,
              Länge der Referenzlinien und Abstand der Maßhilfslinien.
plans.js     – realistische Testpläne (FRP A3 quer, FRP A4 hoch, Feuerwehr-Geschossplan, Laufkarte V/R) und
               Maßstabsprüfblätter A4/A3 als Editor-Zeichnungen (mkPlans()); werden mit exportEd exportiert.
blatt_ana.py – misst in den Prüfblättern Referenzlinien, Quadrat, Linienstärken, Schriftgrößen, Transparenzen.
hatch.py     – vergleicht Schraffur (Gebäudeschnitt) zwischen Browser-Rendering und PDF bei 1200 dpi.
