"""THE GAP Lab, Fassung 3 (Dezember 2026): reduzierte Seiten im Wayfind-Look.
Alle Fakten stammen aus siteinfo.py (Register, Partner) und pages_innolab.py (Formate, Preise, Stand September 2026).
Nichts erfinden: keine Kundenlogos, Zitate oder Kennzahlen, die nicht belegt sind. Preise nur auf /innolab."""
import json
import os
import re

from siteinfo import SITE, PARTNERS, BRANCHEN, PARTNER_ORGS, IMPL_PARTNER
from helpers import esc, url_of, naht
from pages_innolab import FORMATS, BUNDLES, eur, schema_nodes as innolab_schema
from schema_nodes import person_node

FM = {f["id"]: f for f in FORMATS}
MAIL = SITE["email"]
TEL = SITE["phone"]
MAIL_A = f'<a href="mailto:{MAIL}?subject=Anfrage%20THE%20GAP%20Lab">{MAIL}</a>'
TEL_A = f'<a href="tel:{SITE["phone_e164"]}">{TEL}</a>'

# Ausgangslage, Ergebnis in drei Wörtern, Gruppe ohne Gedankenstrich (Tafel und Formatseite)
TAFEL = [
    ("sprint", "Ideen bleiben Folien.", "Prototyp und Pitch", "8 bis 12"),
    ("design", "Räume bremsen das Lernen.", "Raumkonzept mit Budget", "Projektteam"),
    ("learning-design", "Seminare vermitteln nur Stoff.", "Überarbeitetes Lernformat", "6 bis 12"),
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


# Erstgespräch je Partner. Die Buchung der Muttergesellschaft kennt Constantin Schubart und Marcel Dulgeridis
# (Vorauswahl über ?person=). Dr. Oliver Meschkat ist dort nicht buchbar: Sein Knopf führt ehrlich zur E-Mail.
TERMIN = {
    "constantin-schubart": ("Termin wählen", f'{SITE["booking_url"]}?person=constantin'),
    "marcel-dulgeridis": ("Termin wählen", f'{SITE["booking_url"]}?person=marcel'),
    "oliver-meschkat": ("Termin per E-Mail anfragen", f"mailto:{MAIL}?subject=Erstgespr%C3%A4ch%20mit%20Dr.%20Oliver%20Meschkat"),
}
# Kurze Beschriftung für enge Stellen (Kästchen der Startseite): sagt weiter, dass es bei Oliver Meschkat eine E-Mail ist
TERMIN_KURZ = {"oliver-meschkat": "Per E-Mail anfragen"}


def termin(pk, cls="btn", kurz=False):
    """Knopf zum Erstgespräch mit genau diesem Partner. Der Name steht für Vorleseprogramme im Knopf."""
    label, ziel = TERMIN[pk]
    if kurz:
        label = TERMIN_KURZ.get(pk, label)
    return f'<a class="{cls} termin" href="{ziel}">{label}<span class="visually-hidden">: {esc(PARTNERS[pk]["name"])}</span></a>'


def pfeil():
    """Kleiner Pfeil im Kästchen (Zeichen für „öffnet“), als Zeichnung im Markup: keine Schriftzeichen, kein Bild."""
    return ('<svg class="pfeil" viewBox="0 0 16 16" width="16" height="16" aria-hidden="true" focusable="false">'
            '<path d="M2 8h11M8.5 3.5 13 8l-4.5 4.5" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>')


def auf(ziele, name, offen=False, cls=""):
    """Knopf zum Auf- und Zuklappen am Handy (bis 40rem, mit Skript). Er liegt unsichtbar über seiner Kopfzeile, heißt wie
    diese (name = id der Beschriftung) und steuert die Bereiche in ziele. Der umgebende Baustein trägt data-klapp und,
    wenn er offen ist, is-offen. Ohne Skript und auf breiten Schirmen ist der Knopf weg und alles steht offen."""
    return (f'<button class="auf{" " + cls if cls else ""}" type="button" aria-expanded="{"true" if offen else "false"}" '
            f'aria-controls="{ziele}" aria-labelledby="{name}"></button>')


def felder(liste=True):
    """Themen und Menschen. Startseite (liste=True): je Fokusfeld zwei Kästchen nebeneinander, links der Name
    mit den vier Themen, rechts der Partner mit Porträt und dem Knopf zum Erstgespräch. Am Handy (bis 40rem, mit Skript)
    sind die Kästchen aufklappbar, das erste ist offen: Der Knopf liegt über der Kopfzeile, heißt wie das Fokusfeld
    und steuert Themen und Partner. Ohne Skript und auf breiten Schirmen ist er unsichtbar, alles steht offen.
    liste=False (Kontakt): Zeilen mit den Themen als Satz, Porträt größer, dazu je Partner der Knopf zum Erstgespräch."""
    rows = []
    for _code, anchor, name, satz, pk in LINIEN:
        p = PARTNERS[pk]
        if liste:
            themen = f'<ul class="feld__themen" id="themen-{anchor}">' + "".join(f"<li>{esc(t)}</li>" for t in THEMEN[anchor]) + "</ul>"
            offen = not rows
            knopf = auf(f"themen-{anchor} mensch-{anchor}", f"thema-{anchor}", offen, "feld__auf")
            rows.append(
                f'<li class="feld{" is-offen" if offen else ""}" data-klapp>'
                f'<div class="feld__kern"><h3><a id="thema-{anchor}" href="/fokusfelder#{anchor}">{name}</a>{knopf}</h3>{themen}</div>'
                f'<div class="feld__mensch" id="mensch-{anchor}">'
                f'<img src="{esc(p["img"])}" alt="" width="224" height="224" loading="lazy" decoding="async">'
                f'<a class="feld__name" href="/ueber-uns#{pk}">{esc(p["name"])}</a>'
                f'{termin(pk, "btn btn--sm", kurz=True)}'
                "</div></li>"
            )
            continue
        mitte = f'<p class="feld__themen">{satz}</p>'
        bild = f'<img src="{esc(p["img"])}" alt="" width="144" height="144" loading="lazy" decoding="async">'
        label, ziel = TERMIN[pk]
        go = f'<a class="btn btn--go feld__go" href="{ziel}">{label}<span class="visually-hidden">: {esc(p["name"])}</span></a>'
        rows.append(
            '<li class="feld">'
            f'<h3><a href="/fokusfelder#{anchor}">{name}</a></h3>'
            f"{mitte}"
            f'<a class="feld__wer" href="/ueber-uns#{pk}">{bild}<span>{esc(p["name"])}</span></a>'
            f"{go}"
            "</li>"
        )
    return f'<ul class="felder{" felder--themen" if liste else " felder--gross"}">' + "".join(rows) + "</ul>"


HALTE = [
    ("Erstgespräch", "Per Microsoft Teams, mit dem Partner Ihres Fokusfelds."),
    ("Konzept", "Ein Angebot mit klarem Leistungsumfang."),
    ("Vor Ort", "Mit Ihren Teams an Ihrer Fragestellung."),
    ("Transfer", "Wirkung prüfen, nächste Schritte festlegen."),
]


def gang(schritte):
    """Ablauf in Kästchen, jedes mit der Lücken-Linie am oberen Rand: Mit jedem Schritt wird die Öffnung kleiner,
    beim letzten ist die Linie geschlossen. Die Ziffern setzt das Stylesheet (Zähler der Liste)."""
    return (f'<ol class="gang gang--{len(schritte)}">'
            + "".join(f"<li>{naht()}<h3>{esc(t)}</h3><p>{esc(x)}</p></li>" for t, x in schritte) + "</ol>")


def check_anzahl():
    """Zahl der Aussagen im KI-Check, gezählt in assets/ki-readiness.js (keine Abschrift)."""
    with open(os.path.join(os.path.dirname(__file__), "..", "assets", "ki-readiness.js"), encoding="utf-8") as fh:
        n = len(re.findall(r'\{ id: "\w+", no: "\d+"', fh.read()))
    assert n, "KI-Check: Aussagen in assets/ki-readiness.js nicht gefunden"
    return n


def gesichter():
    """Die drei Partner als kleine Porträts im Termin-Kästchen: zeigt, mit wem man spricht. Rein dekorativ, die Namen stehen auf der Seite."""
    return ('<i class="weg__wer" aria-hidden="true">' + "".join(
        f'<img src="{esc(PARTNERS[k]["img_sm"])}" alt="" width="64" height="64" loading="lazy" decoding="async">'
        for k in ("constantin-schubart", "oliver-meschkat", "marcel-dulgeridis")) + "</i>")


def wege(haupt):
    """Drei Wege im Schlussband: links groß die Hauptaktion (dunkel), rechts gestapelt E-Mail und Telefon."""
    return (
        '<ul class="wege">'
        f"<li>{haupt}</li>"
        f'<li><a class="weg" href="mailto:{MAIL}?subject=Anfrage%20THE%20GAP%20Lab"><span>E-Mail</span><b>{MAIL}</b>{pfeil()}</a></li>'
        f'<li><a class="weg" href="tel:{SITE["phone_e164"]}"><span>Telefon</span><b>{TEL}</b>{pfeil()}</a></li>'
        "</ul>"
    )


# ------------------------------------------------------------------ Startseite
def branchen_partner():
    """Dunkle Sektion unter dem Hero, drei gleich dunkle Kästchen: Branchen und Partnerorganisationen als Zeilen mit
    Quadrat, rechts der Digitalisierungspartner: oben Titel und Claim, unten das verlinkte Logo auf kleiner heller
    Fläche (das Logo ist dunkel) und ein Satz, wo Replain andockt. Am Handy klappen die drei Kästchen auf und zu,
    offen sind zuerst die Partner."""
    links = "".join(f"<li>{esc(b)}</li>" for b in BRANCHEN)
    if PARTNER_ORGS:
        mitte = "".join(f'<li><a href="{esc(u)}">{esc(n)}</a></li>' if u else f"<li>{esc(n)}</li>" for n, u in PARTNER_ORGS)
    else:
        mitte = '<li class="is-platzhalter">Partner folgt</li>' * 3  # PLATZHALTER, siehe siteinfo.PARTNER_ORGS
    ip = IMPL_PARTNER
    return f"""
<section class="duo" aria-label="Branchen, Partner und Digitalisierungspartner">
  <div class="container duo__grid">
    <div class="duo__col" data-klapp><h2><span id="band-1">Branchen.</span>{auf("band-1-liste", "band-1")}</h2><ul class="duo__list" id="band-1-liste">{links}</ul></div>
    <div class="duo__col duo__col--zwei is-offen" data-klapp><h2><span id="band-2">Partner.</span>{auf("band-2-liste", "band-2", True)}</h2><ul class="duo__list" id="band-2-liste">{mitte}</ul></div>
    <div class="duo__col duo__impl" data-klapp>
      <div class="duo__lead"><h2><span id="band-3">{esc(ip["label"])}</span>{auf("band-3-claim band-3-dock", "band-3")}</h2><p class="duo__claim" id="band-3-claim">{esc(ip["claim"])}</p></div>
      <div class="duo__dock" id="band-3-dock">
        <a class="duo__marke" href="{ip["url"]}" aria-label="{esc(ip["name"])}, Website öffnen"><img class="duo__logo" src="{ip["logo"]}" alt="{esc(ip["name"])}" width="512" height="97" decoding="async"></a>
        <p>{esc(ip["satz"])}</p>
      </div>
    </div>
  </div>
</section>
"""


def home():
    body = f"""
<section class="hero hero--luecke" aria-labelledby="hero-title">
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
</section>
{branchen_partner()}
<section class="board board--offen" id="formate" data-label="Formate" aria-labelledby="formate-title">
  <div class="container">
    {naht(2)}
    <div class="board__head">
      <h2 id="formate-title">Die fünf Formate.</h2><p class="leit">Welcher Satz trifft auf Sie zu?</p>
      <a href="/innolab">Abläufe und Preise</a>
    </div>
    {zeilen()}
    {ZWISCHENKNOPF}
  </div>
</section>



<section class="sec sec--naht" id="themen" data-label="Themen" aria-labelledby="themen-title">
  <div class="container">
    {naht(3)}
    <div class="sec__head">
      <h2 id="themen-title">Die Themen, die wir abdecken.</h2><p class="leit">Drei Fokusfelder, je ein fester Ansprechpartner.</p>
    </div>
    {felder()}
  </div>
</section>

<section class="board board--offen beleg" id="unterschied" data-label="Über uns" aria-labelledby="unterschied-title">
  <div class="container">
    {naht(4)}
    <div class="side">
      <div class="sec__head">
        <h2 id="unterschied-title">Aus Hochschule und Praxis.</h2>
        <p class="leit">Weiterbildung wirkt erst, wenn sie im Alltag weiterläuft.</p>
      </div>
      <dl class="usp">
        <div><dt><b>2</b> Professoren für Betriebswirtschaftslehre</dt><dd>An der IU Internationalen Hochschule.</dd></div>
        <div><dt><b><i>Seit</i> 2010</b> Trainer und Berater</dt><dd>Dr. Oliver Meschkat, promoviert zu Innovation Labs.</dd></div>
        <div><dt><b>12</b> Seminarwochen im Realexperiment</dt><dd>Erprobt im Education Innovation Lab.</dd></div>
        <div><dt>Im Verbund mit Schubart &amp; Dulgeridis</dt><dd>Diagnostik dort, Programme bei uns.</dd></div>
      </dl>
    </div>
  </div>
</section>

<section class="signal" data-label="KI-Check" aria-labelledby="ki-title">
  <div class="container">
    {naht(5)}
    <div class="signal__text">
      <h2 id="ki-title">Ihr KI-Gap in drei Minuten.</h2>
      <p class="leit">Kostenlos, ohne Anmeldung, mit sofortigem Ergebnis.</p>
      <div class="actions"><a class="btn" href="/ki-readiness">Check starten</a></div>
    </div>
    <p class="schild"><b>{check_anzahl()}</b><span>Aussagen</span><small>aus Ihrer Sicht und der vermuteten Sicht Ihres Teams</small></p>
  </div>
</section>

<section class="sec sec--s" id="ablauf" data-label="Ablauf" aria-labelledby="ablauf-title">
  <div class="container">
    {naht(6)}
    <div class="sec__head">
      <h2 id="ablauf-title">Vom Erstgespräch zum Transfer.</h2><p class="leit">Vier Schritte, der erste ist kostenlos.</p>
    </div>
    {gang(HALTE)}
  </div>
</section>
{schluss("Das Erstgespräch: 20&nbsp;bis&nbsp;30&nbsp;Minuten, kostenlos.")}
"""
    return {
        "path": "/", "short": "Start",
        "title": "Personalentwicklung & Workshops in Nürnberg | THE GAP Lab",
        "description": "Personalentwicklung aus Altdorf bei Nürnberg: Wir schließen die Lücke zwischen Beschluss und Alltag, mit fünf Workshop-Formaten vor Ort zum Festpreis.",
        "body": body, "priority": "1.0", "changefreq": "weekly", "llms_group": "Start",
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


def schluss(text, button="Erstgespräch buchen", href="/kontakt"):
    return f"""
<section class="sec sec--naht schluss" data-label="Termin" aria-labelledby="schluss-title">
  <div class="container">
    {naht(7)}
    <h2 class="visually-hidden" id="schluss-title">Erstgespräch.</h2>
    <p class="statement">{text}</p>
    {wege(f'<a class="weg weg--go" href="{href}"><span>Termin</span><b>{button}</b>{gesichter()}{pfeil()}</a>')}
  </div>
</section>
"""


def fragen(faqs, title="Kurz beantwortet.", sid="fragen", stufe=6):
    items = "".join(f"<details><summary>{q}</summary><div>{a}</div></details>" for q, a in faqs)
    return f"""
<section class="sec sec--naht" id="{sid}" data-label="Fragen" aria-labelledby="{sid}-title">
  <div class="container fragen">
    {naht(stufe)}
    <div class="fragen__head"><h2 id="{sid}-title">{title}</h2><p class="leit">Was Sie vor dem Erstgespräch wissen sollten.</p></div>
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
WER = {fid: wer for fid, _w, _z, wer in TAFEL}
WENN = {fid: wenn for fid, wenn, _z, _wer in TAFEL}
# Nur am Handy: Zwischen Einstieg und Schlussband liegen dort mehrere Bildschirme ohne Weg zum Erstgespräch
ZWISCHENKNOPF = '<p class="nur-handy zwischenknopf"><a class="btn btn--go" href="/kontakt">Erstgespräch buchen</a></p>'


# Am Handy zeigen die Reiter nur das kennzeichnende Wort; der volle Name bleibt für Vorleseprogramme und als Überschrift
REITER_KURZ = {"sprint": "Sprint", "design": "Design", "learning-design": "Learning", "change-leadership": "Change", "scorecard": "Scorecard"}


def reiter(name, kurz):
    """Reitername mit ausblendbarem Rest: „InnoLab Sprint“ wird am Handy zu „Sprint“. name und kurz sind fertiges HTML."""
    vor, nach = name.split(kurz, 1)
    rest = lambda t: f'<span class="seg__rest">{t}</span>' if t else ""
    return f"<span>{rest(vor)}{kurz}{rest(nach)}</span>"


def format_panel(f):
    ergebnis = "".join(f"<li>{esc(t[0].upper() + t[1:])}</li>" for t in dict(f["facts"])["Ergebnis"].split(" · "))
    route = "".join(f"<li><small>{esc(lab.replace(' · ', ': '))}</small><b>{esc(t)}</b></li>" for lab, t, _x in f["ablauf"])
    facts = {k: v for k, v in f["facts"]}
    ein, ein_d, _ = f["einstieg"]
    gruppe = WER[f["id"]] + ("" if WER[f["id"]] == "Projektteam" else " Teilnehmende")
    return f"""<section class="panel panel--drei" role="tabpanel" id="{f["id"]}" aria-labelledby="tab-{f["id"]}">
  <div class="panel__head"><p class="nur-handy panel__wenn">{esc(WENN[f["id"]])}</p><h3>{esc(f["name"])}</h3><p>{esc(f["kind"])}</p></div>
  <div class="panel__grid" data-klapp>
    <p class="nur-handy panel__label">Ergebnis</p>
    <ul class="nur-handy panel__themen">{ergebnis}</ul>
    <p class="team__klapp"><span id="mehr-{f["id"]}">Ablauf und Zielgruppe</span>{auf(f'route-{f["id"]} fuer-{f["id"]}', "mehr-" + f["id"])}</p>
    <ol class="route" id="route-{f["id"]}" aria-label="Ablauf">{route}</ol>
    {objekt(f["id"])}
    <dl class="facts">
      <div class="facts__wer" id="fuer-{f["id"]}"><dt>Für wen</dt><dd>{esc(facts["Für wen"])}</dd></div>
      <div class="facts__ergebnis"><dt>Ergebnis</dt><dd>{esc(facts["Ergebnis"].replace(" · ", ", "))}</dd></div>
      <div><dt>Vor Ort</dt><dd>{esc(f["dur"].replace(" vor Ort", ""))}, {esc(gruppe)}</dd></div>
      <div><dt>Festpreis</dt><dd><b>{eur(f["price"])}</b> netto</dd></div>
      <div><dt>Einstieg</dt><dd>{esc(ein)}, {esc(ein_d)}</dd></div>
    </dl>
  </div>
  {ZWISCHENKNOPF}
</section>"""


BUENDEL_KURZ = {"InnoLab Journey": ["Innovation Scorecard", "InnoLab Design", "InnoLab Sprint"],
                "Change & Learning": ["Change Leadership", "Learning Design 4.0"]}


def kette(namen):
    """Formate eines Bündels: breit ein Satz („A, B und C.“), am Handy verbundene Stationen (die Bindewörter blendet das Stylesheet aus)."""
    teile = [f"<span>{esc(n)}</span>" for n in namen]
    return '<span class="kette">' + "<i>, </i>".join(teile[:-1]) + "<i> und </i>" + teile[-1] + "<i>.</i></span>"


def tage_zahl(f):
    """Tage vor Ort für die Quadrate der Preisliste am Handy: „5“, bei „2 + 1 Tage“ „2+1“."""
    return "+".join(re.findall(r"\d+", f["dur"]))


def preise():
    rows = "".join(
        f'<tr><th scope="row"><a href="#{f["id"]}">{esc(f["name"])}</a></th><td data-tage="{tage_zahl(f)}">{esc(f["dur"].replace(" vor Ort", ""))}</td>'
        f'<td class="num"><b>{eur(f["price"])}</b></td><td class="num">{esc(f["pp"]) + '<span class="mobil"> pro Person*</span>' if f["pp"] else "Projektpreis"}</td></tr>'
        for f in FORMATS)
    preis = [f["price"] for f in FORMATS]
    spanne = f"Von {eur(min(preis))} bis {eur(max(preis))} je Format."
    bund = "".join(
        f"<li><b>{esc(n)}</b>{kette(BUENDEL_KURZ[n])}<strong>{eur(pr)} <small>statt {eur(was)}</small></strong></li>"
        for n, _t, pr, was in BUNDLES)
    return f"""
<section class="sec sec--naht" id="preise" data-label="Preise" aria-labelledby="preise-title">
  <div class="container">
    {naht(4)}
    <div class="sec__head">
      <h2 id="preise-title">Festpreise je Format.</h2>
      <p class="leit">{spanne}</p>
      <p>Netto zzgl. gesetzlicher MwSt., Stand September 2026.</p>
    </div>
    <div class="table-wrap"><table class="preise">
      <caption class="visually-hidden">Festpreise der fünf InnoLab-Formate</caption>
      <thead><tr><th scope="col">Format</th><th scope="col">Vor Ort</th><th scope="col" class="num">Festpreis</th><th scope="col" class="num">Pro Person*</th></tr></thead>
      <tbody>{rows}</tbody>
    </table></div>
    <p class="note">2.500&nbsp;€ je Tag plus einmalig 800&nbsp;€ Pauschale je Format, zuzüglich Fahrtkosten und Hotel.<br>* Bei 12 Teilnehmenden.</p>
    <ul class="buendel" aria-label="Bündel">{bund}</ul>
    {ZWISCHENKNOPF}
  </div>
</section>
"""


PROGRAMM = [
    ("Konzeption", "Was soll erreicht werden, und für wen?"),
    ("Entwicklung", "Wie wird das Konzept praktisch?"),
    ("Durchführung", "Welches Format wirkt am besten?"),
    ("Vermarktung", "Wie wird der Nutzen klar?"),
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
    tabs = [(f["id"], reiter(esc(f["name"]), REITER_KURZ[f["id"]])) for f in FORMATS]
    prog = "".join(f"<li><b>{esc(n)}</b><span>{esc(q)}</span></li>" for n, q in PROGRAMM)
    body = (
        hero("Fünf Workshop-Formate, bei Ihnen vor Ort.", "Festpreise, klare Abläufe und ein Ergebnis, mit dem Ihr Team weiterarbeitet.",
             '<a class="btn btn--go" href="/kontakt">Erstgespräch buchen</a><a class="btn" href="#preise">Festpreise</a>')
        + f"""
<section class="board board--offen nicht-handy" aria-labelledby="formate-title">
  <div class="container">
    <div class="board__head"><h2 id="formate-title">Die Formate im Überblick.</h2><p class="leit">Welcher Satz trifft auf Sie zu?</p></div>
    {tafel(link_prefix="#")}
  </div>
</section>

<section class="sec sec--naht" id="ablauf" aria-labelledby="ablauf-title">
  <div class="container">
    {naht(3)}
    <div class="sec__head"><h2 id="ablauf-title">Ablauf und Ergebnis je Format.</h2><p class="leit">Wählen Sie Ihr Format.</p></div>
    {switch("Formate", tabs, panels)}
  </div>
</section>
"""
        + preise()
        + f"""
<section class="sec sec--s band sec--naht" id="programm" data-label="Programm" aria-labelledby="programm-title">
  <div class="container">
    {naht(5)}
    <div class="sec__head">
      <h2 id="programm-title">Oder ein eigenes Programm.</h2>
      <p class="leit">Mit Themen aus den <a href="/fokusfelder">drei Fokusfeldern</a>.</p>
    </div>
    <div data-klapp>
      <p class="team__klapp"><span id="schritte-titel">In vier Schritten</span>{auf("schritte", "schritte-titel")}</p>
      <ol class="stufen" id="schritte">{prog}</ol>
    </div>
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
    themen = "".join(f"<li>{esc(t)}</li>" for t in THEMEN[anchor])
    return f"""<section class="panel panel--fokus" role="tabpanel" id="{anchor}" aria-labelledby="tab-{anchor}">
  <div class="panel__head"><h3>{name}</h3><p>{esc(lead)}</p></div>
  <div class="panel__grid" data-klapp>
    <ul class="nur-handy panel__themen">{themen}</ul>
    <p class="team__klapp"><span id="detail-{anchor}">Inhalte im Detail</span>{auf("inhalte-" + anchor, "detail-" + anchor)}</p>
    <dl class="facts facts--themen" id="inhalte-{anchor}">{dl}</dl>
    <div class="person-box">
      <a class="person" href="/ueber-uns#{pk}">
        <img src="{esc(p["img"])}" alt="" width="112" height="112" loading="lazy" decoding="async">
        <span><b>{esc(p["name"])}</b><small>Ihr Ansprechpartner</small></span>
      </a>
      {termin(pk, "btn btn--go")}
    </div>
  </div>
</section>"""


def fokusfelder():
    # Am Handy zeigt der Reiter nur das erste Wort; der volle Name steht direkt darunter als Überschrift
    tabs = [(anchor, reiter(name, re.match(r"[^\s,]+", name)[0])) for _c, anchor, name, _t, _p in LINIEN]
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
    <div class="sec__head"><h2 id="linien-title">Themen und Ansprechpartner.</h2><p class="leit">Wählen Sie Ihr Fokusfeld.</p></div>
    {switch("Fokusfelder", tabs, panels)}
  </div>
</section>

<section class="board board--quiet" aria-labelledby="netz2-title">
  <div class="container">
    <h2 class="visually-hidden" id="netz2-title">Die Fokusfelder im Zusammenspiel.</h2>
    <ul class="linie"><li>Strategie</li><li>Führung</li><li>Zahlen</li></ul>
    <p class="statement statement--ink">Wirkung entsteht, wo alle drei auf einer Linie liegen.</p>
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
  <div class="team__name"><h3>{esc(p["name"])}</h3><p>{esc(p["job_title"])}</p>{termin(pk, "btn btn--go")}</div>
  <div class="team__text" data-klapp><p class="team__klapp"><span id="werdegang-{pk}">Werdegang und Schwerpunkte</span>{auf(f"text-{pk} links-{pk}", "werdegang-" + pk)}</p><p class="team__bio" id="text-{pk}">{esc(p["long_bio"])}</p>
    <p class="team__links" id="links-{pk}">{f'<a href="{esc(p["sd_url"])}">Profil bei S&amp;D</a>' if p.get("sd_url") else ""}<a href="{esc(p["linkedin"])}">LinkedIn</a></p></div>
</li>""")
    body = (
        hero("Drei Partner aus Hochschule und Praxis.", "Die The Gap Lab GmbH mit Sitz in Altdorf bei Nürnberg ist eine Tochter der Schubart &amp; Dulgeridis GmbH.",
             '<a class="btn btn--go" href="/kontakt">Erstgespräch buchen</a><a class="btn" href="/innolab">Zu den Formaten</a>')
        + f"""
<section class="sec sec--s" aria-labelledby="team-title">
  <div class="container">
    <div class="sec__head"><h2 id="team-title">Wer Ihre Maßnahme verantwortet.</h2><p class="leit">Drei Partner, je ein Fokusfeld.</p></div>
    <ul class="team">{"".join(rows)}</ul>
  </div>
</section>

<section class="board board--offen" aria-labelledby="verbund-title">
  <div class="container">
    {naht(4)}
    <div class="board__head"><h2 id="verbund-title">Messen bei der Muttergesellschaft, entwickeln bei uns.</h2><p class="leit">Zwei Gesellschaften, klar geteilte Aufgaben.</p></div>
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
     "<p>Bei Prof. Dr. Constantin Schubart und Prof. Dr. Marcel Dulgeridis wählen Sie den Termin direkt im Kalender auf der Website der Muttergesellschaft. Die Einladung kommt per Outlook mit Teams-Link. "
     "Bei Dr. Oliver Meschkat fragen Sie den Termin per E-Mail an.</p>"),
    ("Was passiert nach dem Gespräch?",
     "<p>Sie erhalten ein Angebot mit klarem Leistungsumfang.</p>"),
    ("Wie unterscheiden sich THE GAP Lab und Schubart &amp; Dulgeridis?",
     "<p>Diagnostik und Beratung liegen bei der Muttergesellschaft, Personalentwicklung bei THE GAP Lab.</p>"),
]


def kontakt():
    body = (
        hero("Ein Erstgespräch, drei Ansprechpartner.", "20 bis 30 Minuten per Microsoft Teams, kostenlos. Wählen Sie den Partner Ihres Fokusfelds.",
             f'<a class="btn btn--go" href="#wer-title">Partner wählen</a><a class="btn" href="mailto:{MAIL}?subject=Anfrage%20THE%20GAP%20Lab">E-Mail schreiben</a>')
        + f"""
<section class="sec sec--s" aria-labelledby="wer-title">
  <div class="container">
    <div class="sec__head"><h2 id="wer-title">Wer Sie berät.</h2><p class="leit">Wählen Sie den Partner Ihres Fokusfelds.</p></div>
    {felder(liste=False)}
  </div>
</section>

<section class="board" aria-labelledby="direkt-title">
  <div class="container side">
    {naht(4)}
    <div class="board__head"><h2 id="direkt-title">Direkt erreichbar.</h2><p class="leit">Ohne Termin: schreiben oder anrufen.</p></div>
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
