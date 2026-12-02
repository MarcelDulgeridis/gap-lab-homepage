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
VERSION = "v3-uv1"
A = "file://" + ROOT

CSS = f"""
@font-face{{font-family:"Outfit";font-weight:300;src:url("{A}/assets/fonts/outfit-latin-300.woff2")}}
@font-face{{font-family:"Outfit";font-weight:500;src:url("{A}/assets/fonts/outfit-latin-500.woff2")}}
@font-face{{font-family:"Onest";font-weight:400;src:url("{A}/assets/fonts/onest-latin-400.woff2")}}
:root{{--night:oklch(14% 0.02 290);--on:oklch(93% 0.035 300);--muted:oklch(77% 0.05 300);--rule:oklch(29% 0.04 290);
--accent:oklch(50% 0.25 290);--accent-night:oklch(75% 0.15 295);--accent-ink:oklch(97.5% 0.01 300);--arule:oklch(72% 0.14 292);--soft:oklch(86% 0.08 295)}}
*{{box-sizing:border-box;margin:0}}
body{{width:1200px;height:630px;overflow:hidden;background:var(--night);color:var(--on);font-family:"Onest",sans-serif;
display:grid;grid-template-rows:96px 1fr 172px}}
.top{{display:flex;align-items:center;justify-content:space-between;padding:0 64px;border-bottom:1px solid var(--rule)}}
.wm{{display:flex;align-items:baseline;gap:9px;font:500 32px/1 "Outfit";letter-spacing:-.03em;text-transform:lowercase}}
.wm b{{color:var(--accent-night);font-weight:500}}
.url{{font:500 20px/1 "Outfit";color:var(--muted)}}
.mid{{display:flex;align-items:center;padding:0 64px}}
h1{{font:500 72px/1 "Outfit";letter-spacing:-.03em;text-transform:lowercase;max-width:1072px}}
.board{{background:var(--accent);color:var(--accent-ink);display:flex;align-items:stretch;padding:0 64px}}
.cell{{flex:1;display:flex;flex-direction:column;justify-content:center;gap:8px;padding:0 20px;border-left:1px solid var(--arule)}}
.cell:first-child{{padding-left:0;border-left:0}}
.cell small{{font:500 18px/1.2 "Outfit";color:var(--accent-ink);text-transform:lowercase}}
.cell b{{font:500 23px/1.15 "Outfit";text-transform:lowercase}}
.cell .fig{{font:300 56px/1 "Outfit";letter-spacing:-.03em;white-space:nowrap}}
.cell .fig span{{font:500 18px/1 "Outfit";margin-left:8px;letter-spacing:0;text-transform:lowercase}}
.sq{{display:inline-block;width:18px;height:18px;margin-right:12px;vertical-align:-2px;background:var(--accent-ink)}}
.sq.l{{background:var(--soft)}}.sq.f{{background:transparent;box-shadow:inset 0 0 0 2px var(--accent-ink)}}
.p{{display:flex;align-items:center;gap:16px}}.p img{{width:88px;height:88px;object-fit:cover}}
.board.cobalt{{background:var(--accent)}}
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
