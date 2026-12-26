# THE GAP Lab: Gestaltungssystem

Festgehalten am 26.12.2026 vor der Aufwertung „Die Lücke schließt sich“. Dieses Dokument beschreibt das bestehende
System, es führt nichts Neues ein. Quelle aller Werte ist `assets/tokens.css`. Bei Widerspruch gilt die Datei, nicht
dieses Dokument. Nicht im Deployment (`.vercelignore`).

## Was die Marke ausmacht

- Violett, Nachtschwarz, Lavendel. Kein Navy, kein Gold (das ist Schubart & Dulgeridis).
- Durchgehend eckig: `--radius-card: 0`, `--radius-pill: 0`. Keine Rundungen, keine Pillen.
- Zwei Schriften, lokal ausgeliefert: Outfit (300, 500) für Überschriften, Navigation, Schaltflächen und Ziffern,
  Onest (400) für Fließtext. Keine dritte Schrift, kein drittes Gewicht.
- Normale deutsche Schreibung, Überschriften enden mit Punkt, Sie-Form, keine Gedankenstriche als Satzzeichen.
- Erster Bildschirm dunkel (Farbweg night), Inhalte darunter auf Lavendel, ein violettes Farbfeld für den KI-Check.
- Signaturen: die Lücken-Grafik „Beschlossen, THE GAP Lab, Gelebt“ und die Tafel der fünf Formate.

## Farbe

Alle Farben stehen als `oklch()` in `tokens.css`, mit Hex-Rückfall für alte Browser im selben Block.
`tools/audit.py` meldet jeden Farbwert außerhalb von `tokens.css` als Fehler.

| Rolle | Token | Wert | Einsatz |
|---|---|---|---|
| Papier | `--color-paper` | oklch(95.5% 0.018 300) | Seitengrund hell (Lavendel) |
| Papier 2 | `--color-paper-2` | oklch(92% 0.03 300) | Flächen, Fuß, Kästen |
| Papier 3 | `--color-paper-3` | oklch(98.5% 0.008 300) | hellste Fläche, Druck |
| Tinte | `--color-ink` | oklch(18% 0.02 300) | Text, Linien, Umriss-Schaltfläche |
| Tinte 2 | `--color-ink-2` | oklch(29% 0.03 300) | Fließtext zweiter Ordnung |
| Gedämpft | `--color-muted` | oklch(45% 0.05 300) | Nebentext, Tabellenköpfe |
| Linie | `--color-rule` | oklch(84% 0.04 300) | Haarlinien |
| Linie 2 | `--color-rule-2` | oklch(68% 0.08 295) | betonte Linien |
| Akzent | `--color-accent` | oklch(50% 0.25 290) | Hauptaktion, Farbfeld, Fokus |
| Akzent tief | `--color-accent-deep` | oklch(43% 0.22 290) | Hover der Hauptaktion |
| Akzent weich | `--color-accent-soft` | oklch(86% 0.08 295) | Hover in Reitern |
| Auf Akzent | `--color-accent-ink` | oklch(97.5% 0.01 300) | Text auf Violett |
| Nacht | `--color-night` | oklch(14% 0.02 290) | erster Bildschirm, Tafel |
| Nacht 2 | `--color-night-2` | oklch(18.5% 0.028 290) | Zeilen-Hover, Zwischenband |
| Nacht-Linie | `--color-night-rule` | oklch(29% 0.04 290) | Haarlinien auf Nacht |
| Auf Nacht | `--color-on-night` | oklch(93% 0.035 300) | Text auf Nacht |
| Auf Nacht gedämpft | `--color-on-night-muted` | oklch(77% 0.05 300) | Nebentext auf Nacht |
| Akzent auf Nacht | `--color-accent-night` | oklch(75% 0.15 295) | Hervorhebung, Links auf Nacht |
| Akzentfläche auf Nacht | `--color-accent-fill-night` | oklch(56% 0.25 290) | Quadrat der Lücke, Hauptaktion im Hero |
| Fokus | `--color-focus`, `--color-focus-night` | wie Akzent, heller auf Nacht | Fokusrahmen, 2 px |

Regel: Violett ist die Hauptaktion und die Lücke. Es steht nie als Dekoration.

## Schrift

| Stufe | Token | Wert |
|---|---|---|
| Display | `--text-display` | clamp(2.75rem, 5vw + 1rem, 5.25rem) |
| Display klein | `--text-display-s` | clamp(2.25rem, 4vw + 0.5rem, 3.75rem) |
| Abschnitt | `--text-section` | clamp(2rem, 2.5vw + 1rem, 3.5rem) |
| Titel | `--text-title` | clamp(1.25rem, 0.75vw + 0.875rem, 1.625rem) |
| Vorspann | `--text-lead` | clamp(1.125rem, 0.35vw + 1rem, 1.375rem) |
| Feste Stufen | `--text-xs` bis `--text-3xl` | 0.8125, 0.875, 1, 1.25, 1.5625, 1.953, 2.441 rem (Faktor 1,25) |

- Überschriften: Outfit 500, Laufweite `--tracking-display` (-0.03em), Zeilenhöhe 1 bis 1.1, `text-wrap: balance`.
- Fließtext: Onest 400, 1 rem, Zeilenhöhe 1.55, höchstens 65 Zeichen je Zeile.
- Ziffern als Blickfang (Tage, Preise): Outfit 300, groß.
- h1 höchstens 16 bis 20 Zeichen breit, h2 höchstens 30.

## Abstand und Raster

- Abstände: `--space-3xs` 2, `2xs` 4, `xs` 8, `sm` 12, `md` 16, `lg` 24, `xl` 40, `2xl` 64, `3xl` 96, `4xl` 144 px.
- Abschnitte: `--section-gap-s` 120, `--section-gap` 144, `--section-gap-l` 176 px.
- Raster: 12 Spalten, `--gap-columns` 32 px, `--container` 1440 px, `--gutter` 64 px (auf kleinen Breiten enger, siehe `base.css`).
- Umbrüche: 72rem (Navigation wird Menü), 60rem (mehrspaltig wird einspaltig), 40rem (Handy), 19.5rem (sehr schmal).
- Linien: `--rule-hair` 1 px, `--rule-ctl` 1.5 px. Abschnitte werden durch Linien und Abstand getrennt, nicht durch Schatten.

## Bewegung

- Bisher nur Farbwechsel beim Überfahren: `--dur-micro` 120 ms mit `--ease-out` cubic-bezier(0.16, 1, 0.3, 1).
- Vorhanden, bisher ungenutzt: `--dur-short` 220 ms, `--dur-long` 420 ms, `--ease-in`, `--ease-in-out`.
- `prefers-reduced-motion` ist berücksichtigt. Keine Dauerschleifen, kein Einblenden beim Scrollen.

## Bausteine

| Baustein | Klasse | Merkmal |
|---|---|---|
| Kopf | `.mast` | klebend, Wortmarke mittig, DE/EN-Umschalter, ab 72rem Menü |
| Hero | `.hero` | Nacht, Überschrift links über 8 Spalten, Vorspann und eine Aktion rechts |
| Lücken-Grafik | `.gapline` | Balken, violettes Quadrat, Balken mit drei Beschriftungen |
| Zwischenband | `.duo` | Branchen und Partner, mittig geteilt |
| Tafel | `.board`, `.tafel` | Tabelle auf Nacht, Tage in Outfit 300 |
| Abschnitt | `.sec`, `.sec__head` | Überschrift über 7 Spalten, Nebensatz über 5 |
| Themen | `.themen` | drei Spalten auf Papier 2 |
| Ablauf | `.halte` | vier nummerierte Kästen, der erste auf Nacht |
| KI-Feld | `.signal`, `.schild` | violettes Farbfeld, große Ziffer |
| Schluss | `.schluss`, `.statement` | ein Satz, eine Aktion |
| Fuß | `.letter` | Briefschluss auf Papier 2 |
| Schaltfläche | `.btn`, `.btn--go` | eckig, 50 px hoch, Outfit 500; Hauptaktion violett gefüllt |
| Fragen | `.fragen details` | natives Aufklappen, Plus und Minus im Quadrat |

## Regeln, die bleiben

- Keine Cookies, keine Tracker, keine externen Schriften, Skripte oder Bilder.
- Strenge Content-Security-Policy: kein Inline-CSS, kein Inline-JavaScript.
- Inhalte sind ohne JavaScript vollständig erreichbar. Die Klasse `js` am `html`-Element setzt `assets/lab.js` vor dem ersten Bild.
- Tippflächen mindestens 44 px. Fokusrahmen 2 px, auf Nacht in `--color-focus-night`.
- Nur belegte Angaben. Preise nur auf `/innolab`.
- Quellen sind `tools/` und `assets/`. Die erzeugten HTML-Dateien und `lab.build.css` werden nie von Hand geändert.

## Befund vor der Aufwertung

Das System ist in sich stimmig: Alle Farben laufen über Tokens (`audit.py` erzwingt das), Abstände fast immer, es gibt zwei Schriftgewichte
für Überschriften und eines für Text, alle Ecken sind eckig. Die Schwäche liegt nicht im System, sondern in der
Inszenierung: Abschnitte haben fast dasselbe Gewicht, die Schriftstufen zwischen 1 rem und 1.5625 rem tragen fast
alles, und Bewegung fehlt. Die Aufwertung nutzt deshalb vorhandene Tokens stärker (Display-Stufen, `--dur-long`,
`--section-gap-l`) und führt keine neuen Farben, Schriften oder Radien ein.

## Verbotsliste aus der Marktschau (Eskalation)

Stand 26.12.2026. Angesehen wurden die Startseiten von neun Anbietern, je Desktop und Handy: Haufe Akademie,
Management Circle, TÜV Rheinland Akademie, HPI d-school (Professionals), Kraus & Partner, launchlabs, Dark Horse,
Board of Innovation, Strategyzer. Die zehnte, ideeologen.de, war beim Anbieter nicht erreichbar. Bilder von fremden
Bildservern luden in der Prüfumgebung nicht; bei Dark Horse sind deshalb nur Text und Aufbau belegt.
Von keiner Seite wird Gestaltung oder Text übernommen.

Das machen alle neun, und deshalb macht es gap-lab.de nicht:

1. Die Seite ist ein Stapel unabhängiger Abschnitte. Keiner baut auf dem vorigen auf.
2. Der Einstieg ist ein Behauptungssatz auf Foto oder Farbfläche mit Knopf oder Suchfeld. Es passiert nichts.
3. Das Angebot steht als Liste oder Kartenraster von Themen und Leistungen da.
4. Man kann nichts ausprobieren. Zu bedienen sind nur Suche, Menü, Karussell und Aufklapper.
5. Der Text spricht von Zukunft, Future oder Transformation.
6. Die Seite endet mit einem Newsletter- oder Kontaktband über einem großen Fuß.
7. Fremddienste laden mit: Cookie-Banner, Zählpixel, eingebettete Dienste.

Bei acht von neun, also ebenfalls gemieden: Beweis durch Kundenlogos, große Zahlen, Siegel oder Zitate;
Menschen als Porträtreihe oder Workshop-Foto; Kacheln mit Neuigkeiten, Blog oder Magazin.

Wo der Auftrag selbst eine Ausnahme setzt: der Kernsatz mit „Erstgespräch buchen“ im ersten Bild, die Formate-Tafel,
die drei Partner als echte Fotos am Tisch, Branchen und Partner unter den heutigen Überschriften.
