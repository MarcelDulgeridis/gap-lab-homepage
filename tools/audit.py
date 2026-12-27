#!/usr/bin/env python3
"""QA-Audit der erzeugten Seiten. Exit-Code 1 bei Fehlern."""
import glob, html, json, os, re, sys
from html.parser import HTMLParser

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DOMAIN = "https://www.gap-lab.de"
files = [f for f in glob.glob(os.path.join(ROOT, "**/*.html"), recursive=True) if "/tools/" not in f and "/node_modules/" not in f]


class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids, self.hrefs, self.imgs, self.heads, self.styleattr, self.inline_scripts = set(), [], [], [], 0, 0
        self.text, self._in_script, self._script_type, self.words = [], False, None, 0
        self._skip = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a: self.ids.add(a["id"])
        if "style" in a: self.styleattr += 1
        if tag == "a" and "href" in a: self.hrefs.append(a["href"])
        if tag == "img": self.imgs.append(a)
        if tag in ("h1", "h2", "h3", "h4"): self.heads.append(int(tag[1]))
        if tag == "script":
            self._in_script, self._script_type = True, a.get("type")
            if "src" not in a and a.get("type") != "application/ld+json": self.inline_scripts += 1
        if tag in ("style",): self._skip = True

    def handle_endtag(self, tag):
        if tag == "script": self._in_script = False
        if tag == "style": self._skip = False

    def handle_data(self, d):
        if not self._in_script and not self._skip:
            self.words += len(d.split())


def route_to_file(path):
    path = path.split("#")[0].split("?")[0]
    if path in ("", "/"): return os.path.join(ROOT, "index.html")
    p = path.lstrip("/")
    for cand in (p, p + ".html", p + "/index.html"):
        full = os.path.join(ROOT, cand)
        if os.path.isfile(full): return full
    return None


errors, warns = [], []
pages = {}
titles, descs = {}, {}
for f in sorted(files):
    rel = os.path.relpath(f, ROOT)
    txt = open(f, encoding="utf-8").read()
    p = P(); p.feed(txt); pages[f] = (txt, p)
    is404 = rel == "404.html"
    t = re.search(r"<title>(.*?)</title>", txt, re.S); t = html.unescape(t.group(1)) if t else ""
    d = re.search(r'<meta name="description" content="(.*?)">', txt); d = html.unescape(d.group(1)) if d else ""
    if not t or len(t) > 62: errors.append(f"{rel}: Title-Länge {len(t)}")
    if not (100 <= len(d) <= 165): errors.append(f"{rel}: Description-Länge {len(d)}")
    titles.setdefault(t, []).append(rel); descs.setdefault(d, []).append(rel)
    if len(re.findall(r"<h1[ >]", txt)) != 1: errors.append(f"{rel}: H1-Anzahl")
    if not is404 and f'<link rel="canonical" href="{DOMAIN}' not in txt: errors.append(f"{rel}: canonical")
    for need in ('property="og:title"', 'property="og:description"', 'property="og:image"', 'name="twitter:card"', 'hreflang="de"', 'lang="de"'):
        if need not in txt and not (is404 and need == 'hreflang="de"'): errors.append(f"{rel}: fehlt {need}")  # Fehlerseite: noindex, ohne Canonical und hreflang
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', txt, re.S):
        try: json.loads(m.group(1))
        except Exception as e: errors.append(f"{rel}: JSON-LD ungültig {e}")
    if p.styleattr: errors.append(f"{rel}: {p.styleattr} style-Attribute (CSP)")
    if "is-platzhalter" in txt: errors.append(f"{rel}: Platzhalter auf der Seite (Partnerorganisationen in siteinfo.PARTNER_ORGS fehlen)")
    if p.inline_scripts: errors.append(f"{rel}: Inline-Skript (CSP)")
    for img in p.imgs:
        if "alt" not in img: errors.append(f"{rel}: img ohne alt")
        if "width" not in img or "height" not in img: warns.append(f"{rel}: img ohne width/height {img.get('src')}")
    # Überschriften nicht überspringen
    last = 0
    for h in p.heads:
        if last and h > last + 1: errors.append(f"{rel}: Überschriftensprung h{last}->h{h}")
        last = h
    # interne Links
    for href in p.hrefs:
        if href.startswith(("mailto:", "tel:")): continue
        if href.startswith("http"):
            if href.startswith(DOMAIN):
                href = href[len(DOMAIN):] or "/"
            else:
                continue
        if href.startswith("#"):
            if href[1:] not in p.ids: errors.append(f"{rel}: Anker {href} fehlt")
            continue
        target = route_to_file(href)
        if not target: errors.append(f"{rel}: Link {href} nicht auflösbar"); continue
        if "#" in href:
            frag = href.split("#")[1]
            tp = pages.get(target) or None
            ttxt = open(target, encoding="utf-8").read()
            if f'id="{frag}"' not in ttxt: errors.append(f"{rel}: Anker {href} fehlt im Ziel")
    # Asset-Referenzen
    for m in re.finditer(r'(?:src|href)="(/assets/[^"?]+|/favicon\.svg|/site\.webmanifest)', txt):
        if not os.path.isfile(os.path.join(ROOT, m.group(1).lstrip("/"))): errors.append(f"{rel}: Asset fehlt {m.group(1)}")
    # Fremde Hosts (CSP)
    for m in re.finditer(r'(?:src|href)="(https?://[^"]+)"', txt):
        u = m.group(1)
        if m.group(0).startswith("src=") and not u.startswith(DOMAIN): errors.append(f"{rel}: externes src {u}")
        if "stylesheet" in txt[max(0, m.start()-40):m.start()] and not u.startswith(DOMAIN): errors.append(f"{rel}: externes CSS {u}")
    print(f"{rel:48s} words={p.words:4d} title={len(t):2d} desc={len(d):3d}")

for k, v in titles.items():
    if len(v) > 1: errors.append(f"Doppelter Title: {k} -> {v}")
for k, v in descs.items():
    if len(v) > 1: errors.append(f"Doppelte Description: {v}")

sm = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
for loc in re.findall(r"<loc>(.*?)</loc>", sm):
    if not route_to_file(loc[len(DOMAIN):] or "/"): errors.append(f"Sitemap-URL ohne Seite: {loc}")


# ------------------------------------------------------------------ Tiefenprüfungen (GEO/SEO, Story, Kontrast)
import math
TOK = dict(re.findall(r"--(color-[a-z0-9-]+):\s*oklch\(([^)]*)\)", open(os.path.join(ROOT, "assets", "tokens.css"), encoding="utf-8").read()))

def lum_oklch(v):
    """OKLCH (aus tokens.css) -> relative Leuchtdichte nach WCAG."""
    parts = v.replace("%", "").split()
    L, C, h = float(parts[0]) / 100, float(parts[1]), float(parts[2])
    a_, b_ = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
    l_ = (L + 0.3963377774 * a_ + 0.2158037573 * b_) ** 3
    m_ = (L - 0.1055613458 * a_ - 0.0638541728 * b_) ** 3
    s_ = (L - 0.0894841775 * a_ - 1.2914855480 * b_) ** 3
    r = 4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_
    g = -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_
    bl = -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_
    r, g, bl = [min(1, max(0, c)) for c in (r, g, bl)]
    return 0.2126 * r + 0.7152 * g + 0.0722 * bl

def contrast(a, b):
    la, lb = sorted((lum_oklch(TOK[a]), lum_oklch(TOK[b])), reverse=True)
    return (la + 0.05) / (lb + 0.05)

# Farbpaare, wie sie auf der Seite vorkommen (Text 4.5:1)
for fg, bg, need in [
    ("color-ink", "color-paper", 4.5), ("color-ink-2", "color-paper", 4.5), ("color-muted", "color-paper", 4.5),
    ("color-muted", "color-paper-2", 4.5), ("color-ink-2", "color-paper-2", 4.5), ("color-accent", "color-paper", 4.5),
    ("color-accent-ink", "color-accent", 4.5), ("color-accent-ink", "color-accent-deep", 4.5), ("color-accent-deep", "color-accent-ink", 4.5),
    ("color-on-night", "color-night", 4.5), ("color-on-night-muted", "color-night", 4.5), ("color-on-night-muted", "color-night-2", 4.5),
    ("color-accent-night", "color-night", 4.5), ("color-accent-night", "color-night-2", 4.5), ("color-ink", "color-accent-soft", 4.5),
    ("color-accent-ink", "color-accent-fill-night", 4.5), ("color-focus-night", "color-night", 3), ("color-focus", "color-paper", 3),
]:
    c = contrast(fg, bg)
    if c < need: errors.append(f"Kontrast {fg} auf {bg}: {c:.2f} < {need}")

sm_urls = re.findall(r"<loc>(.*?)</loc>", sm)
llms = open(os.path.join(ROOT, "llms.txt"), encoding="utf-8").read()
for u in sm_urls:
    if u not in llms: errors.append(f"llms.txt ohne {u}")
# llms-full.txt: je deutscher Seite ein Abschnitt, und jede Zwischenüberschrift der Seite steht dort als eigene Zeile
full_p = os.path.join(ROOT, "llms-full.txt")
full = open(full_p, encoding="utf-8").read() if os.path.isfile(full_p) else ""
if not full: errors.append("llms-full.txt fehlt")
klar = lambda t: " ".join(html.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\u00ad", "").replace("\u00a0", " ").split())
for u in sm_urls if full else []:
    path = u.replace(DOMAIN, "") or "/"
    if path == "/en" or path.startswith("/en/"): continue
    teil = re.search(r"\nURL: " + re.escape(u) + r"\n(.*?)(?=\n## |\Z)", full, re.S)
    if not teil: errors.append(f"llms-full.txt ohne Abschnitt für {path}"); continue
    if path == "/ki-readiness": continue  # kuratierte Textfassung des Werkzeugs
    zeilen = set(teil.group(1).split("\n"))
    haupt = re.search(r"<main\b.*?</main>", pages[route_to_file(path)][0], re.S).group(0)
    for h in re.findall(r"<h2\b[^>]*>(.*?)</h2>", haupt, re.S):
        if "### " + klar(h) not in zeilen: errors.append(f"llms-full.txt: Überschrift „{klar(h)}“ von {path} fehlt als eigene Zeile")

inbound = {}
for f, (txt, p) in pages.items():
    for href in set(p.hrefs):
        if href.startswith(("mailto:", "tel:", "#", "http")) and not href.startswith(DOMAIN): continue
        tgt = href.replace(DOMAIN, "").split("#")[0].split("?")[0] or "/"
        if os.path.relpath(f, ROOT) != (("index.html" if tgt == "/" else tgt.lstrip("/") + ".html")):
            inbound.setdefault(tgt, set()).add(os.path.relpath(f, ROOT))
for u in sm_urls:
    path = u.replace(DOMAIN, "") or "/"
    n = len(inbound.get(path, ()))
    if n < 4: errors.append(f"zu wenige interne Links auf {path}: {n}")

ALL_DEF = set()
for f, (txt, p) in pages.items():
    for m in re.finditer(r'"@id":"([^"]+)","@type"|"@type":"[A-Za-z]+","@id":"([^"]+)"', txt): ALL_DEF.add(m.group(1) or m.group(2))
for f, (txt, p) in pages.items():
    rel = os.path.relpath(f, ROOT)
    ids_defined, ids_ref = set(), set()
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', txt, re.S):
        g = json.loads(m.group(1)).get("@graph", [])
        def walk(o, top):
            if isinstance(o, dict):
                if "@id" in o and len(o) == 1: ids_ref.add(o["@id"])
                elif "@id" in o and top: ids_defined.add(o["@id"])
                for v in o.values(): walk(v, False)
            elif isinstance(o, list):
                for v in o: walk(v, top)
        for n in g:
            if "@id" in n: ids_defined.add(n["@id"])
            walk({k: v for k, v in n.items() if k != "@id"}, False)
    for r in ids_ref:
        if r not in ids_defined and r not in ALL_DEF and not r.startswith("https://www.schubart-dulgeridis.de/"): errors.append(f"{rel}: Schema-Referenz {r} ohne Definition")
    if '"speakable"' in txt and 'class="answer"' not in txt and 'class="lead"' not in txt: errors.append(f"{rel}: speakable ohne .answer")

# S&D-Palette: in den Stylesheets nur Markenfarben erlaubt
# Farben nur über Tokens (tokens.css); Formen eckig (Wayfind: Radius 0, Pillen nur über --radius-pill)
for css in glob.glob(os.path.join(ROOT, "assets", "*.css")):
    name = os.path.basename(css)
    if name in ("tokens.css", "lab.build.css", "ki-readiness.css"):
        continue
    txt = open(css, encoding="utf-8").read()
    if re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(", re.sub(r"/\*.*?\*/", "", txt, flags=re.S)):
        errors.append(f"{name}: Farbwert außerhalb von tokens.css")
    for m in re.finditer(r"border-radius:\s*([^;}]+)", txt):
        if m.group(1).strip() not in ("0", "var(--radius-pill)", "var(--radius-card)"):
            errors.append(f"{name}: border-radius {m.group(1).strip()} (Wayfind: eckig)")

# Preise nur auf der InnoLab-Seite
for f, (txt, p_) in pages.items():
    rel = os.path.relpath(f, ROOT)
    if rel in ("innolab.html", "en/innolab.html"): continue
    body = re.sub(r'<script type="application/ld\+json">.*?</script>', "", txt, flags=re.S)
    if re.search(r"\d[\d.,]*\s*(?:&nbsp;)?(?:€|Euro)", html.unescape(re.sub(r"<[^>]+>", " ", body))): errors.append(f"{rel}: Preis oder Festpreis außerhalb der InnoLab-Seite")

# KI-Feld der Startseite: Die große Zahl ist die Zahl der Aussagen im KI-Check
for rel, js in (("index.html", "assets/ki-readiness.js"), ("en.html", "assets/ki-readiness.en.js")):
    zahl = re.search(r'class="schild"><b>(\d+)</b>', open(os.path.join(ROOT, rel), encoding="utf-8").read())
    n = len(re.findall(r'\{ id: "\w+", no: "\d+"', open(os.path.join(ROOT, js), encoding="utf-8").read()))
    if not zahl or int(zahl.group(1)) != n:
        errors.append(f"{rel}: Zahl im KI-Feld ({zahl.group(1) if zahl else 'fehlt'}) passt nicht zu den {n} Aussagen in {js}")

print()
for w in warns: print("WARN ", w)
for e in errors: print("FEHLER", e)
print(f"\n{len(files)} Dateien, {len(errors)} Fehler, {len(warns)} Warnungen")
sys.exit(1 if errors else 0)
