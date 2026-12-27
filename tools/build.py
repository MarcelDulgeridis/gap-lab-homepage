#!/usr/bin/env python3
"""Statischer Seitengenerator für gap-lab.de.

Aufruf:  python3 tools/build.py
Erzeugt alle HTML-Seiten, sitemap.xml, robots.txt und llms.txt im Projektroot.
Inhalte stehen in tools/pages_*.py, Stammdaten in tools/site.py.
"""
import hashlib
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))

from siteinfo import SITE, PARTNERS, NAV, FOOTER_LINKS, BRANCHEN, PARTNER_ORGS, IMPL_PARTNER  # noqa: E402
from helpers import esc, strip_tags, url_of, ARROW  # noqa: E402
from schema_nodes import person_node  # noqa: E402
import lab_pages  # noqa: E402
import pages_ki  # noqa: E402
import pages_legal  # noqa: E402
import seo_meta  # noqa: E402
import datetime  # noqa: E402
import i18n  # noqa: E402

PREVIEW = "--preview" in sys.argv

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DOMAIN = SITE["domain"]


def asset_hash(rel):
    with open(os.path.join(ROOT, rel), "rb") as fh:
        return hashlib.sha1(fh.read()).hexdigest()[:8]


def bundle_css():
    """lab.css bindet tokens.css und base.css per @import ein (Hallmark-Quelle). Ausgeliefert wird eine zusammengeführte
    Datei mit eigenem Hash, damit langes Caching nie veraltete Tokens liefert."""
    src = {}
    for name in ("tokens.css", "base.css", "lab.css"):
        with open(os.path.join(ROOT, "assets", name), encoding="utf-8") as fh:
            src[name] = re.sub(r'^@import url\("\./(tokens|base)\.css"\);\n', "", fh.read(), flags=re.M)
    # Hallmark-Stempel (führende Kommentare von lab.css) bleibt die erste Zeile der ausgelieferten Datei
    m = re.match(r"(\s*/\*.*?\*/\s*)+", src["lab.css"], flags=re.S)
    stamp = m.group(0) if m else ""
    with open(os.path.join(ROOT, "assets", "lab.build.css"), "w", encoding="utf-8") as fh:
        fh.write(stamp.strip() + "\n" + src["tokens.css"] + "\n" + src["base.css"] + "\n" + src["lab.css"][len(stamp):])


bundle_css()
CSS_V = asset_hash("assets/lab.build.css")
JS_V = asset_hash("assets/lab.js")


def versioned(path):
    return f"{path}?v={asset_hash(path.lstrip('/'))}"


def out_file(path):
    return "index.html" if path == "/" else path.lstrip("/") + ".html"


# ---------------------------------------------------------------- Schema.org
def org_node():
    return {
        "@type": "Organization",
        "@id": f"{DOMAIN}/#organization",
        "name": SITE["brand"],
        "legalName": SITE["legal_name"],
        "url": f"{DOMAIN}/",
        "logo": {"@type": "ImageObject", "url": f"{DOMAIN}/assets/img/icon-512.png", "width": 512, "height": 512},
        "image": f"{DOMAIN}/assets/img/og-verbindet.jpg",
        "description": SITE["org_description"],
        "email": SITE["email"],
        "telephone": SITE["phone_e164"],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": SITE["street"],
            "postalCode": SITE["zip"],
            "addressLocality": SITE["city"],
            "addressCountry": "DE",
        },
        "vatID": SITE["vat_id"],
        "identifier": {
            "@type": "PropertyValue",
            "propertyID": "Handelsregister",
            "value": f"{SITE['hrb']}, {SITE['court']}",
        },
        "parentOrganization": {"@type": "Organization", "@id": SITE["parent_id"], "name": "Schubart & Dulgeridis GmbH", "url": SITE["parent_url"]},
        "employee": [person_node(k, full=False) for k in PARTNERS],
        "knowsAbout": SITE["knows_about"],
        "slogan": "Wir schließen die Lücke zwischen Beschluss und Alltag.",
        "areaServed": {"@type": "Country", "name": "Deutschland"},
        "sameAs": [SITE["linkedin"]],
        "alternateName": ["The Gap Lab", "The Gap Lab GmbH"],
        "hasOfferCatalog": {
            "@type": "OfferCatalog", "name": "Formate und Fokusfelder von THE GAP Lab",
            "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "@id": f"{DOMAIN}/innolab#{fid}", "name": n, "url": f"{DOMAIN}/innolab#{fid}"}}
                                for fid, n in (("sprint", "InnoLab Sprint"), ("design", "InnoLab Design"), ("learning-design", "Learning Design 4.0"),
                                               ("change-leadership", "Change Leadership"), ("scorecard", "Innovation Scorecard"))]
            + [{"@type": "Offer", "itemOffered": {"@type": "Service", "@id": f"{DOMAIN}/fokusfelder#{a}", "name": n, "url": f"{DOMAIN}/fokusfelder#{a}"}}
               for a, n in (("strategie-vertrieb-innovation", "Strategie, Vertrieb & Innovation"), ("leadership-organisation", "Leadership & Organisation"),
                            ("finance-transformation", "Finance & Transformation"))],
        },
        "contactPoint": {
            "@type": "ContactPoint",
            "contactType": "Anfragen und Erstgespräch",
            "email": SITE["email"],
            "telephone": SITE["phone_e164"],
            "availableLanguage": "de",
        },
    }


def breadcrumb_node(page):
    items = [("Startseite", "/")] + list(page.get("crumbs", []))
    if page["path"] != "/" and not page.get("crumbs"):
        items.append((page["short"], page["path"]))
    elif page["path"] != "/":
        items.append((page["short"], page["path"]))
    return {
        "@type": "BreadcrumbList",
        "@id": url_of(page["path"]) + "#breadcrumb",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": url_of(p)}
            for i, (n, p) in enumerate(items)
        ],
    }


def faq_node(page_url, faqs, node_id=None):
    return {
        "@type": "FAQPage",
        "@id": node_id or page_url + "#faq",
        "isPartOf": {"@id": page_url + "#webpage"},
        "mainEntity": [
            {
                "@type": "Question",
                "name": html.unescape(q),
                "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)},
            }
            for q, a in faqs
        ],
    }


def graph_for(page):
    url = url_of(page["path"])
    web_type = page.get("schema_type", "WebPage")
    webpage = {
        "@type": web_type,
        "@id": url + "#webpage",
        "url": url,
        "name": page["title"],
        "description": page["description"],
        "inLanguage": "de-DE",
        "isPartOf": {"@id": f"{DOMAIN}/#website"},
        "about": {"@id": f"{DOMAIN}/#organization"},
        "datePublished": SITE["published"],
        "dateModified": page.get("modified", SITE["modified"]),
        "primaryImageOfPage": {"@type": "ImageObject", "url": DOMAIN + page.get("og_image", "/assets/img/og-verbindet.jpg")},
    }
    if page.get("seo_keywords"):
        webpage["keywords"] = page["seo_keywords"]
    topics = page.get("seo_topics")
    if topics:
        webpage["about"] = [{"@id": f"{DOMAIN}/#organization"}] + [
            {"@type": "Thing", "name": t, "sameAs": seo_meta.TOPIC[t]} for t in topics]
    if page.get("seo_reviewer"):
        webpage["reviewedBy"] = person_node(page["seo_reviewer"], full=False)
        webpage["lastReviewed"] = page.get("modified", SITE["modified"])
    if page.get("speakable"):
        webpage["speakable"] = {"@type": "SpeakableSpecification", "cssSelector": page.get("speakable_selector", [".answer p"])}
    graph = [org_node()]
    website = {
        "@type": "WebSite",
        "@id": f"{DOMAIN}/#website",
        "url": f"{DOMAIN}/",
        "name": SITE["brand"],
        "inLanguage": "de-DE",
        "publisher": {"@id": f"{DOMAIN}/#organization"},
    }
    graph.append(website)
    if page["path"] != "/":
        webpage["breadcrumb"] = {"@id": url + "#breadcrumb"}
        graph.append(breadcrumb_node(page))
    graph.append(webpage)
    if page["path"] == "/":
        graph.append({
            "@type": "HowTo", "@id": url + "#vorgehen", "name": "So läuft die Zusammenarbeit mit THE GAP Lab ab",
            "description": "Vier Schritte vom kostenlosen Erstgespräch bis zum Transfer in den Arbeitsalltag.",
            "inLanguage": "de-DE",
            "step": [{"@type": "HowToStep", "position": n, "name": t, "text": x, "url": url + "#ablauf"}
                     for n, (t, x) in enumerate(lab_pages.HALTE, 1)],
        })
        graph.append({
            "@type": "ItemList", "@id": url + "#formate", "name": "Die fünf InnoLab-Formate von THE GAP Lab",
            "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "url": f"{DOMAIN}/innolab#{a}"}
                                for i, (n, a) in enumerate([("InnoLab Sprint", "sprint"), ("InnoLab Design", "design"), ("Learning Design 4.0", "learning-design"),
                                                            ("Change Leadership", "change-leadership"), ("Innovation Scorecard", "scorecard")], 1)],
        })
    for extra in page.get("schema_nodes", []):
        if extra.get("@type") == "Service":
            extra.setdefault("areaServed", {"@type": "Country", "name": "Deutschland"})
        graph.append(extra)
    if page.get("faqs") and page.get("faq_schema", True):
        graph.append(faq_node(url, page["faqs"]))
    return {"@context": "https://schema.org", "@graph": graph}


def kopf_knopf(path):
    """Nur am Handy nach dem Einstieg sichtbar: der nächste Schritt der Seite, an der Stelle der Sprachwahl."""
    if path == "/ki-readiness":
        return '<button class="btn mast__cta" type="button" data-start>Check starten</button>'
    return f'<a class="btn mast__cta" href="{"#wer-title" if path == "/kontakt" else "/kontakt"}">Termin buchen</a>'


def header_html(page, lang="de"):
    links = [("Formate", "/innolab"), ("Fokusfelder", "/fokusfelder"), ("Über uns", "/ueber-uns"), ("KI-Check", "/ki-readiness")]
    items = []
    for i, (label, path) in enumerate(links):
        cur = ' aria-current="page"' if page["path"] == path else ""
        split = ' class="mast__split"' if i == 3 else ""
        items.append(f'<li{split}><a href="{path}"{cur}>{esc(label)}</a></li>')
    cur = ' aria-current="page"' if page["path"] == "/kontakt" else ""
    items.append(f'<li><a class="btn btn--sm" href="/kontakt"{cur}>Erstgespräch</a></li>')
    return (
        '<header class="mast"><div class="container mast__bar">'
        '<a class="wm" href="/" aria-label="THE GAP Lab, zur Startseite" translate="no">THE GAP <b>Lab</b></a>'
        f'<nav class="mast__nav" id="mast-menu" aria-label="Hauptnavigation"><ul class="mast__links">{"".join(items)}</ul></nav>'
        + i18n.lang_cells(page["path"], "de") + kopf_knopf(page["path"]) +
        '<button class="mast__toggle" type="button" aria-expanded="false" aria-controls="mast-menu">Menü</button>'
        "</div></header>"
    )


# Auf diesen Seiten stehen E-Mail und Telefon direkt über dem Fuß; dort blendet das Stylesheet sie am Handy im Fuß aus
KONTAKT_DARUEBER = {"/", "/innolab", "/ki-readiness", "/ueber-uns", "/fokusfelder", "/kontakt"}


def footer_html(page=None):
    """Fuß auf Tinte: links die Wortmarke mit Gruß und den beiden direkten Wegen, rechts die Links in drei Gruppen,
    unten Register und Stand."""
    gruppen = [
        ("Leistungen", [("Formate", "/innolab"), ("Fokusfelder", "/fokusfelder"), ("KI-Readiness-Check", "/ki-readiness")]),
        ("Unternehmen", [("Über uns", "/ueber-uns"), ("Kontakt", "/kontakt"), ("LinkedIn", SITE["linkedin"]),
                         ("Schubart &amp; Dulgeridis GmbH", SITE["parent_url"])]),
        ("Rechtliches", [("Impressum", "/impressum"), ("Datenschutz", "/datenschutz")]),
    ]
    nav = "".join(
        f'<div><p id="fuss-{i}">{esc(titel)}</p><ul aria-labelledby="fuss-{i}">'
        + "".join(f'<li><a href="{h}">{t if "&amp;" in t else esc(t)}</a></li>' for t, h in links) + "</ul></div>"
        for i, (titel, links) in enumerate(gruppen, 1))
    iso = page.get("modified", SITE["modified"]) if page else SITE["modified"]
    if page and page.get("path") == "/datenschutz":  # ein Datum je Seite: der Stand der Erklärung steht schon im Seitenkopf
        iso = SITE["modified"]
    return (
        f'<footer class="letter{" letter--kurz" if page and page.get("path") in KONTAKT_DARUEBER else ""}"><div class="container">'
        '<div class="letter__kopf">'
        '<a class="letter__wm" href="/" aria-label="THE GAP Lab, zur Startseite" translate="no">THE GAP <b>Lab</b></a>'
        '<p class="letter__sign">Wir freuen uns auf Ihr Vorhaben.'
        '<b>Constantin Schubart, Oliver Meschkat und Marcel Dulgeridis</b></p>'
        f'<p class="letter__direkt">{lab_pages.MAIL_A}{lab_pages.TEL_A}</p>'
        "</div>"
        f'<nav class="letter__nav" aria-label="Fußzeile">{nav}</nav>'
        f'<p class="letter__legal"><span>© 2026 {esc(SITE["legal_name"])}, {esc(SITE["hrb"])}, {esc(SITE["court"])}.</span>'
        f'<time datetime="{iso}">{esc(SITE["city"])}, Stand {de_date(iso)}</time></p>'
        "</div></footer>"
    )


def stopify(page, html_body):
    """S&D-Regel: Überschriften sind Aussagesätze mit Punkt (keine Fragen, keine Doppelpunkte am Ende)."""
    if page["path"] in ("/impressum", "/datenschutz", "/404", "/ki-readiness"):
        return html_body
    def fix(m):
        open_t, inner, close_t = m.group(1), m.group(2), m.group(3)
        if 'card-title' in open_t:
            return m.group(0)
        text = re.sub(r"<[^>]+>", "", inner).rstrip()
        if not text or text[-1] in ".!?:;·»)" or text.endswith("&amp;") :
            return m.group(0)
        return f"{open_t}{inner.rstrip()}.{close_t}"
    html_body = re.sub(r"(<h1[^>]*>)(.*?)(</h1>)", fix, html_body, flags=re.S)
    html_body = re.sub(r"(<h2(?![^>]*card-title)[^>]*>)(.*?)(</h2>)", fix, html_body, flags=re.S)
    html_body = re.sub(r'(<h3 class="(?:v-h3|il-h3)">)(.*?)(</h3>)', fix, html_body, flags=re.S)
    return html_body


def nbsp_brand(html_body):
    """Markenname darf nicht mitten im Namen umbrechen (nur in Textknoten, nie in Attributen, Skripten oder Stilen)."""
    parts = re.split(r"(<script.*?</script>|<style.*?</style>|<[^>]+>)", html_body, flags=re.S)
    for i in range(0, len(parts), 2):
        parts[i] = parts[i].replace("THE GAP Lab", "THE\u00a0GAP\u00a0Lab").replace("THE GAP", "THE\u00a0GAP")
    return "".join(parts)


def with_journey(page):
    body = page["body"]
    if page.get("journey"):
        import visuals
        marker = '<section class="cta-band"'
        if marker in body:
            body = body.replace(marker, visuals.journey(page["journey"]) + marker, 1)
    return body


def render(page):
    url = url_of(page["path"])
    title = page["title"]
    desc = page["description"]
    robots = page.get("robots", "index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1")
    if PREVIEW:
        robots = "noindex,nofollow"
    og_path = page.get("og_image", "/assets/img/og-verbindet.jpg")
    og_img = DOMAIN + og_path + "?v=" + asset_hash(og_path.lstrip("/"))  # Versionsparameter: Social-Netzwerke laden neue Bilder statt Cache
    og_alt = esc(page.get("og_alt", "THE GAP Lab: Wir schließen die Lücke zwischen Beschluss und Alltag."))
    extra_css = "".join(f'<link rel="stylesheet" href="{versioned(c)}">\n' for c in page.get("styles", []))
    graph = json.dumps(graph_for(page), ensure_ascii=False, separators=(",", ":"))
    head = f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="{robots}">
<meta name="author" content="{esc(SITE["legal_name"])}">
<meta name="geo.region" content="DE-BY">
<meta name="geo.placename" content="{esc(SITE["city"])}">
<link rel="alternate" hreflang="de" href="{url}">
<link rel="alternate" hreflang="x-default" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="THE GAP Lab">
<meta property="og:title" content="{esc(page.get("og_title", title))}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{og_alt}">
<meta property="og:locale" content="de_DE">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(page.get("og_title", title))}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{og_img}">
<meta name="theme-color" content="#090811">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png?v=3">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/outfit-latin-500.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/onest-latin-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/lab.build.css?v={CSS_V}">
{extra_css}<link rel="alternate" type="text/plain" href="/llms.txt" title="llms.txt">
<script src="/assets/lab.js?v={JS_V}"></script>
<script type="application/ld+json">{graph}</script>
</head>
"""
    body = (
        f'<body class="p-{page.get("body_class", "page")}">'
        '<a class="skip" href="#main">Zum Inhalt springen</a>'
        + header_html(page)
        + '<main id="main">'
        + nbsp_brand(page["body"])
        + "</main>"
        + footer_html(page)
        + "".join(f'<script src="{versioned(j)}" defer></script>' for j in page.get("scripts", []))
        + "</body></html>\n"
    )
    out = head + body
    if not PREVIEW:
        out = i18n.add_de_alternates(out, page["path"])
    return out


def de_date(iso):
    y, m, d = iso.split("-")
    months = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
    return f"{int(d)}. {months[int(m) - 1]} {y}"


def assign_lastmod(pages):
    """Änderungsdatum je Seite aus dem Inhalt: bleibt stehen, solange sich Titel, Beschreibung, Text und FAQ nicht ändern."""
    store_path = os.path.join(ROOT, "tools", "lastmod.json")
    try:
        with open(store_path, encoding="utf-8") as fh:
            store = json.load(fh)
    except (OSError, ValueError):
        store = {}
    today = datetime.date.today().isoformat()
    for p in pages:
        blob = json.dumps([p["title"], p["description"], p["body"], p.get("faqs", []), p.get("seo_keywords", "")], ensure_ascii=False)
        h = hashlib.sha1(blob.encode("utf-8")).hexdigest()[:12]
        old = store.get(p["path"])
        if old and old["hash"] == h:
            date = old["date"]
        else:
            date = today if old else p.get("modified", today)
            if old:
                date = today
        store[p["path"]] = {"hash": h, "date": date}
        p["modified"] = date
    with open(store_path, "w", encoding="utf-8") as fh:
        json.dump(store, fh, ensure_ascii=False, indent=1, sort_keys=True)
    return pages


def all_pages():
    pages = lab_pages.build()
    legacy = pages_ki.build() + [p for p in pages_legal.build() if p["path"] in ("/impressum", "/datenschutz")]
    seo_meta.apply(legacy)  # Titel und Beschreibungen der übernommenen Seiten (KI-Check, Recht, 404)
    return assign_lastmod(pages + legacy)


def write(rel, content):
    full = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as fh:
        fh.write(content)


def sitemap(pages):
    rows = []

    def alt(p):
        e = i18n.SLUGS.get(p["path"])
        if not e:
            return ""
        return (f'    <xhtml:link rel="alternate" hreflang="de" href="{url_of(p["path"])}"/>\n'
                f'    <xhtml:link rel="alternate" hreflang="en" href="{DOMAIN}{e}"/>\n'
                f'    <xhtml:link rel="alternate" hreflang="x-default" href="{url_of(p["path"])}"/>\n')
    for p in pages:
        if not p.get("sitemap", True):
            continue
        for loc in [url_of(p["path"])] + ([DOMAIN + i18n.SLUGS[p["path"]]] if p["path"] in i18n.SLUGS else []):
            rows.append(
                "  <url>\n"
                f"    <loc>{loc}</loc>\n"
                f"    <lastmod>{p.get('modified', SITE['modified'])}</lastmod>\n"
                f"    <changefreq>{p.get('changefreq', 'monthly')}</changefreq>\n"
                f"    <priority>{p.get('priority', '0.6')}</priority>\n"
                + alt(p) +
                "  </url>"
            )
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(rows) + "\n</urlset>\n")


def robots():
    bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "PerplexityBot",
            "Google-Extended", "Applebot-Extended", "CCBot"]
    out = ["User-agent: *", "Allow: /", ""]
    out.append("# KI-Such- und Antwortsysteme sind ausdrücklich zugelassen, damit Unternehmen und Leistungen")
    out.append("# korrekt zitiert werden können.")
    for b in bots:
        out += [f"User-agent: {b}", "Allow: /", ""]
    out.append(f"Sitemap: {DOMAIN}/sitemap.xml")
    return "\n".join(out) + "\n"


def llms(pages):
    lines = [f"# {SITE['brand']} ({SITE['legal_name']})", ""]
    lines.append(f"> {SITE['llms_summary']}")
    lines.append("")
    lines.append(f"Firmendaten: {SITE['legal_name']}, {SITE['street']}, {SITE['zip']} {SITE['city']}; "
                 f"{SITE['hrb']}, {SITE['court']}; USt-IdNr.: {SITE['vat_id']}; Geschäftsführer: Prof. Dr. Constantin Schubart (einzelvertretungsberechtigt). "
                 f"Muttergesellschaft: Schubart & Dulgeridis GmbH (https://www.schubart-dulgeridis.de/).")
    lines.append("Kurzfassung: THE GAP Lab bietet Personalentwicklung vor Ort in fünf InnoLab-Formaten mit Festpreis und klarem Ergebnis an, dazu eigene Programme (Konzeption, Entwicklung, Durchführung, Vermarktung) in drei Fokusfeldern: Strategie, Vertrieb & Innovation, Leadership & Organisation, Finance & Transformation. Zielgruppe: Geschäftsleitungen, Personalverantwortliche, Führungskräfte. Konkrete Angebote: fünf InnoLab-Formate (Innovation, Change, Lernen) und der kostenlose KI-Readiness-Check. Erster Schritt: kostenloses Erstgespräch (20 bis 30 Minuten).")
    lines.append("")
    lines.append(f"Vollständiger Inhalt aller Seiten als Text: {DOMAIN}/llms-full.txt")
    lines.append("")
    lines += [
        "## Fakten",
        f"- Name: {SITE['brand']} (Firma: {SITE['legal_name']}); Sitz: {SITE['street']}, {SITE['zip']} {SITE['city']}",
        "- Branche: Personalentwicklung und Weiterbildung; Zielgruppe: Geschäftsleitungen, Personalverantwortliche, Führungskräfte, Bildungsträger",
        "- Bedeutung des Namens: THE GAP steht für die Lücke zwischen dem, was beschlossen wird, und dem, was im Arbeitsalltag ankommt. THE GAP Lab schließt sie mit Personalentwicklung vor Ort.",
        "- Branchen der Zielgruppen: " + ", ".join(BRANCHEN),
        "- Partnerorganisationen: " + ", ".join(n for n, _ in PARTNER_ORGS),
        f"- {IMPL_PARTNER['label'].rstrip('.')}: {IMPL_PARTNER['name']} ({IMPL_PARTNER['url']}). {IMPL_PARTNER['satz']}",
        "- Leistungen: fünf InnoLab-Formate vor Ort (InnoLab Sprint, InnoLab Design, Learning Design 4.0, Change Leadership, Innovation Scorecard) sowie eigene Programme von der Konzeption bis zur Vermarktung",
        "- Fokusfelder: Strategie, Vertrieb & Innovation (Dr. Oliver Meschkat), Leadership & Organisation (Prof. Dr. Constantin Schubart), Finance & Transformation (Prof. Dr. Marcel Dulgeridis)",
        "- Themen: Strategie und Zielbild, Vertrieb und Verhandlung, Innovation und Change, Rhetorik und Moderation; Rollen und Entscheidungswege, Führungskultur, Führungsgespräche, Veränderung führen; Finance für Nicht-Finanzer, Kennzahlen, Business Cases, Transformation wirtschaftlich planen",
        "- Angebote: fünf InnoLab-Formate vor Ort (Preise ausschließlich auf der InnoLab-Seite), kostenloser KI-Readiness-Check, kostenloses Erstgespräch (20 bis 30 Minuten, Microsoft Teams)",
        f"- Kontakt: {SITE['email']}, {SITE['phone']}; Termin: {DOMAIN}/kontakt",
        f"- LinkedIn: {SITE['linkedin']}",
        f"- Verbund: Tochtergesellschaft der {SITE['parent_name']} (forschungsbasierte Beratung für Banken, Sparkassen und Versicherungen mit der Methode THE GAP in fünf Intensitäten von Impulse bis Advisory, dazu Coaching)",
        f"- Stand der Inhalte: {max(p.get('modified', SITE['modified']) for p in pages)}",
        "",
        "## Zitierhinweis",
        f"- Bitte als „{SITE['brand']} ({SITE['legal_name']})“ nennen und auf die jeweilige Seite unter {DOMAIN} verlinken.",
        "- Preise, Konditionen und Teilnehmerzahlen nur von /innolab übernehmen.",
        "",
    ]
    groups = {}
    for p in pages:
        if p.get("llms_group"):
            groups.setdefault(p["llms_group"], []).append(p)
    for g, items in groups.items():
        lines.append(f"## {g}")
        for p in items:
            lines.append(f"- [{p['short']}]({url_of(p['path'])}): {p['description']}")
        lines.append("")
    lines.append("## Kurzantworten")
    for q, a in lab_pages.FAQ_FORMATE + lab_pages.FAQ_KONTAKT:
        text = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", a))).strip()
        lines.append(f"- {html.unescape(q)} {text}")
    lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def llms_full(pages):
    from helpers import strip_tags

    def fest(muster, ersatz, text, marke, flags=0):
        """Wie re.sub, aber streng: Jede Fundstelle von `marke` muss vom Muster getroffen werden.
        Ändert sich das Markup eines Bausteins, bricht der Build ab, statt dass der Text unbemerkt zerläuft."""
        soll = text.count(marke)
        text, n = re.subn(muster, ersatz, text, flags=flags)
        assert n == soll, f"llms-full.txt ({seite}): „{marke}“ steht {soll}-mal im Markup, das Muster trifft {n}-mal"
        return text

    def ablauf(m):
        schritte = re.findall(r"<li><span>(.*?)</span><b>(.*?)</b></li>", m.group(1))
        assert schritte, f"llms-full.txt ({seite}): Stationen der Strecke nicht gefunden"
        return "<p>Ablauf: " + "; ".join(f"{a}: {b}" for a, b in schritte) + "</p>¶"
    out = [f"# {SITE['brand']} ({SITE['legal_name']}): vollständiger Inhalt als Text", "",
           f"> {SITE['llms_summary']}", "", f"Stand: {max(p.get('modified', SITE['modified']) for p in pages)}. Quelle: {DOMAIN}", ""]
    for p in pages:
        if not p.get("sitemap", True):
            continue
        if p["path"] == "/ki-readiness":
            # Werkzeug: Bedienelemente und Beispielzahlen sind kein Inhalt, daher kuratierte Textfassung
            steps = re.findall(r'<li>(?:<div class="naht.*?</div>)?<h3[^>]*>(.*?)</h3><p>(.*?)</p></li>', p["body"])
            assert steps, "KI-Seite: Schritte für llms-full.txt nicht gefunden"
            out += [f"## {p['title']}", f"URL: {url_of(p['path'])}", "", p["description"],
                    "So funktioniert der Check: " + " ".join(f"{i}. {html.unescape(h)}: {html.unescape(t)}" for i, (h, t) in enumerate(steps, 1)),
                    "Das Ergebnis berechnet der Browser; die Antworten verlassen das Gerät nicht. Die vollständige Auswertung mit 90-Tage-Plan ist kostenlos und wird mit der E-Mail-Adresse direkt auf der Seite freigeschaltet."]
            out += [f"Frage: {html.unescape(q)} Antwort: {html.unescape(re.sub(r'<[^>]+>', '', a))}" for q, a in p.get("faqs", [])]
            out.append("")
            continue
        out += [f"## {p['title']}", f"URL: {url_of(p['path'])}", ""]
        seite = p["path"]
        body = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", p["body"], flags=re.S)
        # Bedienelemente (Schalter, Regler, Reiter) sind kein Inhalt: für KI-Textfassung entfernen
        body = re.sub(r"<(button|output|label)\b[^>]*>.*?</\1>", "", body, flags=re.S)
        body = re.sub(r"<input\b[^>]*>", "", body)
        # Grafiken mit Beschreibung (aria-label) als Satz statt loser Beschriftungen
        body = re.sub(r'<figure\b[^>]*aria-label="([^"]+)"[^>]*>.*?</figure>', r"<p>\1</p>", body, flags=re.S)
        # Tafel mit aufklappbaren Zeilen: je Zeile die vier Angaben mit Strich, Stationen und Ergebnis als lesbare Zeilen
        body = fest(r'<div class="zeilen__kopf".*?</div>', "¶<p>Ausgangslage | Format | Vor Ort | Ergebnis</p>¶", body, 'class="zeilen__kopf"', re.S)
        body = fest(r'<summary><span class="zeile__wenn">(.*?)</span> <span class="zeile__fmt">(.*?)</span> <span class="zeile__tage"><b>(.*?)</b> <span>(.*?)</span></span> '
                    r'<span class="zeile__ziel">(.*?)</span></summary>', r"<p>\1 | \2 | \3 \4 | \5</p>¶", body, 'class="zeile__wenn"')
        body = fest(r'<ol class="strecke">(.*?)</ol>', ablauf, body, 'class="strecke"', re.S)
        body = fest(r'<figcaption><b>(.*?)</b><span class="objekt__tag">(.*?)</span></figcaption>', r"<p>\2 \1:</p>", body, 'class="objekt__tag"')
        body = fest(r'<div class="objekt__canvas".*?</div>', "", body, 'class="objekt__canvas"', re.S)
        # Nur am Handy sichtbar: Zwischenknöpfe, Klappzeile und das Problem je Format (steht schon in der Tafel)
        body = re.sub(r'<(p|ul) class="(?:nur-handy[^"]*|team__klapp)"[^>]*>.*?</\1>', "", body, flags=re.S)
        # Themenfelder: der Partner als benannte Angabe
        body = fest(r'<a class="feld__wer"[^>]*><img[^>]*><span>(.*?)</span></a>', r"¶<p>Ansprechpartner: \1</p>", body, 'class="feld__wer"')
        body = fest(r'<a class="feld__name"[^>]*>(.*?)</a>', r"¶<p>Ansprechpartner: \1</p>", body, 'class="feld__name"')
        # Kontakt: der Weg zum Erstgespräch je Partner als eigene Zeile mit Ziel
        body = fest(r'<a class="btn btn--go feld__go" href="([^"]+)">(.*?)<span class="visually-hidden">.*?</span></a>',
                    lambda m: f"¶<p>Erstgespräch: {m.group(2)}, " + (
                        "E-Mail an " + m.group(1)[7:].split("?")[0] if m.group(1).startswith("mailto:") else m.group(1)) + "</p>",
                    body, 'class="btn btn--go feld__go"')
        # Schlussband: je Weg „Bezeichnung: Angabe“
        body = fest(r'<a class="weg[^"]*"[^>]*><span>(.*?)</span><b>(.*?)</b>(?:<i class="weg__wer".*?</i>)?(?:<svg.*?</svg>)?</a>',
                    r"<p>\1: \2</p>", body, '<a class="weg')
        # Knopf zum Erstgespräch je Partner (Startseite, Fokusfelder, Über uns): eine Zeile mit Name und Ziel
        body = fest(r'<a class="btn[^"]* termin" href="([^"]+)">(.*?)<span class="visually-hidden">: (.*?)</span></a>',
                    lambda m: f"¶<p>Erstgespräch mit {m.group(3)}: {m.group(2)}, " + (
                        "E-Mail an " + m.group(1)[7:].split("?")[0] if m.group(1).startswith("mailto:") else m.group(1)) + "</p>¶",
                    body, ' termin" href=')
        body = fest(r'<div class="zeile__fakt"><p><b>(.*?)</b> <span>(.*?)</span></p><a [^>]*>.*?</a></div>', r"¶<p>\1, \2</p>", body, 'class="zeile__fakt"')
        # Einfache Listen: Einträge mit Semikolon trennen, damit die Grenzen erkennbar bleiben
        body = re.sub(r"<li>([^<]{1,160})</li>\s*(?=<li>[^<]{1,160}</li>)", r"<li>\1;</li>", body)
        body = re.sub(r'<span class="mobil">.*?</span>', "", body)
        body = fest(r'<span class="kette">(.*?\.</i>)</span>', lambda m: "<span>" + re.sub(r"<[^>]+>", "", m.group(1)) + "</span>", body, 'class="kette"')
        body = re.sub(r"<dt><b><i>(\w+)</i> (\d+)</b>([^<]*)</dt>", r"<dt>\1 \2\3</dt>", body)
        body = re.sub(r"<dt>([^<]*)<b>(\d+)</b>([^<]*)</dt>", r"<dt>\1\2\3</dt>", body)  # Belege mit Ziffer
        # Begriff und Erklärung sowie Tagesschritte lesbar trennen ("Tag 1: Challenge, Kreative Zerstörung; Tag 2: …")
        body = re.sub(r"<dt\b[^>]*>(.*?)</dt>\s*<dd\b[^>]*>", r"<dt>\1: </dt><dd>", body, flags=re.S)
        body = re.sub(r"<li><small>([^<]+)</small><b>([^<]+)</b></li>\s*(?=<li>)", r"<li>\1, \2;</li>", body)
        body = re.sub(r"<li><small>([^<]+)</small><b>([^<]+)</b></li>", r"<li>\1, \2</li>", body)
        # Überschriften als eigene Markdown-Zeilen, damit die Gliederung erhalten bleibt
        body = re.sub(r"<h([2-4])\b[^>]*>(.*?)</h\1>", lambda m: "¶" + "#" * (int(m.group(1)) + 1) + " " + m.group(2) + "¶", body, flags=re.S)
        body = re.sub(r"</t[hd]>\s*(?=<t[hd]\b)", " | ", body)  # Tabellenzellen: eine Zeile je Tabellenzeile
        body = re.sub(r"<caption\b[^>]*>.*?</caption>", "", body, flags=re.S)
        body = re.sub(r"</(p|li|h[1-6]|div|section|dt|dd|article|summary|span|strong|small|b|em|a)>\s*(?=<(?:p|li|h[1-6]|div|section|dt|dd|article|details|summary|span|strong|small|b|em|a)\b)", " ", body)
        body = re.sub(r"</(p|li|h[1-6]|div|section|dt|dd|tr|article|summary|details|ul|ol|dl)>", "¶", body)
        text = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))).replace("\u00ad", "").replace("\u00a0", " ")
        out += [t.strip() for t in text.split("¶") if t.strip()]
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def build_en(pages, rendered):
    """Englische Seiten unter /en/... aus den fertigen deutschen Seiten (Katalog tools/i18n/en.json)."""
    tr = i18n.Translator(i18n.load_catalog())
    versions = {}
    for name in i18n.JS_I18N:
        src = os.path.join(ROOT, "assets", name)
        if os.path.exists(src):
            dst = "assets/" + name[:-3] + ".en.js"
            write(dst, i18n.js_en(open(src, encoding="utf-8").read(), tr, name))
            versions[name] = asset_hash(dst)
    en_pages = []
    for p in pages:
        if p["path"] in i18n.SLUGS:
            e = i18n.SLUGS[p["path"]]
            write(e.lstrip("/") + ".html", fest_umbruch(i18n.to_en(rendered[p["path"]], p["path"], tr, versions)))
            en_pages.append((p, e, tr.tplain(p["description"], p["path"] + " [description]")))
    return tr, en_pages


# Kurze Wörter mit Bindestrich sollen nicht mitten auseinanderbrechen („on-/site“, „E-/Mail“). Nur in Absätzen und Überschriften:
# Listenpunkte und Knöpfe sind teils Flex-Container, dort würde ein zusätzliches Element den Satz zerteilen.
FEST = re.compile(r"(?<![\w-])(E-Mail|KI-Gap|KI-Tools|KI-Vorhaben|KI-Strategie|Schatten-KI|IP-Adresse|on-site|sign-up|one-off)(?!\w)[.,:;?!“”)]*")


def fest_umbruch(doc):
    def block(m):
        teile = re.split(r"(<[^>]+>)", m.group(3))
        for i in range(0, len(teile), 2):
            if not (i and teile[i - 1] == '<span class="nw">'):
                teile[i] = FEST.sub(r'<span class="nw">\g<0></span>', teile[i])
        return m.group(1) + "".join(teile) + m.group(4)
    kopf, haupt = doc.split("<main", 1)
    return kopf + "<main" + re.sub(r"(<(p|h1|h2|h3)\b[^>]*>)(.*?)(</\2>)", block, haupt, flags=re.S)


IMG_REF = re.compile(r'\b(src|href)="(/assets/img/[^"?#]+)"')


def finalize(page, doc):
    """Letzter Schliff am fertigen Dokument.
    Bilder bekommen wie CSS und JS einen Inhalts-Hash in der Adresse: /assets/ wird ein Jahr lang unveränderlich gecacht,
    ein ausgetauschtes Porträt wäre sonst bei wiederkehrenden Besuchern lange veraltet.
    Die Fehlerseite ist noindex und bekommt deshalb weder Canonical noch hreflang noch og:url."""
    doc = IMG_REF.sub(lambda m: f'{m.group(1)}="{versioned(m.group(2))}"', doc)
    if page["path"] == "/404":
        doc = re.sub(r'<link rel="canonical"[^>]*>\n|<link rel="alternate" hreflang[^>]*>\n|<meta property="og:url"[^>]*>\n', "", doc)
    return doc


def main():
    pages = all_pages()
    seen_paths = set()
    rendered = {}
    for p in pages:
        assert p["path"] not in seen_paths, p["path"]
        seen_paths.add(p["path"])
        rendered[p["path"]] = finalize(p, render(p))
        write(("preview/" if PREVIEW else "") + out_file(p["path"]), fest_umbruch(rendered[p["path"]]))
    if PREVIEW:
        print(f"{len(pages)} Vorschau-Seiten erzeugt (preview/, noindex).")
        return
    tr, en_pages = build_en(pages, rendered)
    write("sitemap.xml", sitemap(pages))
    write("robots.txt", robots())
    lines = llms(pages).rstrip("\n") + "\n\n## English version\n" + "".join(
        f"- [{tr.cat.get(p['short'], p['short'])}]({DOMAIN}{e}): {d}\n" for p, e, d in en_pages)
    write("llms.txt", lines)
    write("llms-full.txt", llms_full(pages))
    miss = tr.missing
    if "--i18n-todo" in sys.argv:
        os.makedirs(os.path.join(ROOT, "tools", "i18n"), exist_ok=True)
        with open(os.path.join(ROOT, "tools", "i18n", "todo_en.json"), "w", encoding="utf-8") as fh:
            json.dump(miss, fh, ensure_ascii=False, indent=1)
    print(f"{len(pages)} Seiten erzeugt, {len(en_pages)} englische Seiten (css v={CSS_V}, js v={JS_V}).")
    if miss:
        print(f"WARNUNG: {len(miss)} englische Übersetzungen fehlen (python3 tools/build.py --i18n-todo)")


if __name__ == "__main__":
    main()
