# Buchungswissen des Fibu-Baukastens

Hier steht, was der Baukasten über Buchungstechnik **sicher** weiß, und wie er **immer besser** wird. Die maschinenlesbare Fassung ist `buchungsmuster.yaml`. `skripte/buchungspruefung.py` vergleicht jeden Buchungssatz eines Pfads damit.

## So lernt der Baukasten dazu

1. **Vor dem Bauen:** `buchungsmuster.yaml` und diese Datei lesen. Was dort `verifiziert` steht, gilt als gesichert.
2. **Beim Bauen:** Für jeden neuen Buchungssatz Lösungsvorschläge der Lehrkraft suchen. Ohne Lösung bleibt er „neu“.
3. **Prüfen:** `python3 skripte/buchungspruefung.py <ordner>`. Das Skript
   - rechnet jede Aufgabe mit vielen Zufallszahlen durch (Soll gleich Haben, höchstens zwei Nachkommastellen, nie null oder negativ),
   - prüft die richtigen Testantworten,
   - meldet **NEUE Muster**, die noch nicht in `buchungsmuster.yaml` stehen.
4. **Neue Muster eintragen:** `--lernen` hängt sie mit `status: neu` an die Musterdatei an. Ohne Pfad geht es mit `skripte/wissen_aufnehmen.py` (siehe `SKILL.md`, „Wissen aufnehmen“): Es nimmt Buchungssätze aus Material auf, meldet **Widersprüche** zu bestätigten Mustern und prüft Soll = Haben. Die Rollen der Konten (VST, FORD, ERLOES …) stehen in `rollen.yaml`.
5. **Bestätigen lassen:** Die Lehrkraft bestätigt anhand von Lösungsvorschlag, Buch oder Klassenarbeit. Dann setzt Claude `status: verifiziert` und trägt Name, Technik und Quelle ein.
6. **Nach dem Thema:** Neue Erkenntnisse in den Abschnitt „Lernprotokoll“ unten schreiben (Fehler, die aufgefallen sind, Regeln, Besonderheiten der Lehrkraft).

Das Ziel: **Was einmal geprüft ist, wird nie wieder angezweifelt. Was neu ist, fällt sofort auf.**

## Regeln, die sich bewährt haben

### Grundmuster

| Merke | Regel |
| --- | --- |
| Soll gleich Haben | Jeder Buchungssatz geht auf. Die Probe steht in jeder Lösung. |
| Verbindlichkeit 4400 | Immer **brutto**. Einkauf: Haben. Gutschrift, Zahlung: Soll. |
| Vorsteuer 2600 | Einkauf: **Soll**. Gutschrift, Skonto: **Haben** (Berichtigung). |
| Umsatzsteuer 4800 | Verkauf: **Haben**. |
| Forderung 2400 | Verkauf: Soll (brutto). Zahlungseingang: Haben. |
| Rabatt in der Rechnung (Sofortrabatt) | Wird **nicht gebucht**. Gebucht wird der Nettobetrag danach. |
| Gutschrift | Ändert immer auch die Vorsteuer. Rücksendung: Menge und Wert sinken. Mängelrüge, Bonus: nur der Wert. |
| Skonto (Nettomethode) | Skonto **netto** auf das Nachlasskonto, Umsatzsteuer darauf als Vorsteuer-Berichtigung (Haben 2600). Bank bekommt Brutto minus Skonto brutto. |
| „Nicht skontierbar“ | Fracht, Transport, Verpackung, Montage stehen in der Rechnung, aber der Skonto gilt nur für den Warenwert, wenn der Beleg es sagt. |

### Werkstoffe: aufwands- und bestandsorientiert (Werkstoffkonten mit Unterkonten)

| Vorgang | bestandsorientiert | aufwandsorientiert |
| --- | --- | --- |
| Anfangsbestand | 2000 an 8000 | 2000 an 8000 |
| Einkauf | 2000, 2600 an 4400 | 6000, 2600 an 4400 |
| mit Bezugskosten | 2000, 2001, 2600 an 4400 | 6000, 6001, 2600 an 4400 |
| Bezugskosten einzeln | 2001, 2600 an 4400 | 6001, 2600 an 4400 |
| Rücksendung (Gutschrift) | 4400 an 2000, 2600 | 4400 an 6000, 2600 |
| Mängelrüge, Bonus | 4400 an 2002, 2600 | 4400 an 6002, 2600 |
| Zahlung mit Skonto | 4400 an 2800, 2002, 2600 | 4400 an 2800, 6002, 2600 |
| Umbuchung Bezugskosten | 2000 an 2001 | 6000 an 6001 |
| Umbuchung Nachlässe | 2002 an 2000 | 6002 an 6000 |
| Verbrauch | 6000 an 2000 | – |
| Inventurbestand | 8010 an 2000 | 8010 an 2000 |
| Bestandsmehrung | – | 2000 an 6000 |

(Für Fremdbauteile 201x/601x, Hilfsstoffe 202x/602x, Betriebsstoffe 203x/603x, Handelswaren 228x/608x gelten dieselben Muster.)
Quelle: Lösungsvorschläge der Lehrkraft (Cornelsen, Industriekaufleute 1, Lernfeld 5, Lernsituation 52). Belegt in `buchungsmuster.yaml`.

### Umsatzsteuer

| Vorgang | Buchung |
| --- | --- |
| Verkauf auf Ziel | 2400 an 5000, 4800 |
| Einkauf auf Ziel | 6000, 2600 an 4400 |
| Kauf einer Maschine | 0700, 2600 an 4400 |
| Verrechnung am Jahresende | 4800 an 2600 |
| Zahllast passivieren | 4800 an 8010 |
| Vorsteuerüberhang aktivieren | 8010 an 2600 |

### Absatz: Ausgangsrechnung und Korrekturen (Erzeugnisse 5000/5001, Handelswaren 5100/5101)

| Vorgang | Buchung |
| --- | --- |
| Ausgangsrechnung | 2400 an 5000 (bei Waren 5100) und 4800 |
| Weiterberechnete Verpackung und Transport | stehen netto in den Umsatzerlösen, kein Aufwandskonto |
| Sofortrabatt in der Rechnung | wird **nicht gebucht**, gebucht wird der Nettobetrag danach |
| Rücksendung (Gutschrift) | 5000 (5100) und 4800 an 2400 |
| Mängelrüge, Bonus (Kunde behält die Ware) | 5001 (5101) und 4800 an 2400 |
| Zahlungseingang mit Skonto (Nettomethode) | 2800, 5001 (5101) und 4800 an 2400 über den vollen Rechnungsbetrag |
| Umbuchung am Periodenende | 5000 an 5001, 5100 an 5101 |
| Eingangsrechnung für Vertriebskosten | 6040 (Verpackung), 6140 (Fracht), 6150 (Provision) und 2600 an 4400 |

Quelle: Lösungsvorschläge der Lehrkraft (Cornelsen, Industriekaufleute 1, Lernfeld 5, Lernsituation 53) und prüfungsnahe Aufgaben (Absatz KSK). Belegt in `buchungsmuster.yaml`.

### Anlagenwirtschaft: Kauf, Abschreibung, Verkauf (Anlagekonten 0530, 0700, 0830, 0840, 0860, 0870, Rolle ANLAGE)

| Vorgang | Buchung |
| --- | --- |
| Kauf auf Ziel (auch Nebenkosten einzeln) | Anlagekonto und 2600 an 4400 |
| Gutschrift (Mängelrüge) | 4400 an Anlagekonto und 2600 |
| Rechnungsausgleich mit Skonto (Nettomethode) | 4400 an 2800, Anlagekonto und 2600 |
| Rechnungsausgleich ohne Skonto | 4400 an 2800 |
| Abschreibung (direkt, keine Unterkonten) | 6520 an Anlagekonto |
| Abschluss | 8020 an 6520, 8010 an Anlagekonto (Buchwert) |
| Verkauf auf Ziel | 2400 an 5410 und 4800 (Nettopreis auf 5410) |
| Buchwertabgang | 6979 an Anlagekonto (zwei getrennte Sätze, Bruttomethode) |

Quelle: Cornelsen LF 5 Kapitel 8 und Lernsituation 54 mit Lösungen, IHK-Aufgaben Anlagenwirtschaft mit Lösungen. Alle 16 Muster hat die Lehrkraft am 2026-11-15 bestätigt (Status „verifiziert“). Bei vier davon (Abschluss von 5410 und 6979 über das GuV-Konto, Gewinn auf das Eigenkapital, Verkauf per Bank) gab es keine Lösung, die Bestätigung kommt von der Lehrkraft.
**Monatsregel (von der Lehrkraft festgelegt, belegt durch IHK 232401.6 und Lernsituation 11):** Kaufjahr: Kaufmonat zählt voll. Verkaufsjahr: nur bis zum Ende des Vormonats. Die Cornelsen-Regel (Verkaufsmonat zählt mit) gilt nicht.

## Typische Fehler (aus der Praxis)

- **Brutto und Netto verwechseln.** Die Verbindlichkeit und die Forderung stehen brutto, Aufwand, Erlöse und Bestand netto.
- **Vorsteuer bei der Gutschrift vergessen.** Auch beim Skonto muss sie berichtigt werden.
- **Skonto brutto auf das Nachlasskonto buchen** statt netto.
- **Zahllast-Frage** (steigt oder sinkt?): Gutschrift und Skonto **erhöhen** die Zahllast, weil die Vorsteuer sinkt.
- **Hauptkonto und Unterkonto vertauschen** bei der Umbuchung (Hauptkonto im Soll, Unterkonto im Haben).
- **Technik mischen:** Klasse-2-Konten gehören zur bestandsorientierten, Klasse-6-Konten zur aufwandsorientierten Buchung.
- **Rücksendung und Mängelrüge verwechseln.** Kommt die Ware zurück, wird direkt 5000/5100 gemindert. Behält der Kunde die Ware (Mängelrüge, Bonus, Skonto), steht der Nachlass auf 5001/5101.
- **Umsatzsteuer bei der Gutschrift vergessen.** Sie steht im Soll auf 4800. Der Erfolg wirkt aber nur mit dem Nettobetrag.
- **Skonto auf die Fracht rechnen**, obwohl der Beleg „Fracht nicht skontierbar“ sagt. Der Skonto gilt nur für den Warenwert.
- **Weiterberechnete Kosten auf ein Aufwandskonto buchen.** Was der Kunde zahlt, gehört in die Umsatzerlöse.
- **Den Sofortrabatt buchen.** Er steht schon in der Rechnung.
- **Anlagen:** Umsatzsteuer oder Kreditzinsen in die Anschaffungskosten rechnen; Nebenkosten auf ein Aufwandskonto buchen; Skonto auf ein Erfolgskonto statt auf das Anlagekonto; im Kaufjahr zwölf Monate rechnen; beim Verkauf den Buchwertabgang (6979) vergessen oder den Bruttopreis auf 5410 buchen.
- **Parameter-Raster:** Prozentsätze wie 2 % Skonto mit Umsatzsteuer führen zu Beträgen mit drei Nachkommastellen, wenn die Zahlen nicht auf ein passendes Raster gelegt werden (zum Beispiel Vielfache von 500). Das prüft `buchungspruefung.py`.

## Lernprotokoll

| Datum | Thema | Was wir gelernt haben |
| --- | --- | --- |
| 2026-11-06 | Umsatzsteuer | Aufbau Check-Pfad, Buchungsaufgaben mit Zahllast und Erfolg, Tipps in zwei Stufen. |
| 2026-11-09 | Beschaffung | 20 Muster gegen Lösungsvorschläge bestätigt, auch Abschluss (Verbrauch, Inventurbestand, Bestandsmehrung, Anfangsbestand über 8000). Steuerart-Frage entfällt, Zahllast nur gelegentlich. Skonto nur auf den Warenwert, wenn der Beleg es sagt. Gutschrift kann Rücksendung, Preisnachlass und gekürzte Bezugskosten enthalten. |
| 2026-11-15 | Absatz | Sieben neue Muster belegt (Rücksendung, Nachlass, Skonto, Umbuchung, Fracht-, Verpackungs- und Provisionsrechnung). Kernunterscheidung ist „Ware zurück oder beim Kunden?“. Skonto nur auf den Warenwert, wenn der Beleg es sagt. Der Erfolg wirkt nur mit dem Nettobetrag. Prüfungsmaterial: „2 an [5;6]“ heißt Forderung an Umsatzerlöse und Umsatzsteuer. Fehler im Material gefunden (2300 statt 2800 Bank, falsche Verweise auf Arbeitsblätter), Lösungen immer gegenrechnen. |
| 2026-11-15 | Anlagenwirtschaft | Zwölf Muster aus Cornelsen- und IHK-Lösungen, vier aus ergänzendem Material (ohne Lösung). Fehler im Material: Aufgabe 1b (S. 340) rechnet mit falschen Anschaffungskosten, „Alles klar?“ 3c/e und 4bb, AB 54.3. Verkaufsmonat: Cornelsen widerspricht IHK und Lernsituation 11. Die Lehrkraft hat entschieden: nur bis zum Vormonat, die Cornelsen-Regel gilt nicht. Degressiv: keine Lösung, Regel nicht bestätigt, deshalb später auf Wunsch der Lehrkraft ganz aus den Pfaden entfernt. Die Rolle ANLAGE fasst alle Anlagekonten zusammen. |
| _(neues Thema)_ | | |
