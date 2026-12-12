#!/usr/bin/env python3
"""Arbeitsblätter als PDF: Aufgaben und Lösungen je Modul und für den Abschlusstest, zum Ausdrucken oder Verteilen
(zum Beispiel, wenn Schüler:innen den Moodle-Kurs nicht laden können).

    python3 skripte/arbeitsblaetter.py <ordner> [--ziel <verzeichnis>]

Voraussetzung: Die Web-Version ist gebaut (skripte/alles.py), denn Stylesheet und Schrift kommen aus <ordner>/ausgabe/web/assets.
Ergebnis (Standard: <ordner>/ausgabe/pdf):
    <id>_Aufgaben.pdf, <id>_Loesungen.pdf        je Modul (f1, f2, u1 …)
    Abschlusstest_Aufgaben.pdf, …_Loesungen.pdf   aus fragen/
    Nachschlagen_Hilfen.pdf                       alle Hilfsseiten (Schemata, Merkzettel, Unternehmen …)
    Alle_Aufgaben.pdf, Alle_Loesungen.pdf         alles zusammen

Parameter-Aufgaben erscheinen mit ihren Startwerten, Formeln werden ausgerechnet. Buchungsaufgaben (typ buchung, konten) und
Reihenfolge-Aufgaben unterstützt das Skript bewusst nicht (der Pfad „ohne Buchungssätze“ braucht sie nicht).
"""
import argparse
import html
import re
import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bausteine import Uebersetzer, formel_wert, lies_uebung  # noqa: E402
from gemeinsam import Kurs, beleg_html  # noqa: E402

ESC = html.escape
NIVEAU = {"basis": "Basis", "plus": "Plus", "kreativ": "Kreativ", "pflicht": "Pflicht"}
KAESTCHEN = "☐"


# ---------------------------------------------------------------- Zahlen und Platzhalter
def de(n, stellen=2):
    s = f"{n:,.{stellen}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def euro(n):
    return de(n) + " €"


def zahl(n):
    """Ganzzahlig ohne Nachkommastellen, sonst bis zu zwei Stellen; Tausenderpunkte ab 1000."""
    if abs(n - round(n)) < 1e-9:
        return f"{round(n):,}".replace(",", ".")
    return de(n).rstrip("0").rstrip(",")


PLATZ = re.compile(r"\{\{(=?)\s*([^{}:]+?)\s*(?::(\w+))?\s*\}\}")


def ersetze(text, vars):
    if not isinstance(text, str) or "{{" not in text:
        return text

    def f(m):
        wert = formel_wert(m.group(2), vars) if m.group(1) else vars[m.group(2).strip()]
        return euro(wert) if m.group(3) == "eur" else zahl(wert)
    return PLATZ.sub(f, text)


def tief(o, vars):
    if isinstance(o, str):
        return ersetze(o, vars)
    if isinstance(o, list):
        return [tief(x, vars) for x in o]
    if isinstance(o, dict):
        return {k: tief(v, vars) for k, v in o.items()}
    return o


def startwerte(par):
    return {k: (v.get("start") if isinstance(v, dict) else v) for k, v in (par or {}).items()}


def feldwert(f, vars):
    if f.get("formel") is not None:
        w = formel_wert(str(f["formel"]), vars)
        return round(w, f.get("runden", 2)) if f.get("runden") is not None else round(w, 2)
    return float(f["antwort"])


def feldtext(f, vars):
    w = feldwert(f, vars)
    einheit = f.get("einheit") or ""
    if einheit == "€":
        return euro(w)
    return (zahl(w) + (" " + einheit if einheit else "")).strip()


# ---------------------------------------------------------------- HTML-Bausteine
class Druck(Uebersetzer):
    """Wie der Web-Übersetzer, aber :::uebung wird zu einem druckbaren Aufgabenkasten und :::hilfe zu einem Verweis."""

    def __init__(self, loesung, kontenplan=None, **kw):
        super().__init__(**kw)
        self.loesung = loesung
        self.kontenplan = kontenplan or {}
        self.nr = 0

    def _hilfe(self, rest):
        name = rest.split()[0] if rest.split() else ""
        s = self.seiten.get(name, {})
        titel = f'{s.get("icon", "")} {s.get("titel", name)}'.strip()
        return f'<div class="hilfehinweis">Hilfe: <b>{ESC(titel)}</b> (siehe Heft „Nachschlagen“)</div>'

    def _uebung(self, inhalt):
        d, fehler = lies_uebung(inhalt, self.kontenplan)
        if fehler:
            raise SystemExit("Übung fehlerhaft: " + "; ".join(fehler))
        self.nr += 1
        return aufgabe_html(d, self, self.loesung).replace("</table>", "</table >")


# Sätze, die nur für die interaktive Fassung gelten, werden für das Papier umformuliert
PAPIER = [
    (" Die Tipps helfen dir. Es gibt keine Zeitgrenze und keine Note.", " Es gibt keine Zeitgrenze und keine Note."),
    ("Bei jeder Aufgabe gibt es zwei Versuche und Tipps. Danach folgt eine ähnliche Aufgabe mit anderen Zahlen.", "Rechne die Aufgaben selbst. Die Lösungen stehen im Lösungsblatt."),
    (" Die Hilfen findest du zum Aufklappen. Pro Aufgabe hast du zwei Versuche, danach siehst du die Lösung und bekommst eine Parallelaufgabe mit anderen Zahlen.", " Die Hilfen findest du im Heft „Nachschlagen“. Die Lösungen stehen im Lösungsblatt."),
    (" Pro Aufgabe hast du zwei Versuche, danach siehst du die Lösung und bekommst eine Parallelaufgabe mit anderen Zahlen.", " Die Lösungen stehen im Lösungsblatt."),
    (" Die Hilfen findest du zum Aufklappen. Pro Aufgabe hast du zwei Versuche.", " Die Hilfen findest du im Heft „Nachschlagen“."),
    ("## Hilfen zum Aufklappen", "## Hilfen"),
    ("Klappe auf, was du suchst.", "Schlage im Heft „Nachschlagen“ nach."),
    ("Das brauchst du bei den Aufgaben. Klappe auf, was du suchst.", "Das brauchst du bei den Aufgaben. Schlage im Heft „Nachschlagen“ nach."),
]


def papier(text):
    # Download-Abschnitte („## Zum Ausdrucken“ …) gehören nur in die interaktive Fassung, nicht ins PDF selbst
    text = re.sub(r"## (Alles zum Ausdrucken|Zum Ausdrucken|Abschlusstest zum Ausdrucken)[^\n]*\n.*?(?=\n## |\Z)", "", text, flags=re.S)
    for a, b in PAPIER:
        text = text.replace(a, b)
    return text


def md(u, text):
    return u.block(text or "")


BELEG_RECHTS = re.compile(r"^[+\-–−]?\s*[\d.,\s]+\s*(€|%|EUR|Stück|m|l|kg|Liter|Meter)?$")


def beleg_druck(b):
    """Beleg mit denselben CSS-Klassen wie in der Web-Version (style.css), druckfähig."""
    if isinstance(b, list):
        return '<div class="beleg-gruppe">' + "".join(beleg_druck(x) for x in b) + "</div>"
    e = lambda x: ESC(str(x if x is not None else ""))
    stil = re.sub(r"[^a-z]", "", str(b.get("stil") or "rechnung"))
    o = [f'<div class="beleg beleg-{stil}"><div class="beleg-kopf"><div class="beleg-firma"><div class="beleg-firmenname">{e(b.get("firma"))}</div>'
         + (f'<div class="beleg-firmazeile">{e(b.get("firma_zeile"))}</div>' if b.get("firma_zeile") else "")
         + f'</div><div class="beleg-art">{e(str(b.get("art") or "").upper())}</div></div>']
    if b.get("empfaenger") or b.get("info"):
        an = (f'<div class="beleg-absenderzeile">{e(b.get("absender_zeile"))}</div>' if b.get("absender_zeile") else "") + "".join(f"<div>{e(z)}</div>" for z in b.get("empfaenger") or [])
        info = "".join(f'<tr><td class="beleg-k">{e(r[0])}</td><td class="beleg-v">{e(r[1])}</td></tr>' for r in b.get("info") or [])
        o.append(f'<div class="beleg-mitte"><div class="beleg-anschrift">{an}</div><table class="beleg-info">{info}</table></div>')
    sp = b.get("spalten") or []
    if sp:
        zl = b.get("zeilen") or []
        leer = lambda x: str(x if x is not None else "").strip() == ""
        re_ = [any(not leer(z[i]) for z in zl) and all(leer(z[i]) or BELEG_RECHTS.match(str(z[i]).strip()) for z in zl) for i in range(len(sp))]
        head = "".join(f'<th class="{"re" if re_[i] else ""}">{e(s)}</th>' for i, s in enumerate(sp))
        rows = "".join("<tr>" + "".join(f'<td class="{"re" if re_[i] else ""}">{e(c)}</td>' for i, c in enumerate(z)) + "</tr>" for z in zl)
        o.append(f'<div class="beleg-tabelle"><table class="beleg-pos"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>')
    if b.get("summen"):
        rows = "".join(f'<tr class="{"fett" if len(z) > 2 and z[2] else ""}"><td>{e(z[0])}</td><td class="re">{e(z[1])}</td></tr>' for z in b["summen"])
        o.append(f'<div class="beleg-tabelle"><table class="beleg-summen">{rows}</table></div>')
    if b.get("text"):
        o.append(f'<div class="beleg-text">{e(b["text"])}</div>')
    if b.get("bedingungen"):
        o.append(f'<div class="beleg-bedingungen">{e(b["bedingungen"])}</div>')
    if b.get("fuss"):
        o.append(f'<div class="beleg-fuss">{e(b["fuss"])}</div>')
    o.append("</div>")
    return "".join(o)


def beleg_teil(b):
    return beleg_druck(b) if b else ""


def kopf(d, u):
    niv = NIVEAU.get(d.get("niveau", "basis"), "Basis")
    mins = f' <span class="min">{ESC(str(d["minuten"]))} min</span>' if d.get("minuten") else ""
    return (f'<div class="aufg-kopf"><span class="lvl">{niv}</span> <b>{ESC(d["titel"])}</b>{mins}</div>')


def aufgabe_html(d, u, loesung):
    vars = startwerte(d.get("parameter"))
    d = tief(d, vars)
    typ = d["typ"]
    teile = ['<div class="aufg">', kopf(d, u)]
    if not loesung:
        teile.append(f'<div class="aufg-text">{md(u, d.get("text"))}</div>')
        teile.append(beleg_teil(d.get("beleg")))
    if typ == "auswahl":
        teile.append(auswahl(d, loesung))
    elif typ == "zuordnung":
        teile.append(zuordnung(d, loesung))
    elif typ == "rechnen":
        teile.append(rechnen(d, vars, loesung, u))
    elif typ == "luecken":
        teile.append(luecken(d, loesung))
    else:
        raise SystemExit(f"Aufgabentyp „{typ}“ wird in den Arbeitsblättern nicht unterstützt ({d['titel']}).")
    teile.append("</div>")
    return "".join(teile)


def auswahl(d, loesung):
    opt = d["optionen"]
    if loesung:
        richtig = [o for o in opt if o.get("korrekt")]
        z = ['<div class="loes"><b>Richtig:</b> ' + "; ".join(ESC(re.sub(r"\*\*", "", o["text"])) for o in richtig) + "</div>"]
        if d.get("erklaerung"):
            z.append(f'<div class="loes">{ESC(d["erklaerung"])}</div>')
        return "".join(z)
    return "<ul class=\"opt\">" + "".join(f'<li>{KAESTCHEN} {ESC(o["text"])}</li>' for o in opt) + "</ul>"


def zuordnung(d, loesung):
    kat = d["kategorien"]
    z = []
    if not loesung:
        z.append('<div class="kat">Kategorien: ' + " &nbsp;|&nbsp; ".join(f"<b>{ESC(k)}</b>" for k in kat) + "</div>")
    z.append('<table class="zu"><tr><th>Angabe</th><th>' + ("Lösung" if loesung else "Deine Zuordnung") + "</th></tr>")
    for e in d["elemente"]:
        z.append(f'<tr><td>{ESC(e["text"])}</td><td>' + (ESC(e["kategorie"]) if loesung else "") + "</td></tr>")
    z.append("</table>")
    if loesung and d.get("erklaerung"):
        z.append(f'<div class="loes">{ESC(d["erklaerung"])}</div>')
    return "".join(z)


def rechnen(d, vars, loesung, u):
    z = ['<table class="rech">']
    for f in d["felder"]:
        z.append(f'<tr><td>{ESC(f["label"])}</td><td class="feld">' + (ESC(feldtext(f, vars)) if loesung else "") + "</td>"
                 + (f'<td class="einh">{ESC(f.get("einheit") or "")}</td>' if not loesung else "<td></td>") + "</tr>")
    z.append("</table>")
    if loesung and d.get("loesungsweg"):
        z.append(f'<div class="loes weg"><b>Rechenweg:</b> {md(u, d["loesungsweg"])}</div>')
    return "".join(z)


def luecken(d, loesung):
    text = d["lueckentext"]
    ids = re.findall(r"\[\[(\w+)\]\]", text)
    if loesung:
        t = re.sub(r"\[\[(\w+)\]\]", lambda m: f'<b class="gef">{ESC(d["loesung"][m.group(1)])}</b>', ESC(text).replace("[[", "[[").replace("]]", "]]"))
        return f'<div class="luecke">{t}</div>'
    t = re.sub(r"\[\[(\w+)\]\]", lambda m: f'<span class="blank">({ids.index(m.group(1)) + 1}) ________</span>', ESC(text))
    opt = []
    for i, k in enumerate(ids, 1):
        wahl = [d["loesung"][k]] + list((d.get("ablenker") or {}).get(k) or [])
        wahl = sorted(wahl, key=lambda w: (hash_stabil(k + w)))
        opt.append(f"<li><b>({i})</b> " + " &nbsp;|&nbsp; ".join(ESC(w) for w in wahl) + "</li>")
    return f'<div class="luecke">{t}</div><ul class="opt">{"".join(opt)}</ul>'


def hash_stabil(s):
    h = 0
    for c in s:
        h = (h * 31 + ord(c)) % 1000003
    return h


# ---------------------------------------------------------------- Kurz-Check und Test
def kurzcheck(modul, loesung):
    if not modul.get("kurzcheck"):
        return ""
    z = ['<div class="aufg kurz"><div class="aufg-kopf"><b>Kurz-Check</b></div>']
    for i, q in enumerate(modul["kurzcheck"], 1):
        ant = q["antworten"]
        z.append(f'<div class="frage"><b>{i}. {ESC(q["frage"])}</b>')
        if loesung:
            z.append(f'<div class="loes"><b>Richtig:</b> {ESC(ant[q["richtig"] - 1])}</div>')
        else:
            z.append('<ul class="opt">' + "".join(f"<li>{KAESTCHEN} {ESC(a)}</li>" for a in ant) + "</ul>")
        z.append("</div>")
    z.append("</div>")
    return "".join(z)


def test_html(fragen, loesung, u):
    z = []
    gesamt = 0
    for i, q in enumerate(fragen, 1):
        typ = q["typ"]
        vars = startwerte(q.get("parameter") and {k: {"start": v.get("min")} for k, v in q["parameter"].items()})
        pt = len(q["antworten"]) if typ == "zahl" else q.get("punkte", 1)
        gesamt += pt
        z.append(f'<div class="aufg"><div class="aufg-kopf"><b>Frage {i}: {ESC(q["titel"])}</b> <span class="min">{pt} Punkt{"e" if pt != 1 else ""}</span></div>')
        if not loesung:
            z.append(f'<div class="aufg-text">{md(u, q.get("aufgabe"))}</div>')
            z.append(beleg_teil(q.get("beleg")))
        if typ == "single_choice":
            z.append(auswahl({"optionen": q["optionen"], "erklaerung": q.get("erklaerung")}, loesung))
        elif typ == "zahl":
            felder = [{"label": a["label"], "formel": a.get("formel"), "antwort": a.get("antwort"), "einheit": a.get("einheit"), "runden": a.get("runden")} for a in q["antworten"]]
            z.append(rechnen({"felder": felder, "loesungsweg": q.get("loesungsweg")}, vars, loesung, u))
        elif typ == "zuordnung":
            z.append(zuordnung({"kategorien": q["kategorien"], "elemente": q["elemente"], "erklaerung": q.get("erklaerung")}, loesung))
        elif typ == "offen":
            if loesung:
                z.append(f'<div class="loes"><b>Musterlösung:</b> {ESC(q["musterloesung"])}</div>')
                if q.get("kriterien"):
                    z.append("<ul class=\"opt\">" + "".join(f'<li>{ESC(k["kriterium"])} ({k["punkte"]} Punkt{"e" if k["punkte"] != 1 else ""})</li>' for k in q["kriterien"]) + "</ul>")
            else:
                z.append('<div class="zeilen">' + "".join('<div class="zeile"></div>' for _ in range(int(q.get("zeilen", 6)))) + "</div>")
        else:
            raise SystemExit(f"Fragetyp „{typ}“ wird in den Arbeitsblättern nicht unterstützt (Frage {i}).")
        z.append("</div>")
    return "".join(z), gesamt


# ---------------------------------------------------------------- Seite und PDF
CSS = """
@page { size: A4; margin: 16mm 15mm 18mm 15mm; }
html, body { background: #fff !important; color: #15191f; }
body { font-size: 10.2pt; line-height: 1.45; max-width: none; margin: 0; }
h1 { font-size: 19pt; margin: 0 0 .2em; }
h2 { font-size: 13pt; margin: 1.2em 0 .4em; border: 0; }
h2::before { height: 3px; margin-bottom: .3rem; }
h3 { font-size: 11.5pt; margin: 1em 0 .3em; }
.dokkopf { border-bottom: 3px solid #3a75ba; padding-bottom: .5em; margin-bottom: .9em; }
.dokkopf .sub { color: #55606d; font-size: 9.5pt; }
.namen { margin-top: .6em; font-size: 9.5pt; color: #333; }
.namen span { display: inline-block; border-bottom: 1px solid #888; min-width: 6cm; margin-right: 1cm; }
.aufg { border: 1px solid #c8d2e0; border-left: 4px solid #3a75ba; border-radius: 6px; padding: .5em .8em; margin: .7em 0; break-inside: avoid; }
.aufg.kurz { border-left-color: #e52927; }
.aufg-kopf { font-size: 10.5pt; margin-bottom: .25em; }
.lvl { background: #2b5a96; color: #fff; border-radius: 99px; padding: 0 .5em; font-size: 8pt; font-weight: 700; margin-right: .3em; }
.min { color: #55606d; font-size: 8.5pt; margin-left: .4em; }
.aufg-text p { margin: .25em 0; }
.opt { list-style: none; margin: .3em 0; padding-left: .2em; }
.opt li { margin: .15em 0; }
.kat { margin: .3em 0; font-size: 9.5pt; }
table.zu, table.rech { border-collapse: collapse; width: 100%; margin: .3em 0; }
table.zu td, table.zu th { border: 1px solid #b9c4d4; padding: .25em .5em; text-align: left; vertical-align: top; }
table.zu th { background: #e7eef7; font-size: 9pt; }
table.zu td:first-child { width: 58%; }
table.rech td { padding: .22em .4em; vertical-align: bottom; border: 0; }
table.rech td.feld { border: 0; border-bottom: 1px solid #555; width: 4.2cm; text-align: right; font-weight: 600; }
table.rech td.einh { width: 1.8cm; color: #444; }
table.rech td:first-child { width: auto; }
.loes { background: #e1f0e6; border-left: 3px solid #2f7a4a; padding: .3em .6em; margin: .35em 0; font-size: 9.8pt; }
.loes p { margin: .15em 0; }
.hilfehinweis { color: #55606d; font-size: 9.2pt; margin: .2em 0; }
.luecke { margin: .4em 0; line-height: 1.8; }
.blank { color: #555; }
.gef { background: #e1f0e6; padding: 0 .25em; border-radius: 3px; }
.zeilen .zeile { border-bottom: 1px solid #999; height: 1.35em; }
.box, .notiz, .tipp, .achtung, .kasten { break-inside: avoid; }
.table-wrap { overflow: visible; }
table { border-collapse: collapse; }
td, th { border: 1px solid #c8d2e0; padding: .25em .5em; }
.lernziele ul { margin: .2em 0 .4em 1.2em; }
.seitenumbruch { break-before: page; }
.beleg-gruppe { display: block; margin: .3rem 0; }
.beleg { break-inside: avoid; font-size: 9pt; padding: .7rem .9rem; margin: .4rem 0; max-width: 17cm; box-shadow: none; }
.beleg-firmenname { font-size: 13pt; } .beleg-art { font-size: 10pt; }
"""


def dokument(titel, untertitel, inhalt, webordner, mit_namen):
    namen = '<div class="namen"><span>Name:&nbsp;</span><span>Klasse:&nbsp;</span><span style="min-width:3.5cm">Datum:&nbsp;</span></div>' if mit_namen else ""
    css_dir = Path(webordner).resolve() / "assets" / "css"
    return f"""<!doctype html><html lang="de"><head><meta charset="utf-8"><title>{ESC(titel)}</title>
<link rel="stylesheet" href="file://{css_dir}/style.css">
<link rel="stylesheet" href="file://{css_dir}/design-bbz.css">
<style>{CSS}</style></head><body>
<div class="dokkopf"><h1>{ESC(titel)}</h1><div class="sub">{ESC(untertitel)}</div>{namen}</div>
{inhalt}
</body></html>"""


def pdf_aus_html(browser, html_text, ziel, tmp, fusszeile):
    datei = Path(tmp) / (Path(ziel).stem + ".html")
    datei.write_text(html_text, encoding="utf-8")
    page = browser.new_page()
    page.goto(f"file://{datei}")
    page.wait_for_load_state("networkidle")
    page.evaluate("document.fonts.ready")
    foot = (f'<div style="font-family:Arial,sans-serif;font-size:8px;color:#666;width:100%;text-align:center">{ESC(fusszeile)} · Seite '
            '<span class="pageNumber"></span> von <span class="totalPages"></span></div>')
    page.pdf(path=str(ziel), format="A4", print_background=True, display_header_footer=True,
             header_template="<div></div>", footer_template=foot,
             margin={"top": "16mm", "bottom": "18mm", "left": "15mm", "right": "15mm"})
    page.close()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ordner")
    ap.add_argument("--ziel")
    a = ap.parse_args(argv)
    ordner = Path(a.ordner).resolve()
    web = ordner / "ausgabe" / "web"
    if not (web / "assets" / "css" / "style.css").is_file():
        sys.exit("✗ Erst die Web-Version bauen: python3 skripte/alles.py " + str(ordner))
    ziel = Path(a.ziel) if a.ziel else ordner / "ausgabe" / "pdf"
    ziel.mkdir(parents=True, exist_ok=True)
    tmp = ziel / "_html"
    tmp.mkdir(exist_ok=True)
    kurs = Kurs(str(ordner))
    kp = yaml.safe_load((Path(__file__).resolve().parent.parent / "kontenplan.yaml").read_text(encoding="utf-8")) or {}
    plan = {str(k["nr"]): k["name"] for k in kp.get("konten", [])}
    seiten = {Path(s["quelle"]).stem: s for s in kurs.seiten if s.get("quelle")}
    unter = f"{kurs.titel} · BBZ Rendsburg-Eckernförde"
    from playwright.sync_api import sync_playwright
    dateien = {"aufgaben": [], "loesungen": []}

    with sync_playwright() as p:
        import glob
        exe = (glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome") or [None])[0]
        browser = p.chromium.launch(executable_path=exe, args=["--no-sandbox"]) if exe else p.chromium.launch()

        def baue(u_loesung, mid, titel, inhalt_fn, stufe_text):
            u = Druck(u_loesung, plan)
            u.seiten = seiten
            u.modul_datei = {}
            inhalt = inhalt_fn(u)
            name = f"{mid}_{'Loesungen' if u_loesung else 'Aufgaben'}.pdf"
            pfad = ziel / name
            kopf_titel = f"{titel}" + (" – Lösungen" if u_loesung else "")
            pdf_aus_html(browser, dokument(kopf_titel, stufe_text, inhalt, web, mit_namen=not u_loesung), pfad, tmp, unter)
            dateien["loesungen" if u_loesung else "aufgaben"].append(pfad)
            print("  ✓", name)

        for mid in kurs.reihenfolge:
            m = kurs.module[mid]
            if mid.startswith("n"):
                continue

            def fn(u, m=m, loes=None):
                return None
            for loes in (False, True):
                def inhalt(u, m=m, loes=loes):
                    lz = ""
                    if m.get("lernziele") and not loes:
                        lz = '<div class="aufg lernziele"><b>Das kannst du nach diesem Modul:</b><ul>' + "".join(f"<li>{ESC(x)}</li>" for x in m["lernziele"]) + "</ul></div>"
                    return lz + kurzcheck(m, loes) + u.block(papier(m["text"]))
                stufe = f'Modul {mid.upper()} · ca. {m.get("minuten", "")} Minuten' if m.get("minuten") else f"Modul {mid.upper()}"
                baue(loes, mid.upper(), m["titel"], inhalt, stufe)

        # Abschlusstest
        for t in (kurs.k.get("tests") or []):
            fr = yaml.safe_load((ordner / "fragen" / f'{t["fragen"]}.yaml').read_text(encoding="utf-8"))
            for loes in (False, True):
                def inhalt(u, fr=fr, loes=loes):
                    h, ges = test_html(fr, loes, u)
                    return (f'<p><b>{len(fr)} Fragen, {ges} Punkte.</b> Rechne mit dem Taschenrechner und runde auf zwei Nachkommastellen.</p>' if not loes else "") + h
                baue(loes, "Abschlusstest", t["titel"], inhalt, "Abschlusstest")

        # Nachschlagen: alle Hilfsseiten
        u = Druck(False, plan)
        u.seiten = seiten
        u.modul_datei = {}
        teile = []
        for name, s in sorted(seiten.items(), key=lambda kv: kv[1].get("reihenfolge", 99)):
            teile.append(f'<h2>{ESC(s.get("icon", ""))} {ESC(s["titel"])}</h2>' + u.block(s.get("text", "")))
        pfad = ziel / "Nachschlagen_Hilfen.pdf"
        pdf_aus_html(browser, dokument("Nachschlagen: Hilfen und Schemata", unter, "".join(teile), web, mit_namen=False), pfad, tmp, unter)
        print("  ✓ Nachschlagen_Hilfen.pdf")
        browser.close()

    for art, name in (("aufgaben", "Alle_Aufgaben.pdf"), ("loesungen", "Alle_Loesungen.pdf")):
        teile = dateien[art] + ([ziel / "Nachschlagen_Hilfen.pdf"] if art == "aufgaben" else [])
        subprocess.run(["pdfunite", *map(str, teile), str(ziel / name)], check=True)
        print("  ✓", name)
    print(f"✓ Fertig: {ziel}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
