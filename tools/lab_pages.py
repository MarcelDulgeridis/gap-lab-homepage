"""THE GAP Lab, Fassung 3 (Dezember 2026): reduzierte Seiten im Wayfind-Look.
Alle Fakten stammen aus siteinfo.py (Register, Partner) und pages_innolab.py (Formate, Preise, Stand September 2026).
Nichts erfinden: keine Kundenlogos, Zitate oder Kennzahlen, die nicht belegt sind. Preise nur auf /innolab."""
import hashlib
import json
import os
import re

from siteinfo import SITE, PARTNERS, BRANCHEN, PARTNER_ORGS
from helpers import esc, url_of, naht
from pages_innolab import FORMATS, BUNDLES, eur, schema_nodes as innolab_schema
from schema_nodes import person_node

FM = {f["id"]: f for f in FORMATS}


def _mit_hash(rel):
    """Adresse einer eingecheckten Datei mit Versions-Hash, weil /assets ein Jahr lang unveränderlich ausgeliefert wird."""
    with open(os.path.join(os.path.dirname(__file__), "..", rel), "rb") as fh:
        return f"/{rel}?v={hashlib.sha1(fh.read()).hexdigest()[:8]}"


BUEHNE_SRC = _mit_hash("assets/buehne.build.js")
MAIL = SITE["email"]
TEL = SITE["phone"]
MAIL_A = f'<a href="mailto:{MAIL}?subject=Anfrage%20THE%20GAP%20Lab">{MAIL}</a>'
TEL_A = f'<a href="tel:{SITE["phone_e164"]}">{TEL}</a>'

# Ausgangslage, Ergebnis in drei Wörtern, Gruppe ohne Gedankenstrich (Tafel und Formatseite)
TAFEL = [
    ("sprint", "Ideen bleiben Folien.", "Prototyp und Pitch", "8 bis 12"),
    ("design", "Räume bremsen das Lernen.", "Raumkonzept mit Budget", "Projektteam"),
    ("learning-design", "Seminare vermitteln nur Stoff.", "Neues Lernformat", "6 bis 12"),
    ("change-leadership", "Wandel stockt im Team.", "Change-Fahrplan", "8 bis 14"),
    ("scorecard", "Innovation bleibt unbelegt.", "Scorecard und Entscheidungsvorlage", "4 bis 10"),
]

# Drei Fokusfelder als Linien (Anker auf /fokusfelder)
LINIEN = [
    ("s", "strategie-vertrieb-innovation", "Strategie, Vertrieb &amp; Innovation", "Die fünf Formate, Vertrieb, Verhandlung und Change", "oliver-meschkat"),
    ("l", "leadership-organisation", "Leadership &amp; Organisation", "Rollen, Entscheidungswege und Führungskultur", "constantin-schubart"),
    ("f", "finance-transformation", "Finance &amp; Transformation", "Kennzahlen, Jahresabschluss und Business Case", "marcel-dulgeridis"),
]


def tage(f):
    return "2 + 1" if f["id"] == "change-leadership" else str(f["days"])


def tafel(link_prefix="/innolab#", gruppe=False, art=False):
    rows = []
    for fid, wenn, ziel, wer in TAFEL:
        f = FM[fid]
        rows.append(
            "<tr>"
            f'<td class="tafel__wenn">{esc(wenn)}</td>'
            f'<td class="tafel__fmt"><a href="{link_prefix}{fid}">{esc(f["name"])}</a>' + (f'<small>{esc(f["kind"])}</small>' if art else "") + '</td>'
            f'<td class="tafel__tage"><b>{tage(f)}</b> <span>Tage</span></td>'
            + (f'<td class="tafel__wer" data-label="Gruppe">{esc(wer)}</td>' if gruppe else "") +
            f'<td class="tafel__ziel">{esc(ziel)}</td>'
            "</tr>"
        )
    cap = "Die fünf InnoLab-Formate: Ausgangslage, Format, Tage vor Ort, Gruppe und Ergebnis" if gruppe else "Die fünf InnoLab-Formate im Überblick"
    return (f'<table class="tafel"><caption class="visually-hidden">{cap}</caption>'
            '<thead><tr><th scope="col">Ausgangslage</th><th scope="col">Format</th><th scope="col">Vor Ort</th>'
            + ('<th scope="col">Gruppe</th>' if gruppe else "") + '<th scope="col">Ergebnis</th></tr></thead><tbody>'
            + "".join(rows) + "</tbody></table>")



# ---------- Aufwertung: Tafel mit aufklappbaren Zeilen ----------
# Ergebnisobjekte als Beispielaufbau. Jeder Begriff steht wörtlich auf /innolab (pages_innolab.py), keine Zahlen.
OBJEKT = {
    "sprint": ("canvas", "Business Model Canvas", ["Prototyp", "Pitch", "Transferplan mit Verantwortlichen"], ""),
    "design": ("gliederung", "Entscheidungsvorlage", ["Reifegradprofil", "Zielbild", "Priorisierte Roadmap", "Budgetrahmen"], ""),
    "learning-design": ("gliederung", "Überarbeitetes Lernformat", ["Lernziele", "Methoden", "Prüfung"], ""),
    "change-leadership": ("fahrplan", "Change-Fahrplan", ["Stakeholder- und Widerstandsanalyse", "Kommunikationsplan", "Nächster Schritt", "Transfertag nach sechs Wochen"], ""),
    "scorecard": ("raster", "Innovation Scorecard", ["Nutzungskennzahlen", "Lernkennzahlen", "Marktkennzahlen"], "Kerngeschäft, Inkubator oder Stopp"),
}


def stationen(f):
    """Tage, Module oder Bausteine eines Formats als (Marke, Titel), aus dem Ablauf in pages_innolab.py."""
    out = []
    for marke, titel, _text in f["ablauf"]:
        if " · " in marke:
            a, b = marke.split(" · ", 1)
            out.append((f"{a}, {b}", titel) if b in ("Vormittag", "Nachmittag") else (a, b))
        else:
            out.append((marke, titel))
    return out


def objekt(fid):
    art, titel, teile, fuss = OBJEKT[fid]
    li = "".join(f"<li>{esc(t)}</li>" for t in teile)
    if art == "canvas":
        bild = '<div class="objekt__canvas" aria-hidden="true">' + "<span></span>" * 9 + "</div>" + f'<ul class="objekt__teile">{li}</ul>'
    elif art == "raster":
        bild = f'<ul class="objekt__raster">{li}</ul>'
    elif art == "fahrplan":
        bild = f'<ol class="strecke strecke--hoch">{li}</ol>'
    else:
        bild = f'<ol class="objekt__gliederung">{li}</ol>'
    if fuss:
        bild += f'<p class="objekt__fuss">{esc(fuss)}</p>'
    return (f'<figure class="objekt objekt--{art}"><figcaption><b>{esc(titel)}</b>'
            f'<span class="objekt__tag">Beispielaufbau</span></figcaption><div class="objekt__blatt">{bild}</div></figure>')


def zeilen(link_prefix="/innolab#", offen=None):
    """Die Tafel als Herzstück: Jede Zeile lässt sich öffnen und zeigt Stationen und Ergebnis. Natives details, ohne Skript bedienbar."""
    rows = []
    for fid, wenn, ziel, wer in TAFEL:
        f = FM[fid]
        halt = "".join(f"<li><span>{esc(a)}</span><b>{esc(b)}</b></li>" for a, b in stationen(f))
        gruppe = f"{wer} Teilnehmende" if wer[0].isdigit() else wer
        rows.append(
            f'<details class="zeile"{" open" if fid == offen else ""}>'
            "<summary>"
            f'<span class="zeile__wenn">{esc(wenn)}</span> '
            f'<span class="zeile__fmt">{esc(f["name"])}</span> '
            f'<span class="zeile__tage"><b>{tage(f)}</b> <span>Tage</span></span> '
            f'<span class="zeile__ziel">{esc(ziel)}</span>'
            "</summary>"
            '<div class="zeile__panel">'
            f'<ol class="strecke">{halt}</ol>'
            f'{objekt(fid)}'
            f'<div class="zeile__fakt"><p><b>{esc(f["kind"])}</b> <span>{esc(gruppe)}</span></p>'
            f'<a class="btn" href="{link_prefix}{fid}">Ablauf und Preis</a></div>'
            "</div>"
            "</details>"
        )
    return ('<div class="zeilen"><div class="zeilen__kopf" aria-hidden="true"><span>Ausgangslage</span><span>Format</span>'
            "<span>Vor Ort</span><span>Ergebnis</span></div>" + "".join(rows) + "</div>")


THEMEN = {
    "strategie-vertrieb-innovation": ["Strategie und Zielbild", "Vertrieb und Verhandlung", "Innovation und Change", "Rhetorik und Moderation"],
    "leadership-organisation": ["Rollen und Entscheidungswege", "Führungskultur", "Führungsgespräche", "Veränderung führen"],
    "finance-transformation": ["Finance für Nicht-Finanzer", "Kennzahlen, die steuern", "Business Cases, die tragen", "Transformation wirtschaftlich planen"],
}


def felder(liste=True):
    """Themen und Menschen: drei breite Zeilen. Je Fokusfeld die Themen und der verantwortliche Partner
    mit Porträt, Name und Link. liste=False (Kontakt): Themen als ein Satz, Porträt größer."""
    rows = []
    for _code, anchor, name, satz, pk in LINIEN:
        p = PARTNERS[pk]
        if liste:
            mitte = '<ul class="feld__themen">' + "".join(f"<li>{esc(t)}</li>" for t in THEMEN[anchor]) + "</ul>"
            bild = f'<img src="{esc(p["img_sm"])}" alt="" width="96" height="96" loading="lazy" decoding="async">'
        else:
            mitte = f'<p class="feld__themen">{satz}</p>'
            bild = f'<img src="{esc(p["img"])}" alt="" width="144" height="144" loading="lazy" decoding="async">'
        rows.append(
            '<li class="feld">'
            f'<h3><a href="/fokusfelder#{anchor}">{name}</a></h3>'
            f"{mitte}"
            f'<a class="feld__wer" href="/ueber-uns#{pk}">{bild}<span>{esc(p["name"])}</span></a>'
            "</li>"
        )
    return f'<ul class="felder{"" if liste else " felder--gross"}">' + "".join(rows) + "</ul>"


HALTE = [
    ("Erstgespräch", "Per Microsoft Teams, mit dem Partner Ihres Fokusfelds."),
    ("Konzept", "Ein Angebot mit klarem Leistungsumfang."),
    ("Vor Ort", "Mit Ihren Teams an Ihrer Fragestellung."),
    ("Transfer", "Wirkung prüfen, nächste Schritte festlegen."),
]


def gang(schritte):
    """Ablauf auf der Lücken-Linie: Mit jedem Schritt wird die Öffnung kleiner, beim letzten ist die Linie geschlossen."""
    return (f'<ol class="gang gang--{len(schritte)}">'
            + "".join(f"<li>{naht()}<h3>{esc(t)}</h3><p>{esc(x)}</p></li>" for t, x in schritte) + "</ol>")


def check_aussage(sid="adoption"):
    """Eine echte Aussage aus dem KI-Check mit ihrer Skala, gelesen aus assets/ki-readiness.js (keine Abschrift)."""
    with open(os.path.join(os.path.dirname(__file__), "..", "assets", "ki-readiness.js"), encoding="utf-8") as fh:
        js = fh.read()
    nr, satz = re.search(r'id: "%s", no: "(\d+)".*?prompt: "([^"]+)"' % sid, js, re.S).groups()
    skala = json.loads(re.search(r"var SCALE = (\[[^\]]+\])", js).group(1))
    return int(nr), len(re.findall(r'\{ id: "\w+", no: "\d+"', js)), satz, skala


def probe():
    """Vorschau im violetten Feld: die Aussage und ihre zwei Skalen. Die Ziffern setzt das Stylesheet, der Klick führt in den Check."""
    nr, von, satz, skala = check_aussage()
    zellen = '<span class="probe__zellen" aria-hidden="true">' + "<span></span>" * len(skala) + "</span>"
    return (
        '<figure class="probe">'
        f"<figcaption>Aussage {nr} von {von}</figcaption>"
        f'<p class="probe__satz">„{esc(satz)}“</p>'
        f'<ul class="probe__skalen"><li><span>Ihre Sicht</span>{zellen}</li><li><span>Vermutete Teamsicht</span>{zellen}</li></ul>'
        f'<p class="probe__enden"><span>{esc(skala[0])}</span><span>{esc(skala[-1])}</span></p>'
        '<a class="probe__link" href="/ki-readiness" tabindex="-1" aria-hidden="true"></a>'
        "</figure>"
    )


# ------------------------------------------------------------------ Startseite
def branchen_partner():
    """Kleine dunkle Sektion unter dem Hero: links Branchen, rechts Partnerorganisationen, mittig geteilt."""
    links = " ".join(f"<li>{esc(b)}</li>" for b in BRANCHEN)
    if PARTNER_ORGS:
        rechts = " ".join(f'<li><a href="{esc(u)}">{esc(n)}</a></li>' if u else f"<li>{esc(n)}</li>" for n, u in PARTNER_ORGS)
    else:
        rechts = '<li class="is-platzhalter">Partner folgt</li>' * 3  # PLATZHALTER, siehe siteinfo.PARTNER_ORGS
    return f"""
<section class="duo" aria-label="Branchen und Partner">
  <div class="container duo__grid">
    <div class="duo__half"><h2>Branchen.</h2><ul class="duo__list">{links}</ul></div>
    <div class="duo__half"><h2>Partner.</h2><ul class="duo__list">{rechts}</ul></div>
  </div>
</section>
"""


# ---------- Eskalation: das Lab im Würfel ----------
WER = {fid: wer for fid, _w, _z, wer in TAFEL}
# Die fünf Würfelnetze (assets/src/netze.json) sind die einzige Quelle für Bühne, Zeichen und Falt-Test.
with open(os.path.join(os.path.dirname(__file__), "..", "assets", "src", "netze.json"), encoding="utf-8") as _fh:
    NETZE = {k: v for k, v in json.load(_fh).items() if not k.startswith("_")}

# Die sechs Flächen eines Würfels: sechs Antworten je Format. Fläche 6 nennt auf der Startseite nur die Art des Einstiegs.
ANTWORTEN = ["Ausgangslage", "Stationen", "Für wen", "Vor Ort", "Ergebnis", "Einstieg"]
WENN = {fid: wenn for fid, wenn, _z, _w in TAFEL}


def netzbild(fid, zahlen=False):
    """Das Netz eines Formats als Zeichen: sechs Felder, auf Wunsch mit den Nummern der sechs Antworten."""
    zellen = NETZE[fid]["zellen"]
    cs, rs = [c for c, _ in zellen], [r for _, r in zellen]
    b, h = max(cs) - min(cs) + 1, max(rs) - min(rs) + 1
    teile = []
    for i, (c, r) in enumerate(zellen):
        x, y = c - min(cs), max(rs) - r   # Reihe 0 liegt vorn, also unten
        teile.append(f'<rect x="{x}" y="{y}" width="1" height="1"/>')
        if zahlen:
            teile.append(f'<text x="{x + 0.5}" y="{y + 0.68}">{i + 1}</text>')
    return (f'<svg class="netzbild{" netzbild--zahlen" if zahlen else ""}" viewBox="-0.05 -0.05 {b + 0.1} {h + 0.1}" width="{b * 20}" height="{h * 20}" '
            f'aria-hidden="true" focusable="false">{"".join(teile)}</svg>')


def antworten(f):
    wer = WER[f["id"]]
    fakten = dict(f["facts"])
    werte = [
        WENN[f["id"]],
        ", ".join(b for _a, b in stationen(f)) + ".",
        fakten["Für wen"] + ".",
        f'{f["dur"]}, {wer + " Teilnehmende" if wer[0].isdigit() else wer}.',
        fakten["Ergebnis"].replace(" · ", ", ") + ".",
        f["einstieg"][0] + ".",
    ]
    dl = "".join(f'<div><dt><span class="antworten__nr">{i + 1}</span> {esc(k)}</dt><dd>{esc(v)}</dd></div>' for i, (k, v) in enumerate(zip(ANTWORTEN, werte)))
    return (f'<div class="antworten" data-fuer="{f["id"]}">'
            f'<h3>{esc(f["name"])} <span>{esc(f["kind"])}</span></h3>'
            f'<div class="antworten__netz">{netzbild(f["id"], zahlen=True)}<p>{esc(NETZE[f["id"]]["grund"])}</p></div>'
            f'<dl>{dl}</dl>'
            f'<p><a href="/innolab#{f["id"]}">Ablauf und Preis</a></p></div>')


def wochentage(f):
    li = "".join(f"<li><b>{esc(a)}</b> <span>{esc(b)}</span><p>{esc(text)}</p></li>"
                 for (a, b), (_m, _t, text) in zip(stationen(f), f["ablauf"]))
    return (f'<div class="tage" data-fuer="{f["id"]}"><h3>{esc(f["name"])} <span>{esc(f["dur"])}</span></h3>'
            f'<ol>{li}</ol></div>')


def wahl():
    """Einstellung 2: fünf Ausgangslagen. Die Auswahl steuert Bühne und Texte; ohne Skript ist es eine Liste mit Links."""
    li = "".join(
        f'<li><label class="wahl__feld"><input type="radio" name="ausgangslage" value="{fid}"{" checked" if fid == "sprint" else ""}>'
        f'{netzbild(fid)}<span class="wahl__wenn">{esc(wenn)}</span><span class="wahl__fmt">{esc(FM[fid]["name"])}</span></label></li>'
        for fid, wenn, _z, _w in TAFEL)
    return f'<fieldset class="wahl"><legend class="visually-hidden">Ihre Ausgangslage</legend><ul>{li}</ul></fieldset>'


def am_tisch():
    """Einstellung 6: drei Partner, gleich groß, je vier Themen. Ein Thema antippen: Das Licht wandert zur verantwortlichen Person."""
    spalten = []
    for i, (_code, anchor, name, _satz, pk) in enumerate(LINIEN):
        p = PARTNERS[pk]
        themen = "".join(f'<li><button type="button" class="thema" data-platz="{i}">{esc(t)}</button></li>' for t in THEMEN[anchor])
        spalten.append(
            f'<li class="platz" data-platz="{i}">'
            f'<a class="platz__wer" href="/ueber-uns#{pk}"><img src="{esc(p["img"])}" alt="" width="144" height="144" loading="lazy" decoding="async"><b>{esc(p["name"])}</b></a>'
            f'<h3><a href="/fokusfelder#{anchor}">{name}</a></h3>'
            f'<ul class="platz__themen">{themen}</ul></li>')
    return '<ul class="plaetze">' + "".join(spalten) + "</ul>"


def zwei_seiten():
    """Einstellung 7: die KI-Lücke als Wand. Aussage wörtlich aus dem KI-Check, Zahlen als ausgewiesenes Beispiel."""
    _nr, _von, satz, _skala = check_aussage()
    return (f'<figure class="mauer"><p class="probe__satz">„{esc(satz)}“</p>'
            '<dl class="mauer__seiten"><div><dt>Führung</dt><dd>82</dd></div>'
            '<div class="mauer__luecke"><dt>Punkte dazwischen</dt><dd>41</dd></div>'
            '<div><dt>Team</dt><dd>41</dd></div></dl>'
            "<figcaption>Illustratives Beispiel, keine Kundendaten.</figcaption></figure>")


# Uhr der Woche: ab welchem Takt welche Zeit gilt. Die Bühne liest die Texte hier aus dem HTML.
UHR = [(0, "Montag, 8 Uhr"), (2, "Montag, 9 Uhr"), (3, "Montag"), (4, "Dienstag"), (5, "Mittwoch"), (6, "Donnerstag"), (7, "Freitag, 9 Uhr"),
       (8, "Freitag, 12 Uhr"), (9, "Freitag, 14 Uhr"), (10, "Freitag, 16 Uhr"), (11, "Freitag, 17 Uhr"), (12, "")]


def takt(nr, klasse, inhalt, *, sid="", label="", spanne=1, breit=False):
    kopf = f' id="{sid}"' if sid else ""
    lang = f' data-spanne="{spanne}"' if spanne != 1 else ""
    return (f'<section class="takt takt--{klasse}"{kopf} data-takt="{nr}"{lang} aria-labelledby="{label}">'
            f'<div class="container"><div class="takt__text{" takt__text--breit" if breit else ""}">{inhalt}</div></div></section>')


def home():
    regler_formate = "".join(f'<option value="{i}" label="{esc(FM[fid]["name"])}"></option>' for i, (fid, *_r) in enumerate(TAFEL))
    uhr = "".join(f'<li data-t="{t}">{esc(x)}</li>' for t, x in UHR)
    body = f"""
<div class="woche" data-buehne="{BUEHNE_SRC}">
<div class="woche__bild">
  <div class="gapline woche__poster" aria-hidden="true">
    <div class="gapline__side"><b>Beschlossen</b><span class="gapline__bar"></span></div>
    <div class="gapline__lab"><span class="gapline__sq"></span><b translate="no">THE GAP Lab</b></div>
    <div class="gapline__side gapline__side--r"><b>Gelebt</b><span class="gapline__bar"></span></div>
  </div>
  <canvas aria-hidden="true"></canvas>
  <p class="uhr" aria-hidden="true"><span class="uhr__jetzt"></span></p>
  <ol class="uhr__zeiten" hidden>{uhr}</ol>
  <div class="woche__leiste" hidden>
    <a class="leiste__knopf leiste__weg" href="/kontakt">Erstgespräch buchen</a>
    <button type="button" class="leiste__knopf" id="ruhe" aria-pressed="false"><span class="leiste__aus">Kamera anhalten</span><span class="leiste__an">Kamera fahren lassen</span></button>
  </div>
</div>

<section class="takt takt--montag" data-takt="0" aria-labelledby="hero-title">
  <div class="hero hero--luecke">
    <div class="container hero__grid">
      <h1 id="hero-title">Wir schließen die Lücke zwischen Beschluss und Alltag.</h1>
      <div class="hero__side">
        <p class="lead">Personalentwicklung in fünf Workshop-Formaten: vor Ort, an Ihrer echten Aufgabe, zum Festpreis.</p>
        <div class="actions">
          <a class="btn btn--go" href="/kontakt">Erstgespräch buchen</a>
        </div>
      </div>
      <figure class="gapline" aria-label="Zwischen dem, was beschlossen wird, und dem, was im Arbeitsalltag gelebt wird, liegt eine Lücke. THE GAP Lab schließt sie.">
        <div class="gapline__side"><b>Beschlossen</b><span class="gapline__bar" aria-hidden="true"></span></div>
        <div class="gapline__lab"><span class="gapline__sq" aria-hidden="true"></span><b translate="no">THE GAP Lab</b></div>
        <div class="gapline__side gapline__side--r"><b>Gelebt</b><span class="gapline__bar" aria-hidden="true"></span></div>
      </figure>
    </div>
  </div>
  <div class="container"><div class="takt__text">
    <h2 id="montag-title">Montag, 8 Uhr.</h2>
    <p>Ihr Besprechungsraum. An der Wand hängt der Beschluss. Der Tisch hat eine Lücke, und in der Lücke steht ein Würfel.</p>
  </div></div>
</section>

{takt(1, "hakt", f'''<h2 id="hakt-title">Wo hakt es?</h2>
    <p>Wählen Sie Ihre Ausgangslage. Der Würfel zeigt das passende Netz.</p>
    {wahl()}''', label="hakt-title")}

{takt(2, "auf", f'''<h2 id="auf-title">Der Würfel geht auf.</h2>
    <p>Sechs Flächen, sechs Antworten.</p>
    <p class="regler"><label for="oeffnung">Würfel öffnen</label><input type="range" id="oeffnung" min="0" max="100" value="0" step="1"></p>
    {"".join(antworten(f) for f in FORMATS)}''', label="auf-title")}

{takt(3, "tage", f'''<h2 id="tage-title">Fünf Tage, und Sie machen mit.</h2>
    {"".join(wochentage(f) for f in FORMATS)}''', label="tage-title", spanne=5)}

{takt(8, "umklappen", f'''<div class="board__head"><h2 id="formate-title">Die fünf Formate.</h2><a href="/innolab">Abläufe und Preise</a></div>
    <p>Ein Würfel hat elf Netze. Fünf davon sind unsere Formate.</p>
    <p class="regler"><label for="netzwahl">Netz umklappen</label><input type="range" id="netzwahl" min="0" max="4" value="0" step="1" list="netzwahl-liste"><datalist id="netzwahl-liste">{regler_formate}</datalist></p>
    {tafel(gruppe=True)}''', sid="formate", label="formate-title", breit=True)}

{takt(9, "tisch", f'''<h2 id="themen-title">Am Tisch.</h2>
    <p>Drei Partner, zwölf Themen. Tippen Sie ein Thema an: Das Licht zeigt, wer es verantwortet.</p>
    {am_tisch()}
    <div id="unterschied">
      <h3>Aus Hochschule und Praxis.</h3>
      <dl class="usp">
        <div><dt>Zwei Professoren für Betriebswirtschaftslehre</dt><dd>Lehre an der IU Internationalen Hochschule.</dd></div>
        <div><dt>Promoviert zu Innovation Labs</dt><dd>Dr. Oliver Meschkat, Trainer seit 2010.</dd></div>
        <div><dt>Im Realexperiment erprobt</dt><dd>12 Seminarwochen im Education Innovation Lab.</dd></div>
        <div><dt>Im Verbund mit Schubart &amp; Dulgeridis</dt><dd>Diagnostik bei der Muttergesellschaft, Programme bei uns.</dd></div>
      </dl>
    </div>''', sid="themen", label="themen-title", breit=True)}

{takt(10, "wand", f'''<h2 id="ki-title">Zwei Seiten einer Wand.</h2>
    {zwei_seiten()}
    <p>Ihr KI-Gap in drei Minuten: kostenlos, ohne Anmeldung, mit sofortigem Ergebnis.</p>
    <div class="actions"><a class="btn" href="/ki-readiness">Check starten</a></div>''', label="ki-title")}

{takt(11, "freitag", f'''<h2 id="freitag-title">Freitag, 17 Uhr.</h2>
    <p>Das Lab ist wieder ein Würfel. Was Ihr Team gebaut hat, bleibt auf dem Tisch. An der Wand steht jetzt: Gelebt.</p>
    {"".join(f'<div data-fuer="{fid}">{objekt(fid)}</div>' for fid, *_r in TAFEL)}
    <p class="takt__klein">Eine Szene, kein Wirkungsnachweis.</p>''', label="freitag-title")}

{branchen_partner()}

{takt(12, "weg", f'''<h2 id="ablauf-title">Vom Erstgespräch zum Transfer.</h2>
    {gang(HALTE)}''', sid="ablauf", label="ablauf-title")}

{takt(13, "raum", '''<h2 id="schluss-title">Ihr Raum.</h2>
    <p class="statement">Das Erstgespräch dauert 20 bis 30 Minuten und kostet nichts.</p>
    <p class="schluss__go"><a class="btn btn--go wuerfelknopf" href="/kontakt">Termin wählen</a></p>''', label="schluss-title")}
</div>
"""
    return {
        "path": "/", "short": "Start",
        "title": "Personalentwicklung & Workshops in Nürnberg | THE GAP Lab",
        "description": "Personalentwicklung aus Altdorf bei Nürnberg: Wir schließen die Lücke zwischen Beschluss und Alltag, mit fünf Workshop-Formaten vor Ort zum Festpreis.",
        "body": body, "priority": "1.0", "changefreq": "weekly", "llms_group": "Start", "body_class": "start",
        "og_image": "/assets/img/og-verbindet.jpg",
        "og_alt": "THE GAP Lab: Wir schließen die Lücke zwischen Beschluss und Alltag. Fünf Formate vor Ort, zum Festpreis.",
        "seo_topics": ["Personalentwicklung", "Innovation", "Führung"],
        "seo_keywords": "Personalentwicklung, Workshops, Führungskräfteentwicklung, Vertriebstraining, Verhandlungstraining, Finance für Nicht-Finanzer, Nürnberg",
    }


# ------------------------------------------------------------------ Bausteine der Unterseiten
def hero(title, lead, actions, hid="hero-title"):
    return f"""
<section class="hero" aria-labelledby="{hid}">
  <div class="container hero__grid">
    <h1 id="{hid}">{title}</h1>
    <div class="hero__side">
      <p class="lead">{lead}</p>
      <div class="actions">{actions}</div>
    </div>
    {naht(1)}
  </div>
</section>
"""


def schluss(text, button="Termin wählen", href="/kontakt"):
    return f"""
<section class="sec sec--naht schluss" aria-labelledby="schluss-title">
  <div class="container">
    {naht(7)}
    <h2 class="visually-hidden" id="schluss-title">Erstgespräch.</h2>
    <p class="statement">{text}</p>
    <div class="schluss__go"><a class="btn btn--go" href="{href}">{button}</a></div>
  </div>
</section>
"""


def fragen(faqs, title="Kurz beantwortet.", sid="fragen", stufe=6):
    items = "".join(f"<details><summary>{q}</summary><div>{a}</div></details>" for q, a in faqs)
    return f"""
<section class="sec sec--naht" id="{sid}" aria-labelledby="{sid}-title">
  <div class="container fragen">
    {naht(stufe)}
    <h2 id="{sid}-title">{title}</h2>
    <div class="fragen__list">{items}</div>
  </div>
</section>
"""


def switch(label, tabs, panels):
    t = "".join(
        f'<button type="button" role="tab" id="tab-{pid}" aria-controls="{pid}" aria-selected="{"true" if i == 0 else "false"}"'
        f'{"" if i == 0 else " tabindex=" + chr(34) + "-1" + chr(34)}>{name}</button>'
        for i, (pid, name) in enumerate(tabs))
    return f'<div class="switch" data-switch><div class="seg" role="tablist" aria-label="{label}">{t}</div>{"".join(panels)}</div>'


# ------------------------------------------------------------------ Formate (/innolab)
TEASER = {
    "sprint": "Ihre Teams entwickeln in fünf Tagen eine echte Fragestellung bis zum präsentationsfähigen Prototyp.",
    "design": "Wir analysieren Ihre Räume und entwickeln mit den Nutzenden ein Konzept für ein Innovation Lab.",
    "learning-design": "Für Ausbildende und interne Trainer: vom Frontalunterricht zu aktivem, kompetenzorientiertem Lernen.",
    "change-leadership": "Für Führungskräfte und Change Agents, die Innovationen im Team zum Tragen bringen.",
    "scorecard": "Innovation Labs, Lernformate und Programme strategisch verankern und ihren Erfolg belegen.",
}


def format_panel(f):
    route = "".join(f"<li><small>{esc(lab.replace(' · ', ': '))}</small><b>{esc(t)}</b></li>" for lab, t, _x in f["ablauf"])
    facts = {k: v for k, v in f["facts"]}
    ein, ein_d, _ = f["einstieg"]
    gruppe = WER[f["id"]] + ("" if WER[f["id"]] == "Projektteam" else " Teilnehmende")
    return f"""<section class="panel panel--drei" role="tabpanel" id="{f["id"]}" aria-labelledby="tab-{f["id"]}">
  <div class="panel__head"><h3>{esc(f["name"])}</h3><p>{esc(f["kind"])}</p></div>
  <div class="panel__grid">
    <ol class="route" aria-label="Ablauf">{route}</ol>
    {objekt(f["id"])}
    <dl class="facts">
      <div><dt>Für wen</dt><dd>{esc(facts["Für wen"])}</dd></div>
      <div><dt>Ergebnis</dt><dd>{esc(facts["Ergebnis"].replace(" · ", ", "))}</dd></div>
      <div><dt>Vor Ort</dt><dd>{esc(f["dur"].replace(" vor Ort", ""))}, {esc(gruppe)}</dd></div>
      <div><dt>Festpreis</dt><dd><b>{eur(f["price"])}</b> netto</dd></div>
      <div><dt>Einstieg</dt><dd>{esc(ein)}, {esc(ein_d)}</dd></div>
    </dl>
  </div>
</section>"""


BUENDEL_KURZ = {"InnoLab Journey": "Innovation Scorecard, InnoLab Design und InnoLab Sprint.",
                "Change & Learning": "Change Leadership und Learning Design 4.0."}


def preise():
    rows = "".join(
        f'<tr><th scope="row"><a href="#{f["id"]}">{esc(f["name"])}</a></th><td data-label="Vor Ort">{esc(f["dur"].replace(" vor Ort", ""))}</td>'
        f'<td class="num" data-label="Festpreis"><b>{eur(f["price"])}</b></td><td class="num" data-label="Pro Person*">{esc(f["pp"]) if f["pp"] else "Projektpreis"}</td></tr>'
        for f in FORMATS)
    bund = "".join(
        f"<li><b>{esc(n)}</b><span>{esc(BUENDEL_KURZ[n])}</span><strong>{eur(pr)} <small>statt {eur(was)}</small></strong></li>"
        for n, _t, pr, was in BUNDLES)
    return f"""
<section class="sec sec--naht" id="preise" aria-labelledby="preise-title">
  <div class="container">
    {naht(4)}
    <div class="sec__head">
      <h2 id="preise-title">Festpreise je Format.</h2>
      <p>Netto zzgl. gesetzlicher MwSt., Stand September 2026.</p>
    </div>
    <div class="table-wrap"><table class="preise">
      <caption class="visually-hidden">Festpreise der fünf InnoLab-Formate</caption>
      <thead><tr><th scope="col">Format</th><th scope="col">Vor Ort</th><th scope="col" class="num">Festpreis</th><th scope="col" class="num">Pro Person*</th></tr></thead>
      <tbody>{rows}</tbody>
    </table></div>
    <p class="note">2.500&nbsp;€ je Tag plus einmalig 800&nbsp;€ Pauschale je Format, zuzüglich Fahrtkosten und Hotel. * Bei 12 Teilnehmenden.</p>
    <ul class="buendel" aria-label="Bündel">{bund}</ul>
  </div>
</section>
"""


PROGRAMM = [
    ("Konzeption", "Was soll die Maßnahme erreichen, und für wen?"),
    ("Entwicklung", "Wie wird das Konzept für Teilnehmende praktisch?"),
    ("Durchführung", "In welchem Format wirkt die Maßnahme am besten?"),
    ("Vermarktung", "Wie werden Nutzen und Zielgruppe klar?"),
]

FAQ_FORMATE = [
    ("Wer führt die Formate durch?",
     "<p>Dr. Oliver Meschkat, promoviert zur Wirkung von Innovation Labs. Anbieter ist die The Gap Lab GmbH.</p>"),
    ("Sind die Formate förderfähig?",
     "<p>Eine Förderung über INQA-Coaching für KMU ist auf Anfrage möglich.</p>"),
    ("Wie beginnt die Zusammenarbeit?",
     "<p>Mit dem kostenlosen Erstgespräch. Danach folgt der Einstieg in das gewählte Format.</p>"),
]


def formate():
    panels = [format_panel(f) for f in FORMATS]
    tabs = [(f["id"], esc(f["name"])) for f in FORMATS]
    prog = "".join(f"<li><b>{esc(n)}</b><span>{esc(q)}</span></li>" for n, q in PROGRAMM)
    body = (
        hero("Fünf Workshop-Formate, bei Ihnen vor Ort.", "Festpreise, klare Abläufe und ein Ergebnis, mit dem Ihr Team weiterarbeitet.",
             '<a class="btn btn--go" href="/kontakt">Erstgespräch buchen</a><a class="btn" href="#preise">Festpreise</a>')
        + f"""
<section class="board board--offen" aria-labelledby="formate-title">
  <div class="container">
    <div class="board__head"><h2 id="formate-title">Die Formate im Überblick.</h2></div>
    {tafel(link_prefix="#")}
  </div>
</section>

<section class="sec sec--naht" id="ablauf" aria-labelledby="ablauf-title">
  <div class="container">
    {naht(3)}
    <div class="sec__head"><h2 id="ablauf-title">Ablauf und Ergebnis je Format.</h2></div>
    {switch("Formate", tabs, panels)}
  </div>
</section>
"""
        + preise()
        + f"""
<section class="sec sec--s band sec--naht" id="programm" aria-labelledby="programm-title">
  <div class="container">
    {naht(5)}
    <div class="sec__head">
      <h2 id="programm-title">Oder ein eigenes Programm.</h2>
      <p>Mit Themen aus den <a href="/fokusfelder">drei Fokusfeldern</a>.</p>
    </div>
    <ol class="stufen">{prog}</ol>
  </div>
</section>
"""
        + fragen(FAQ_FORMATE)
        + schluss("Welches Format passt, klären wir im Erstgespräch.")
    )
    return {
        "path": "/innolab", "short": "Formate",
        "title": "InnoLab: Workshop-Formate mit Festpreis | THE GAP Lab",
        "description": "Innovationsworkshops und Trainings vor Ort, von InnoLab Sprint bis Innovation Scorecard: Abläufe, Ergebnisse, Festpreise. Kostenloses Erstgespräch.",
        "body": body, "priority": "0.9", "llms_group": "Angebot", "faqs": FAQ_FORMATE,
        "schema_type": "CollectionPage", "schema_nodes": innolab_schema(),
        "og_image": "/assets/img/og-innolab.jpg", "og_alt": "THE GAP Lab: fünf InnoLab-Formate vor Ort mit Festpreis.",
        "seo_topics": ["Innovation", "Veränderungsmanagement", "Personalentwicklung"],
        "seo_keywords": "InnoLab, Innovationsworkshop, Design Thinking, Train-the-Trainer, Change Leadership, Innovation Scorecard",
    }


# ------------------------------------------------------------------ Fokusfelder
LINIEN_DETAIL = {
    "strategie-vertrieb-innovation": (
        "Strategie, Angebot und Auftritt greifen ineinander.",
        [("Strategie und Management", "Zielbild, Prioritäten, Entscheidungsvorlagen"),
         ("Marketing und Vertrieb", "Sales-Management, Verkaufstraining, Angebote"),
         ("Verhandlung und Kommunikation", "Verhandlungsführung, Rhetorik, Konfliktmanagement"),
         ("Innovation und Change", "Innovationsmanagement, Change-Management, Teambuilding")]),
    "leadership-organisation": (
        "Führung als Zusammenspiel von Strategie, Kultur, Rollen und Entscheidungswegen.",
        [("Klären", "Rollen, Erwartungen, Entscheidungswege"),
         ("Anwenden", "Führungsgespräche, Umgang mit Veränderung, Zusammenarbeit"),
         ("Verankern", "Reflexion eigener Führungssituationen")]),
    "finance-transformation": (
        "Finance für alle, die entscheiden: Zahlen verstehen, Vorhaben wirtschaftlich steuern.",
        [("Verstehen", "Jahresabschluss, Kennzahlen und Cashflow lesen"),
         ("Bewerten", "Business Case aufbauen, Investitionen und Wirtschaftlichkeit prüfen"),
         ("Planen", "Finanzielle Wirkung von Veränderungen abschätzen"),
         ("Anwenden", "Übung an Fallbeispielen")]),
}


def linie_panel(code, anchor, name, pk):
    p = PARTNERS[pk]
    lead, blocks = LINIEN_DETAIL[anchor]
    dl = "".join(f"<div><dt>{esc(a)}</dt><dd>{esc(b)}</dd></div>" for a, b in blocks)
    return f"""<section class="panel" role="tabpanel" id="{anchor}" aria-labelledby="tab-{anchor}">
  <div class="panel__head"><h3>{name}</h3><p>{esc(lead)}</p></div>
  <div class="panel__grid">
    <dl class="facts facts--themen">{dl}</dl>
    <a class="person" href="/ueber-uns#{pk}">
      <img src="{esc(p["img_sm"])}" alt="" width="160" height="160" loading="lazy" decoding="async">
      <span><b>{esc(p["name"])}</b><small>Ihr Ansprechpartner</small></span>
    </a>
  </div>
</section>"""


def fokusfelder():
    tabs = [(anchor, name) for code, anchor, name, _t, _p in LINIEN]
    panels = [linie_panel(code, anchor, name, pk) for code, anchor, name, _t, pk in LINIEN]
    services = [{
        "@type": "Service", "@id": f"{url_of('/fokusfelder')}#{anchor}", "name": name.replace("&amp;", "&"),
        "serviceType": "Personalentwicklung", "provider": {"@id": f"{SITE['domain']}/#organization"},
        "description": LINIEN_DETAIL[anchor][0], "url": f"{url_of('/fokusfelder')}#{anchor}",
    } for _c, anchor, name, _t, _p in LINIEN]
    body = (
        hero("Drei Fokusfelder mit festem Partner.", "Themen der Personalentwicklung für Ihr Format oder Ihr eigenes Programm.",
             '<a class="btn btn--go" href="/kontakt">Erstgespräch buchen</a><a class="btn" href="/innolab">Zu den Formaten</a>')
        + f"""
<section class="sec sec--s" aria-labelledby="linien-title">
  <div class="container">
    <div class="sec__head"><h2 id="linien-title">Themen und Ansprechpartner.</h2></div>
    {switch("Fokusfelder", tabs, panels)}
  </div>
</section>

<section class="board board--quiet" aria-labelledby="netz2-title">
  <div class="container">
    {naht(4)}
    <h2 class="visually-hidden" id="netz2-title">Die Fokusfelder im Zusammenspiel.</h2>
    <p class="statement statement--ink">Wirkung entsteht, wo Strategie, Führung und Zahlen auf derselben Linie liegen.</p>
  </div>
</section>
"""
        + schluss("Mit welchem Fokusfeld Sie starten, klären wir im Erstgespräch.")
    )
    return {
        "path": "/fokusfelder", "short": "Fokusfelder",
        "title": "Fokusfelder: Vertrieb, Führung, Finance | THE GAP Lab",
        "description": "Personalentwicklung in drei Fokusfeldern: Vertrieb und Verhandlung, Führung und Organisation, Finance für Nicht-Finanzer. Mit kostenlosem Erstgespräch.",
        "body": body, "priority": "0.8", "llms_group": "Angebot", "schema_type": "CollectionPage", "schema_nodes": services,
        "og_image": "/assets/img/og-fokusfelder.jpg", "og_alt": "THE GAP Lab: drei Fokusfelder der Personalentwicklung.",
        "seo_topics": ["Personalentwicklung", "Führung", "Vertrieb", "Kennzahl"],
        "seo_keywords": "Fokusfelder, Führungskräfteentwicklung, Vertriebstraining, Verhandlungstraining, Change-Management, Finance für Nicht-Finanzer, Business Case",
    }


# ------------------------------------------------------------------ Über uns
def ueber_uns():
    rows = []
    for pk in ("constantin-schubart", "oliver-meschkat", "marcel-dulgeridis"):
        p = PARTNERS[pk]
        rows.append(f"""<li id="{pk}">
  <img src="{esc(p["img"])}" alt="{esc(p["name"])}" width="448" height="448" loading="lazy" decoding="async">
  <div class="team__name"><h3>{esc(p["name"])}</h3><p>{esc(p["job_title"])}</p></div>
  <div class="team__text"><p>{esc(p["long_bio"])}</p>
    <p class="team__links">{f'<a href="{esc(p["sd_url"])}">Profil bei S&amp;D</a>' if p.get("sd_url") else ""}<a href="{esc(p["linkedin"])}">LinkedIn</a></p></div>
</li>""")
    body = (
        hero("Drei Partner aus Hochschule und Praxis.", "Die The Gap Lab GmbH mit Sitz in Altdorf bei Nürnberg ist eine Tochter der Schubart &amp; Dulgeridis GmbH.",
             '<a class="btn btn--go" href="/kontakt">Erstgespräch buchen</a><a class="btn" href="/innolab">Zu den Formaten</a>')
        + f"""
<section class="sec sec--s" aria-labelledby="team-title">
  <div class="container">
    <div class="sec__head"><h2 id="team-title">Wer Ihre Maßnahme verantwortet.</h2></div>
    <ul class="team">{"".join(rows)}</ul>
  </div>
</section>

<section class="board board--offen" aria-labelledby="verbund-title">
  <div class="container">
    {naht(4)}
    <div class="board__head"><h2 id="verbund-title">Messen bei der Muttergesellschaft, entwickeln bei uns.</h2></div>
    <table class="tafel verbund">
      <caption class="visually-hidden">Aufgabenteilung im Verbund</caption>
      <thead><tr><th scope="col">Aufgabe</th><th scope="col">Gesellschaft</th><th scope="col">Angebote</th></tr></thead>
      <tbody>
        <tr><td class="tafel__wenn">Messen und beraten</td><td class="tafel__fmt"><a href="{SITE["parent_url"]}">Schubart &amp; Dulgeridis GmbH</a></td><td class="tafel__ziel">Methode THE GAP in fünf Intensitäten, von Impulse bis Advisory; Coaching</td></tr>
        <tr><td class="tafel__wenn">Entwickeln und durchführen</td><td class="tafel__fmt"><a href="/innolab">The Gap Lab GmbH</a></td><td class="tafel__ziel">Programme der Personalentwicklung</td></tr>
      </tbody>
    </table>
  </div>
</section>

"""
        + schluss("Sprechen Sie direkt mit dem Partner Ihres Fokusfelds.")
    )
    return {
        "path": "/ueber-uns", "short": "Über uns",
        "title": "Über uns: Partner aus Hochschule und Praxis | THE GAP Lab",
        "description": "Die The Gap Lab GmbH in Altdorf bei Nürnberg: drei Partner aus Hochschule und Praxis, Tochter der Schubart & Dulgeridis GmbH. Kostenloses Erstgespräch.",
        "body": body, "priority": "0.8", "llms_group": "Unternehmen", "schema_type": "AboutPage",
        "schema_nodes": [person_node(k, full=True) for k in PARTNERS],
        "og_image": "/assets/img/og-ueber-uns.jpg", "og_alt": "THE GAP Lab: drei Partner, eine GmbH.",
        "seo_keywords": "THE GAP Lab, The Gap Lab GmbH, Constantin Schubart, Oliver Meschkat, Marcel Dulgeridis",
    }


# ------------------------------------------------------------------ Kontakt
FAQ_KONTAKT = [
    ("Wie buche ich einen Termin?",
     "<p>Über die Kalender der Partner. Die Einladung kommt per Outlook mit Teams-Link.</p>"),
    ("Was passiert nach dem Gespräch?",
     "<p>Sie erhalten ein Angebot mit klarem Leistungsumfang.</p>"),
    ("Wie unterscheiden sich THE GAP Lab und Schubart &amp; Dulgeridis?",
     "<p>Diagnostik und Beratung liegen bei der Muttergesellschaft, Personalentwicklung bei THE GAP Lab.</p>"),
]


def kontakt():
    body = (
        hero("Ein Erstgespräch, drei Ansprechpartner.", "20 bis 30 Minuten per Microsoft Teams, kostenlos. Wählen Sie den Partner Ihres Fokusfelds.",
             f'<a class="btn btn--go" href="{SITE["booking_url"]}">Termin wählen</a><a class="btn" href="mailto:{MAIL}?subject=Anfrage%20THE%20GAP%20Lab">E-Mail schreiben</a>')
        + f"""
<section class="sec sec--s" aria-labelledby="wer-title">
  <div class="container">
    <div class="sec__head"><h2 id="wer-title">Wer Sie berät.</h2></div>
    {felder(liste=False)}
  </div>
</section>

<section class="board" aria-labelledby="direkt-title">
  <div class="container side">
    {naht(4)}
    <div class="board__head"><h2 id="direkt-title">Direkt erreichbar.</h2></div>
    <dl class="facts facts--ink">
      <div><dt>E-Mail</dt><dd>{MAIL_A}</dd></div>
      <div><dt>Telefon</dt><dd>{TEL_A}</dd></div>
      <div><dt>Anschrift</dt><dd>{esc(SITE["legal_name"])}, {esc(SITE["street"])}, {esc(SITE["zip"])} {esc(SITE["city"])}</dd></div>
      <div><dt>LinkedIn</dt><dd><a href="{SITE["linkedin"]}">THE GAP Lab auf LinkedIn</a></dd></div>
    </dl>
  </div>
</section>

"""
        + fragen(FAQ_KONTAKT, stufe=7)
    )
    return {
        "path": "/kontakt", "short": "Kontakt",
        "title": "Kontakt und kostenloses Erstgespräch | THE GAP Lab",
        "description": "Kostenloses Erstgespräch mit THE GAP Lab: 20 bis 30 Minuten per Microsoft Teams, mit dem Partner Ihres Fokusfelds. E-Mail, Telefon und Anschrift in Altdorf.",
        "body": body, "priority": "0.9", "llms_group": "Unternehmen", "schema_type": "ContactPage", "faqs": FAQ_KONTAKT,
        "og_image": "/assets/img/og-kontakt.jpg", "og_alt": "THE GAP Lab: Erstgespräch vereinbaren.",
        "seo_keywords": "Erstgespräch, Kontakt, Personalentwicklung, Altdorf bei Nürnberg",
    }


def fehler():
    body = hero("Diese Seite gibt es nicht.", "Der Link ist veraltet, oder die Adresse wurde falsch eingegeben.",
                '<a class="btn btn--go" href="/">Zur Startseite</a><a class="btn" href="/innolab">Zu den Formaten</a>', "f404")
    # Vercel kennt nur eine Fehlerseite: englischer Hinweis für Besucher der /en-Seiten
    body = body.replace('</div>\n    </div>\n    <div class="naht',
                        '</div>\n      <p class="hero__en" lang="en" data-keep>Page not found. <a href="/en" hreflang="en">Go to the English home page</a></p>\n    </div>\n    <div class="naht', 1)
    assert 'hero__en' in body
    return {
        "path": "/404", "short": "Seite nicht gefunden", "title": "Seite nicht gefunden | THE GAP Lab",
        "description": "Diese Seite existiert nicht oder wurde verschoben. Weiter zur Startseite, zu den fünf Formaten oder zum kostenlosen Erstgespräch bei THE GAP Lab.",
        "body": body, "robots": "noindex,follow", "sitemap": False, "priority": "0.1",
    }


def build():
    return [home(), formate(), fokusfelder(), ueber_uns(), kontakt(), fehler()]
