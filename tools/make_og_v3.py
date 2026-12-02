#!/usr/bin/env python3
"""Social-Bilder (Open Graph, 1200x630) im Wayfind-Look der Fassung 3.

Oben die Wortmarke, darunter die Überschrift der Seite, unten eine Tafelzeile auf Tinte mit dem Kern der Seite.
Deutsche und englische Fassung (og-*.en.jpg über den Katalog tools/i18n/en.json). Nur belegte Angaben, keine Preise.

Aufruf:  python3 tools/make_og_v3.py          (Node + Playwright, siehe tools/og_render.js)
         python3 tools/make_og_v3.py --all    (alle Bilder neu)
"""
import hashlib, html, json, os, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(__file__))
from siteinfo import PARTNERS  # noqa: E402
from pages_innolab import FORMATS  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
STATE = os.path.join(ROOT, "tools", "og_state.json")
VERSION = "v3-1"
A = "file://" + ROOT

CSS = f"""
@font-face{{font-family:"Chivo Mono";font-weight:400;src:url("{A}/assets/fonts/chivo-mono-latin-400.woff2")}}
@font-face{{font-family:"Chivo Mono";font-weight:500;src:url("{A}/assets/fonts/chivo-mono-latin-500.woff2")}}
@font-face{{font-family:"Chivo Mono";font-weight:800;src:url("{A}/assets/fonts/chivo-mono-latin-800.woff2")}}
:root{{--paper:oklch(95.5% 0.006 250);--ink:oklch(16% 0.014 262);--ink2:oklch(29% 0.014 262);--muted:oklch(76% 0.012 255);
--rule:oklch(34% 0.014 262);--lime:oklch(87% 0.19 125);--cobalt:oklch(51% 0.22 264);--s:oklch(62% 0.2 33);--l:oklch(60% 0.15 160);--f:oklch(55% 0.18 305)}}
*{{box-sizing:border-box;margin:0}}
body{{width:1200px;height:630px;overflow:hidden;background:var(--paper);color:var(--ink);font-family:"Chivo Mono",monospace;
display:grid;grid-template-rows:96px 1fr 172px}}
.top{{display:flex;align-items:center;justify-content:space-between;padding:0 64px;border-bottom:2px solid var(--ink)}}
.wm{{display:flex;align-items:center;gap:10px;font:800 30px/1 "Chivo Mono";letter-spacing:-.02em}}
.wm b{{background:var(--ink);color:var(--lime);padding:5px 10px}}
.url{{font:500 20px/1 "Chivo Mono"}}
.mid{{display:flex;align-items:center;padding:0 64px}}
h1{{font:800 66px/1 "Chivo Mono";letter-spacing:-.03em;max-width:1072px}}
.board{{background:var(--ink);color:var(--paper);display:flex;align-items:stretch;padding:0 64px}}
.cell{{flex:1;display:flex;flex-direction:column;justify-content:center;gap:10px;padding:0 20px;border-left:1px solid var(--rule)}}
.cell:first-child{{padding-left:0;border-left:0}}
.cell small{{font:500 17px/1.2 "Chivo Mono";color:var(--muted)}}
.cell b{{font:800 22px/1.15 "Chivo Mono"}}
.cell .fig{{font:800 52px/1 "Chivo Mono";color:var(--lime);letter-spacing:-.03em;white-space:nowrap}}
.cell .fig span{{font:500 18px/1 "Chivo Mono";color:var(--muted);margin-left:8px;letter-spacing:0}}
.sq{{display:inline-block;width:20px;height:20px;border:2px solid var(--paper);margin-right:12px;vertical-align:-3px}}
.sq.s{{background:var(--s)}}.sq.l{{background:var(--l)}}.sq.f{{background:var(--f)}}
.p{{display:flex;align-items:center;gap:16px}}.p img{{width:84px;height:84px;object-fit:cover;border:2px solid var(--paper)}}
.board.cobalt{{background:var(--cobalt)}}.board.cobalt .cell{{border-left-color:oklch(75% 0.12 264)}}.board.cobalt .fig{{color:oklch(99.5% 0.003 250)}}
.board.cobalt small,.board.cobalt .fig span{{color:oklch(99.5% 0.003 250)}}
"""


def tage(f):
    return "2 + 1" if f["id"] == "change-leadership" else str(f["days"])


def board_formats():
    short = {"sprint": "Sprint", "design": "Design", "learning-design": "Learning Design", "change-leadership": "Change", "scorecard": "Scorecard"}
    return "".join(f'<div class="cell"><small>{short[f["id"]]}</small><p class="fig">{tage(f)}<span>Tage</span></p></div>' for f in FORMATS)


def board_lines():
    rows = [("s", "Strategie, Vertrieb &amp; Innovation"), ("l", "Leadership &amp; Organisation"), ("f", "Finance &amp; Transformation")]
    return "".join(f'<div class="cell"><b><span class="sq {c}"></span>{n}</b></div>' for c, n in rows)


def board_partners():
    out = []
    for k in ("constantin-schubart", "oliver-meschkat", "marcel-dulgeridis"):
        p = PARTNERS[k]
        out.append(f'<div class="cell"><div class="p"><img src="{A}{p["img_sm"]}" alt=""><b>{html.escape(p["name"])}</b></div></div>')
    return "".join(out)


def board_kontakt():
    return ('<div class="cell"><small>Erstgespräch</small><p class="fig">20 bis 30<span>Minuten</span></p></div>'
            '<div class="cell"><small>Wo</small><b>Microsoft Teams</b></div>'
            '<div class="cell"><small>Kosten</small><b>kostenlos</b></div>')


def board_ki():
    return ('<div class="cell"><small>Dauer</small><p class="fig">3<span>Minuten</span></p></div>'
            '<div class="cell"><small>Aussagen</small><p class="fig">8</p></div>'
            '<div class="cell"><small>Perspektiven</small><p class="fig">2</p></div>')


JOBS = [
    ("/assets/img/og-verbindet.jpg", "Fünf Wege vom Beschluss in den Alltag.", board_formats, ""),
    ("/assets/img/og-innolab.jpg", "Fünf Formate, bei Ihnen vor Ort.", board_formats, ""),
    ("/assets/img/og-fokusfelder.jpg", "Drei Linien durch Ihre Organisation.", board_lines, ""),
    ("/assets/img/og-ueber-uns.jpg", "Drei Partner, eine GmbH.", board_partners, ""),
    ("/assets/img/og-kontakt.jpg", "Ein Termin, drei Ansprechpartner.", board_kontakt, ""),
    ("/assets/img/og-ki-readiness.jpg", "Ihr KI-Gap in drei Minuten.", board_ki, "cobalt"),
]


def page_html(head, board, cls):
    return f"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="top"><p class="wm">THE GAP <b>Lab</b></p><p class="url">gap-lab.de</p></div>
<div class="mid"><h1>{html.escape(head)}</h1></div>
<div class="board {cls}">{board()}</div>
<script>document.fonts.ready.then(function(){{var h=document.querySelector("h1"),m=document.querySelector(".mid"),s=66;
while((h.scrollHeight>m.clientHeight-24||h.scrollWidth>h.clientWidth)&&s>40){{s-=2;h.style.fontSize=s+"px"}}window.__fit=true}});</script></body></html>"""


def main():
    state = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {}
    force = "--all" in sys.argv
    tmp = tempfile.mkdtemp(prefix="og_v3_")
    import i18n
    tr = i18n.Translator(i18n.load_catalog())
    items = []
    for path, head, board, cls in JOBS:
        doc = page_html(head, board, cls)
        items.append((path, doc))
        items.append((path.replace(".jpg", ".en.jpg"), i18n.translate_fragment(doc, tr, "OG " + path)))
    if tr.missing:
        print(f"WARNUNG: {len(tr.missing)} Texte für englische Social-Bilder fehlen im Katalog:", list(tr.missing)[:10])
    todo = []
    for path, doc in items:
        h = hashlib.sha1((VERSION + doc).encode()).hexdigest()[:12]
        dst = os.path.join(ROOT, path.lstrip("/"))
        if not force and state.get(path) == h and os.path.exists(dst):
            continue
        f = os.path.join(tmp, os.path.basename(dst).replace(".jpg", ".html"))
        open(f, "w", encoding="utf-8").write(doc)
        todo.append({"html": f, "out": dst})
        state[path] = h
    if todo:
        spec = os.path.join(tmp, "jobs.json")
        json.dump(todo, open(spec, "w"))
        subprocess.run(["node", os.path.join(ROOT, "tools", "og_render.js"), spec], check=True)
    json.dump(state, open(STATE, "w", encoding="utf-8"), indent=1, sort_keys=True)
    print(f"{len(todo)} Bild(er) neu erzeugt")


if __name__ == "__main__":
    main()
