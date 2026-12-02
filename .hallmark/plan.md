# THE GAP Lab, Neubau 2026-12 (Fassung 3)

Arbeitsnotiz für den Neubau. Vorschau auf Branch `claude/upbeat-ptolemy-hd6czs` (Vercel-Branch-Vorschau),
live erst nach Freigabe durch Marcel (dann `main` vorspulen).

## Auftrag (Marcel, 2. Dezember 2026)
- Grundidee wie Schubart & Dulgeridis: maximal aufgeräumt, auf das Wesentliche reduziert.
- CI viel innovativer, NICHT wie S&D (kein Navy/Gold, nicht Newsprint). Farben und Theme frei.
- Kern: Personalentwicklung, drei Fokusfelder, praktisch angeboten über die fünf InnoLab-Formate.
- Freigegebener Aufbau: Start, Formate (/innolab), Fokusfelder (eine Seite), Über uns, Kontakt,
  KI-Readiness Check (neuer Look), Impressum, Datenschutz, englische Fassung.
  Leistungen geht in Start und Formate auf; FAQ und Glossar entfallen als Seiten (kurze Abschnitte vor Ort).

## Gestaltung (Hallmark v2.0.0)
- Theme Wayfind (Deal 1/3), Farbweg platform; accent-2 Bernstein ersetzt durch Limette (kein Gold-Anklang).
- Cobalt = das Lebendige und die Hauptaktion; Limette = Zahlen auf Tinte; Liniennetz: drei Fokusfelder als Linien
  mit kleinen Farbquadraten (S Strategie/Vertrieb/Innovation, L Leadership/Organisation, F Finance/Transformation).
- Schrift: Chivo Mono 400/500/800, lokal (assets/fonts/chivo-mono-latin-*.woff2, OFL).
- Draw 851c24: Index-First, Hero Banner, Nav Masthead, Footer Letter close. Ausgelassen: Grid, Split.
- Signatur: die fünf Formate als Abfahrtstafel (Format, Linien, Tage in Limette, Ergebnis); Wahl "Wo hakt es?"
  markiert das passende Format.
- Regeln: keine Eyebrows, keine Versal-Labels, keine Mitte-Punkt-Ketten, keine Gedankenstriche (bis statt –),
  max. ~80 Wörter je Bildschirm, max. 450 sichtbare Wörter je Seite, nichts erfinden, Preise nur auf /innolab.

## Technik
- tools/build.py bleibt (JSON-LD, Sitemap, llms.txt, hreflang, i18n), Seiten neu aus tools/lab_pages.py,
  Kopf/Fuß neu, CSS assets/lab.css (+ tokens.css, base.css), JS assets/lab.js.
- Alte Adressen per 301 in vercel.json: /leistungen, /faq, /glossar, /fokusfelder/* (und /en-Gegenstücke).
- KI-Check: Markup und JS bleiben, .kic-Variablen in lab.css auf neue Tokens gemappt.
- Englisch: neue Texte in tools/i18n/en.json übersetzen (STYLE.md), --i18n-todo.
- Social-Bilder neu im Wayfind-Look (tools/make_og_v2.py anpassen).
