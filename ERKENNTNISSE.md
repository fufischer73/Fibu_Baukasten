# Erkenntnisse aus den bisherigen Fibu-Pfaden

Zusammengeführt aus „Umsatzsteuer prüfen“ (06.11.2026), „Buchungen im Beschaffungsprozess“ (09.11.2026) und „Absatzprozesse buchen“ (15.11.2026). Lies das **vor dem Interview** zu einem neuen Thema und ergänze es **nach** jedem Thema.

## 1 Zusammenarbeit mit der Lehrkraft

- **Sprache:** Deutsch mit Umlauten und korrekter Rechtschreibung. Schüler:innen duzen (Gruppenarbeit: „ihr“). Dateien für Lehrkräfte als **DOCX/XLSX** (ONLYOFFICE, die Schule stellt darauf um).
- **Erst fragen, dann bauen.** Material anfordern, lesen, **eine Frage pro Nachricht mit Vorschlag**, Gliederung vorlegen, auf Zusage warten. Sagt die Lehrkraft „wir diskutieren nur“ oder „prüfe erst und antworte, bevor du umbaust“, wird **nichts** gebaut.
- **Lösungen anfordern.** Aufgabenblätter ohne Lösungen reichen nicht. Die Lösungsvorschläge der Lehrkraft machen aus „vermutlich richtig“ „belegt“. Ohne Lösung offen sagen: „nicht bestätigt“.
- **Ehrlich berichten:** Was geprüft ist, was nicht (zum Beispiel nicht im echten Moodle getestet). Fehler sofort zugeben, auch eigene (ein YAML-Fehler im Repository wurde sofort korrigiert).
- **Wünsche vollständig abarbeiten** und danach kurz sagen, was umgesetzt ist und was bewusst nicht. Nichts stillschweigend ändern.
- **Freigabe** (`review: freigegeben`) nur auf ausdrückliche Aussage („alles freigegeben“). Danach neu bauen ohne `--entwuerfe`.
- **Was Gegenstand ist, bestimmt die Lehrkraft.** Beispiel: HGB § 255 gehört in eine andere Lernsituation und wird nicht abgefragt, UStG § 17 ist Hintergrund für die Vorsteuer-Korrekturen. Rechtsgrundlagen stehen in `quellen.yaml` nur als Nachweis.
- **Eigene Beispiele und Zahlen**, nie Schulbuchaufgaben nachbauen. Beispielfirma: **Wiesengrund Küchenmöbel GmbH** (nur Name und Produkte sind festgelegt, die übrigen Angaben der Seite „Unternehmen“ sind frei erfunden und müssen angepasst werden, wenn das Unterrichts-Modellunternehmen anders aussieht).
- **Fremde Repositories nicht verändern.** Der Baukasten von `dclausen01` bleibt unberührt; dieses Paket ist eine eigene Kopie (siehe NOTICE.md).

## 2 Didaktik

### Zwei Stufen

- **🌱 Schritt für Schritt** (Förderbereich, siehe FOERDERBEREICH.md) und **🎯 Überprüfung** mit Abschlusstest. Beide sofort frei.
- Überprüfung = **Check-Pfad**: Die Schüler:innen haben das Thema schon erarbeitet. Keine neuen Lerntexte, sondern Aufgaben. 3 bis 4 Module plus Abschlusstest. Stark reduzieren, wenn die Lehrkraft es sagt.

### Aufgaben

- **Belege als echte Belege** (`beleg:`: Rechnung, Gutschrift, Bonusabrechnung, Kontoauszug), nicht als Textaufgabe. Mit Parametern, damit die Parallelaufgabe andere Zahlen hat.
- **Jede Buchungsaufgabe nennt die Technik** (aufwands- oder bestandsorientiert), wenn das Thema beides kennt. Schwerpunkt: das, was die Prüfung verlangt.
- **Aufgabenarten** nach den prüfungsnahen Aufgaben der Lehrkraft: Buchungssatz bilden, Konten ankreuzen (Auswahl mit Tabelle Soll | an | Haben), Sachverhalt beurteilen (Multiple Choice), Beträge berechnen, T-Konten abschließen.
- **Steuerart-Frage** („Umsatzsteuer oder Vorsteuer?“) gibt es nicht mehr. **Zahllast** nur **gelegentlich**, **Erfolg** in ausgewählten Aufgaben. Im Förderbereich gar nicht.
- **Variation:** Gleiche Fälle mit verschiedenen Belegen (Fracht, Transport, Verpackung, Montage). Besonderheiten wie „nicht skontierbar“ in 1 bis 2 Aufgaben aufnehmen.
- **Interaktiv:** Tipps nur auf Klick und gestuft, zwei Versuche, falsche Felder rot, Lösung mit Rechenweg, Parallelaufgabe. Nicht nur „Lösung per Klick“.
- **Hilfen im Modul, nicht am Rand:** `:::hilfe <seite>` bettet Unternehmen, Kontenübersicht und Schemata als aufklappbare Kästen vor der ersten Aufgabe ein. Die Seitenleiste von Moodle ist lang und wird nicht gefunden.
- **Kurz-Check** mit 3 bis 4 Fragen je Modul, falsche Antworten sind typische Fehlvorstellungen. Beim Bauen werden die Antworten gemischt.
- **Abschlusstest** in beiden Welten (Moodle-Test aus `fragen/` und Web-Seite): 12 bis 17 Fragen, 20 Punkte, eine offene Frage zur Handbewertung.
- **Kontenplan der Lehrkraft** in `kurs.yaml` (`kontenplan:`, Nummern **in Anführungszeichen**). Ergänzungen aus der Übersicht der Lehrkraft einarbeiten.
- **Prüfungsaufgaben** der Lehrkraft nur als Stilvorlage. Keine Kammeraufgaben nachbauen.

## 3 Technik

- **YAML-Fallen:** Texte mit „: “ in Anführungszeichen (auch Titel!), Kommas in `{…}` quoten, Kontonummern wie `0700` immer als `"0700"`, in Übungen Platzhalter als `{{n}}` (doppelte Klammern), **Werte mit `{{` immer in Anführungszeichen**. `sed` auf Platzhalter kann `{{n}}` zu `{{{n}}}` machen. Danach immer `pruefen.py`.
- **Zahlenraster:** Prozent und Umsatzsteuer führen leicht zu drei Nachkommastellen. Zahlen auf passende Raster legen (zum Beispiel Vielfache von 500). `buchungspruefung.py` testet das mit vielen Zufallszahlen.
- **Belege (`beleg:`):** Felder siehe `referenzen/bausteine.md`. Keine Schlüssel `betrag` oder `antwort` im Beleg (sie werden als Formel gelesen). Beleg-Inhalt in Anführungszeichen.
- **Moodle-Test:** Der Beleg steht mit Inline-Stilen hinter dem Fragetext (feste Zahlen). Buchungssätze in einer Zeile (`4400 … an 2800 …`) werden zur Tabelle Soll | an | Haben, sobald die Konten vierstellig sind.
- **Prüfen vor jedem Bau:** `pruefen.py` (Inhalt), `buchungspruefung.py` (Rechnung und Muster), dann `alles.py`. Ausgabe in `ausgabe/` nie von Hand ändern.
- **Browser-Test** mit Playwright (Node): `skripte/selbsttest/` lässt einen Automaten alle lösbaren Aufgaben mit der Musterlösung ausfüllen. Das fängt Fehler, die die Rechnung nicht sieht.
- **Kursindex von Moodle:** Das Lernpaket schließt ihn beim Start (mehr Platz für Belege).

## 4 Moodle am BBZ

Siehe `referenzen/moodle-bbz.md`. Kurz:

- Moodle **4.5.12**, Unterabschnitt als **Plugin** (Eintrag „Unterabschnitt“ im Plus-Menü). Das Wiederherstellen aus der Sicherung legt Unterabschnitte richtig an.
- `moodle: {version: 4, unterabschnitte: stufen, unterabschnitt_name: …, start: false}`: ein Abschnitt, je Stufe ein Unterabschnitt.
- **Kurs-IDs sind am BBZ nicht sichtbar.** Darum **keine Abschnittsnummer** verwenden: Sicherung wiederherstellen, Unterabschnitt verschieben, leeren Unterabschnitt löschen. **Vorher den Kurs sichern.**
- Wiederherstellen nur **einmal**. Spätere Änderungen: nur die **Lernpakete (ZIP) austauschen**, nie neu wiederherstellen.

## 5 Quellen und Recht

- Jede Fachaussage in `quellen.yaml`. Status `verifiziert` nur, wenn Lösungsvorschläge, Buch oder amtlicher Text es belegen. Websuche bestätigt nur sekundär: Status bleibt „zu_pruefen“.
- Das Netzwerk der Arbeitsumgebung kann amtliche Seiten (zum Beispiel gesetze-im-internet.de) sperren. Dann ehrlich sagen und die Lehrkraft bitten, nachzulesen.
- Steuersätze, Fristen, Grenzen vor Wiederverwendung neu prüfen (Stand 2026: 19 % und 7 %, Kleinunternehmer 25.000 € und 100.000 €, Jahreserklärung bis 31. Juli, Voranmeldung bis zum 10., Kleinbetragsrechnung bis 250 €).

## 6 Ablauf (Kurzfassung, Details in SKILL.md)

1. Material anfordern (MATERIAL-CHECKLISTE.md), lesen, zusammenfassen.
2. Buchungswissen prüfen: Welche Muster sind gesichert, welche neu?
3. Interview (eine Frage pro Nachricht), Gliederung vorlegen, Zusage abwarten.
4. `neues_thema.py`, Module (Förder- und Überprüfungsstufe), Test, Quellen.
5. Prüfen, bauen, im Browser durchspielen.
6. Lehrkraft testet, Änderungen, Freigabe auf Ansage.
7. Moodle: Testkurs, echter Kurs, Lernpakete austauschen.
8. Wissen sichern: `buchungsmuster.yaml`, BUCHUNGSWISSEN.md (Lernprotokoll), ERKENNTNISSE.md ergänzen.

## 7 Erkenntnisse aus dem Absatz-Pfad (15.11.2026)

### Zusammenarbeit und Material
- **Lernfeld nicht raten.** Der erste Vorschlag (LF 6) war falsch, es war LF 5. Nachfragen oder aus dem Material ablesen.
- **Scans lesen.** Lernsituation und Lösungen kamen als Scan-PDF. Mit `pdftoppm -r 80 -png` Seite für Seite in Bilder umwandeln und ansehen, `pdftotext` liefert dort nichts. Zahlen der Lösungen immer nachrechnen (Beträge, Rundung).
- **Fehler im Material der Lehrkraft** offen melden: „2300 Bank“ statt 2800 in einer Ergänzungsseite, falsche Verweise auf Arbeitsblätter, abweichende Lösungen in prüfungsnahen Aufgaben, unterschiedliche Skontoregeln (mal auf alles, mal nur auf den Warenwert).
- **Gegenstand zuerst festlegen**, mit Ja- und Nein-Liste (Mahnwesen, Verjährung, Pflichtangaben UStG, Anlagenverkauf blieben draußen). Danach die Gliederung. Hilfsmittel, die die Lehrkraft nicht hat, selbst vorschlagen (Korrekturschema, Skonto-Schema, Merkzettel).
- **Kontenübersicht abgleichen:** Fehlende Konten aus Lehrbuch, Aufgaben und Lösungen sammeln (hier 5001, 5101, 6040, 6140, 6150) und Bezeichnungen aus dem Kontenrahmen der Lehrkraft übernehmen.
- **Freigabe:** Auch „stelle alles fertig, so dass es ohne Entwurf ist“ wurde als Freigabe gewertet. Im Zweifel einmal nachfragen.

### Didaktik
- **Kernunterscheidung im Absatz:** Kommt die Ware zurück (5000/5100) oder bleibt sie beim Kunden (5001/5101)? Sie steht im Merkzettel, im Korrekturschema, in jedem Modul und im Test.
- **Prüfungsstil statt Nachbau:** Das Konten-Ankreuzen der Prüfung wird nicht übernommen. Stattdessen **Buchungssatz bilden** mit denselben Ablenkern, dazu Multiple Choice „Welche Aussage trifft zu?“. Eine Datei `PRUEFUNGSBEZUG.md` hält fest, welche Prüfungsaufgabenart wo vorkommt.
- **Förderstufe:** Zuordnung mit einer dritten Kategorie „wird nicht gebucht“ (Sofortrabatt). Pro Modul ein Block „So fragt die Prüfung“. Ein Fall, vier Teilaufgaben, dann „Jetzt du“.
- **Erfolg und Zahllast** gelegentlich (Frage nach Richtung und Betrag), nie in der Förderstufe. Nur der Nettobetrag wirkt auf den Erfolg, die Umsatzsteuer nicht.
- **Stufe „Nachschlagen“** (Modul ohne Aufgaben mit allen Hilfsseiten) und **DOCX-Hilfsblatt** zum Ausdrucken: Die Seitenleiste im Moodle-Lernpaket wird nicht gefunden, ein eigenes Modul schon.
- **T-Konten** als einen Block `konten` in der Überprüfung. Er muss ausgeglichen sein: Salden (zum GuV-Konto, zur Schlussbilanz) werden vorgegeben, wenn dafür keine Lösung der Lehrkraft vorliegt.

### Technik
- **Belege auf dem Handy:** höchstens 3 bis 4 Spalten. Spalte „Pos.“ weglassen, Menge und Rabatt in die Bezeichnung („3 Stück Küchenzeile, 10 % Rabatt“), kurze Zeilentitel („Verpackung“ statt „Verpackungskosten“). Leere Zellen in Zahlenspalten sind jetzt erlaubt.
- **Raster:** 19 % Umsatzsteuer und Prozentsätze führen schnell zu drei Nachkommastellen. Preise in Zehnerschritten, Mengen in Fünferschritten, Nettobeträge als ganze Euro. Die Umsatzsteuer auf einen Bonus darf kaufmännisch gerundet werden, dann in der Aufgabe sagen.
- **Rechenfragen im Test mit Beleg und festen Zahlen:** `typ: zahl` darf ohne `parameter:` stehen (dann eine Antwort, kein Zufall) und kann einen `beleg:` tragen. Das ist näher an der Prüfung als Zufallszahlen. Zufallszahlen eignen sich eher für Übungen. Auch Multiple-Choice-Sachverhalte profitieren von einem Beleg (hier Frage 8 und 9 im Absatz-Test).
- **Punkte je Testfrage:** optionales Feld `punkte` (Auswahl, Zuordnung, Reihenfolge, offen). Standard ist 1. Rechenfragen zählen je Feld 1.
- **Selbsttest** löst jetzt auch Aufgaben mit Zahllast und Erfolg. Aufgaben mit Steuerart lässt er aus.
- **Browser-Test in Python:** `pip install playwright`, der vorhandene Browser unter `/opt/pw-browsers` wird genutzt.
- **YAML:** In `falsch_text`, `text` usw. immer Anführungszeichen, wenn „: “ vorkommt. Skripte und Erzeugungshilfen nicht in `material/` ablegen (wird in alle Pakete kopiert), sondern in `werkzeuge/`.
- **Mehrere Belege** in einer Aufgabe gehen als Liste unter `beleg:` (Rechnung und Kontoauszug).

### Kontenplan, Stammdaten, Wissensaufnahme (Beschlüsse vom 15.11.2026)
- **Zentraler Kontenplan** (`kontenplan.yaml`): Der **Schulplan** der Lehrkraft gilt, der IKR ergänzt nur. Neue Konten werden erst nach der Bestätigung eingetragen (Status „neu“, dann „verifiziert“). Beim Material und bei jedem Bau wird geprüft, ob Konten fehlen (`kontenpruefung.py`, läuft auch in `pruefen.py`). Im Absatz fehlten zuerst fünf Konten, und eine handgeschriebene Kontenübersicht hatte drei Konten vergessen, die in Aufgaben vorkamen.
- **Gemeinsame Stammdaten** (`stammdaten.yaml`): Im Absatz stand die Spedition mit einer anderen Straße als in der Beschaffung. Neue Firmen kommen zuerst in die Stammdaten, `stammdaten.py --pruefen` gleicht die Belege ab.
- **Wissen aufnehmen ohne Pfad** (`wissen_aufnehmen.py`): Widersprüche zu bestätigten Mustern werden gemeldet, nichts wird gespeichert, bevor die Lehrkraft entschieden hat. Die Rollen der Konten stehen in `rollen.yaml`, nicht mehr im Code.
- **Themenübersicht** (`THEMEN.md`) zeigt den Stand je Thema und die Zahl der bestätigten Muster.

### Moodle
- **Hauptweg am BBZ (Wunsch der Lehrkraft, 15.11.2026):** alles fertig vorbereiten. Kurssicherung `.mbz` einmal wiederherstellen, Unterabschnitt verschieben, leeren Abschnitt löschen. Die Lehrkraft hat beide Wege ausprobiert und das Vorbereitete bevorzugt, weil das Einrichten jeder Aktivität von Hand und das spätere Austauschen mühsamer ist. Änderungen später: nur Lernpakete (Paketdatei) tauschen. Nur ein geänderter Test: kleine Test-Sicherung `<test-id>_moodle4.mbz` (alten Test samt Fragen vorher löschen). Von Hand einrichten bleibt Alternative; Duplizieren der Lernpakete am BBZ ungetestet. **Moodle kennt keine Unterabschnitte in Unterabschnitten:** Arbeitet die Lehrkraft in einem vorhandenen Unterabschnitt, muss die Sicherung die Aktivitäten ohne eigenen Unterabschnitt liefern (`unterabschnitte: direkt`). Das wird im Interview abgefragt (SKILL.md, Frage 7).

## 9 Erkenntnisse aus dem Anlagen-Pfad (15.11.2026)

### Zusammenarbeit und Material
- **Widersprüche zwischen Quellen sofort melden und entscheiden lassen.** Beim Verkaufsmonat rechnet das Lehrbuch anders als die IHK-Lösung und das ergänzende Material. Die Lehrkraft hat die steuerliche Regel (bis zum Vormonat) festgelegt und die Cornelsen-Regel ausdrücklich verworfen (IHK und ein anderes Schulbuch rechnen anders). Bis zur Entscheidung habe ich Randtage (Verkauf am Monatsersten oder -letzten) gemieden. Wenn Cornelsen-Lösungen im Verkaufsjahr abweichen, steht ein Hinweis im Pfad.
- **Lösungen nachrechnen lohnt sich:** Gefunden wurden vier Fehler (Aufgabe 1b mit falschen Anschaffungskosten, ein Tippfehler ,89 statt ,80 mit Folgefehlern, ein falscher Haben-Betrag, die Zuordnung 8 bei AB 54.3). Der Cornelsen-Unterschied zeigt sich auch beim Verkaufsjahr.
- **Ergänzendes Material (hier Lernsituation 11) ist kein Maßstab:** Es hat keine Lösungen. Daraus abgeleitete Muster (Abschluss über das GuV-Konto, Gewinn auf das Eigenkapital) bleiben „neu“.
- **Gliederung und Konten gleichzeitig vorlegen:** Mit Voreinstellungen (degressiv, digitale Wirtschaftsgüter, Gegenstand) spart das eine Runde. Ein Satz „Passt das so?“ genügt.
- **Abschreibungskreislauf:** Erst gewünscht (Material von N. Böing, nboeing.de, eigene SVG-Grafik und Reihenfolge-Übung gebaut), dann von der Lehrkraft wieder herausgenommen: Er kommt später im Lernfeld Finanzierung. Gegenstand mit der Lehrkraft festlegen, bevor Zusatzwünsche gebaut werden. Die SVG-Idee und der Aufbau stehen in der Git-Historie des Anlagen-Pfads.

### Didaktik
- **Eine degressive Aufgabe** mit Wechsel zur linearen Abschreibung ist als Einzelaufgabe möglich: Der Satz wird vorgegeben, so braucht es kein Gesetz. Die Regel blieb „nicht bestätigt“, deshalb hat die Lehrkraft die degressive Aufgabe später aus beiden Anlagen-Pfaden entfernen lassen. Ohne Lösung oder Gesetzestext lieber früh weglassen oder die Lehrkraft vor dem Bau fragen.
- **Reihenfolge-Übung** (`typ: reihenfolge`) funktioniert in Modulen und im Test für Abläufe (im Anlagen-Pfad zuerst für den Abschreibungskreislauf gebaut, später entfernt).
- **Direktabschreibung:** Die Technik-Frage (aufwands- oder bestandsorientiert) entfällt bei Anlagen.

### Technik
- **Neue Rolle ANLAGE** (`0\d{3}` in `rollen.yaml`): Ein Muster gilt für alle Anlagekonten. Das alte Muster „0700 + Vorsteuer an Verbindlichkeiten“ wurde auf ANLAGE verallgemeinert.
- **Stammdaten:** Neue Gruppen `anlagen` (Lieferanten) und `anlagenkaeufer` (Kunden mit `gruppe: anlagen`) in `stammdaten.yaml` und `stammdaten.py --seite --gruppen anlagen anlagenkaeufer`.
- **YAML:** Auch `erklaerung:` und `titel:` im Kopf einer Übung brauchen Anführungszeichen, wenn „: “ vorkommt (zum Beispiel „Zeitanteilig im Kaufjahr: …“). Danach `pruefen.py`.
- **Zahlenraster für Anlagen:** AK = Vielfaches von 1.440 bei 6 Jahren Nutzungsdauer (mal 9 oder 5 Monate), Verkaufspreise als Formel (Buchwert plus 1.400), damit Gewinn und Verlust ohne negative Beträge in den Feldern auskommen.
- **SVG in Seiten** (inline im Markdown ohne Leerzeilen) funktioniert, auch im Handy-Layout. Beschriftungen im Ellipsenradius halten (Texte kürzen).
- **Moodle:** Der Pfad wurde noch nicht im Testkurs getestet. Der Modus `direkt` mit Trennbeschriftungen (aus dem Absatz-Pfad) ist weiter ungeprüft.

### Zweiter Pfad zum selben Thema ohne Buchungssätze (10.12.2026)
- **Zusätzlicher Pfad statt Ersatz:** Die Lehrkraft wollte einen weiteren Pfad neben dem freigegebenen. Er liegt als Ordner `verstehen/` im selben Repository (ein neues Repository konnte die Arbeitsumgebung nicht anlegen). Der erste Pfad bleibt unverändert.
- **Vorgehen:** Ordner kopieren, jede Buchungsaufgabe ersetzen: `buchung` wird `rechnen` (Beträge, Überweisungsbetrag, Buchwert), `konten` wird `zuordnung` („Erfolgsrechnung oder Bilanz?“), Kontonummern und Kontenübersicht entfallen. Ein Wirkungsschritt („Was steigt, sinkt, bleibt gleich?“) ersetzt den Buchungssatz in der Förderstufe.
- **Gegenstand enger als erwartet:** „Alles, aber ohne Buchungssätze“ hieß dann doch ohne Modul U4 (Verkauf, digitale Wirtschaftsgüter). Nachfragen, was „alles“ umfasst, bevor die Gliederung steht.
- **Test:** 15 Fragen, 20 Punkte: acht Rechenfragen mit Beleg (zwei davon mit zwei Feldern), Beurteilungen, Zuordnungen, Formelauswahl, eine offene Frage. Zuordnung mit mehreren Elementen kann 2 Punkte tragen.
- **Prüfungen:** `buchungspruefung.py` meldet „0 Buchungssätze“, das ist hier richtig. `selbsttest.py` löst alle Rechenaufgaben.

### BBZ-Design (10.12.2026)
- **Neue Option `design: bbz` in der kurs.yaml:** `vorlage/assets/css/design-bbz.css` überschreibt nur Farb- und Schriftvariablen aus `style.css`. Farben aus dem BBZ-Logo (Blau #3A75BA, Rot #E52927, Schwarz), Schrift Inter (variabel, lokal eingebunden, SIL OFL). Ohne Angabe bleibt das bisherige Design. Andere Pfade (Absatz, Beschaffung, Umsatzsteuer) sind unverändert.
- **Kontrast:** Links und Buttons nutzen ein etwas dunkleres Blau (#2F65A8), damit weiße Schrift gut lesbar bleibt. Das Logo-Rot dient nur als Akzent (kleine Balken, Logo-Quadrat), Fehlerfarbe ist ein dunkleres Rot. Dunkelmodus hat eigene hellere Farben.
- **Lernpakete:** `lernpakete.py` nimmt das Design-CSS und die Schrift Inter nur auf, wenn die Seiten es einbinden.
- **Hilfsblätter (DOCX)** bekamen dieselben Farben, aber weiter die Schrift Arial: Inter ist auf Schulrechnern nicht sicher installiert.

## 8 Offene Punkte (Stand 15.11.2026, bitte zu Beginn eines neuen Themas die Lehrkraft danach fragen)

- **Moodle-Testkurs:** Die Lehrkraft hat die Sicherungen des Absatz-Pfads im Testkurs eingespielt. Das Ergebnis ist hier noch nicht festgehalten. Ungetestet am BBZ waren: Textfelder als Trenner in der Kurssicherung, Modus `direkt`, die kleine Test-Sicherung (`<test-id>_moodle4.mbz`) und das Duplizieren von Lernpaketen. **Nachfragen und die Antwort hier eintragen.**
- **Pull Request:** Die Erweiterungen aus dem Absatz-Pfad liegen auf dem Branch `claude/modest-sagan-7c000q` (Pull Request #1). Solange er nicht in `main` ist, im Startprompt den Branch nennen. Danach kann der Absatz-Pfad seine Kopie des Kontenplans aus der `kurs.yaml` entfernen.
- **Themenübersicht:** Das Lernfeld des Umsatzsteuer-Pfads fehlt in `themen.yaml`. Neue Themen dort eintragen und `python3 skripte/themen.py --schreiben` ausführen.
- **Kontenplan:** Er enthält derzeit nur den Schulplan (71 Konten, davon 0700, 0840 und 0870 für Anlagen). Für neue Themen werden fehlende Konten (zum Beispiel Abschreibungen) mit `kontenpruefung.py --liste` abgeglichen und der Lehrkraft vorgelegt.
- **Moodle-Struktur:** Vor dem Bau fragen, ob die Lehrkraft in einem vorhandenen Unterabschnitt arbeitet (`direkt`) oder ob ein Abschnitt mit Unterabschnitt(en) entstehen soll (`flach`, `stufen`). Hauptweg ist die fertige Kurssicherung.
