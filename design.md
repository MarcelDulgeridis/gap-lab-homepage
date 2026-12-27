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
| Papier 2 | `--color-paper-2` | oklch(92% 0.03 300) | Flächen, Kästen |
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
| Abschnitt | `--text-section` | clamp(2rem, 2.5vw + 1rem, 3.25rem) |
| Titel | `--text-title` | clamp(1.25rem, 0.75vw + 0.875rem, 1.55rem) |
| Vorspann | `--text-lead` | clamp(1.125rem, 0.35vw + 1rem, 1.315rem) |
| Feste Stufen | `--text-xs` bis `--text-3xl` | 0.8125, 0.875, 1, 1.25, 1.5625, 1.953, 2.441 rem (Faktor 1,25) |

Abschnitt, Titel und Vorspann enden bei dem Wert, den sie bei 1440 px Fensterbreite erreichen. Der Container endet dort, also zeigen breitere Fenster dieselbe Schriftgröße und dieselben Umbrüche.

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
| Hero | `.hero`, `.hero--luecke` | Nacht, beginnt 40 px unter der Kopfzeile (24 px am Handy), Überschrift links über 8 Spalten, Vorspann und eine Aktion rechts |
| Lücken-Grafik | `.gapline` | Balken, violettes Quadrat, Balken mit drei Beschriftungen |
| Zwischenband | `.duo`, `.duo__col`, `.duo__impl`, `.duo__lead`, `.duo__dock`, `.duo__marke` | drei gleich dunkle Kästchen (Nacht 2) direkt unter der Lücken-Grafik: Branchen und Partner als Zeilen mit Haarlinie und violettem Quadrat; der Digitalisierungspartner bewusst ruhig: oben Titel und Claim, unten das verlinkte Logo auf kleiner heller Fläche (das Logo ist dunkel) und ein Satz in gedämpfter Schrift, kein Knopf. Wortlaut wie auf schubart-dulgeridis.de. Bis 64rem zwei Kästchen und der Digitalisierungspartner darunter über die ganze Breite, bis 40rem einspaltig |
| Tafel | `.board`, `.tafel` | Tabelle auf Nacht, Tage in Outfit 300 |
| Abschnitt | `.sec`, `.sec__head` | Überschrift über 7 Spalten, Nebensatz über 5 |
| Themen | `.felder--themen`, `.feld__kern`, `.feld__mensch`, `.feld__name` | je Fokusfeld zwei Kästchen auf Papier 2: links Name und vier Themen mit violettem Quadrat, rechts der Partner mit Porträt über die ganze Höhe, Name und kleinem Knopf zum Erstgespräch. Die rechte Spalte ist in allen Zeilen gleich breit (24rem), damit Porträts und Namen in einer Flucht stehen; bis 60rem liegt der Partner unter den Themen |
| Belege | `.beleg`, `.usp` | Nacht, links Überschrift und Satz in hellem Violett, rechts vier Belege im Raster 2 × 2; bis 75rem untereinander |
| Ablauf | `.gang` | nummerierte Kästchen, das erste auf Nacht; in jedem die Lücken-Linie, die sich von Schritt zu Schritt schließt; die Ziffer kommt aus dem CSS-Zähler |
| KI-Feld | `.signal`, `.schild` | violettes Farbfeld, große Ziffer; die Zahl wird aus `assets/ki-readiness.js` gezählt |
| Schluss | `.schluss`, `.statement`, `.wege`, `.weg`, `.weg__wer`, `.pfeil` | ein Satz, darunter drei Kästchen: links groß die Hauptaktion auf Nacht mit den drei Porträts, rechts gestapelt E-Mail und Telefon auf Papier 2; jedes Kästchen trägt einen Pfeil im Rahmen (Inline-SVG). Bis 60rem Hauptaktion oben, E-Mail und Telefon nebeneinander; bis 40rem einspaltig |
| Fuß | `.letter`, `.letter__kopf`, `.letter__wm`, `.letter__nav`, `.letter__legal` | auf Nacht: links Wortmarke, Gruß mit den drei Namen, E-Mail und Telefon; rechts drei benannte Linkgruppen (Leistungen, Unternehmen, Rechtliches); unten Firmenzeile und Stand |
| Terminbutton | `.termin` (mit `.btn`), `.person-box` | je Partner der eigene Weg zum Erstgespräch: Buchung mit Vorauswahl oder, solange kein Buchungsweg besteht, E-Mail mit Betreff. Der Name steht unsichtbar im Linktext. Auf der Startseite klein und als Kontur, auf Fokusfelder und Über uns violett gefüllt |
| Schaltfläche | `.btn`, `.btn--go` | eckig, 50 px hoch, Outfit 500; Hauptaktion violett gefüllt |
| Fragen | `.fragen details` | natives Aufklappen, Plus und Minus im Quadrat |

## Regeln, die bleiben

- Keine Cookies, keine Tracker, keine externen Schriften, Skripte oder Bilder.
- Strenge Content-Security-Policy: kein Inline-CSS, kein Inline-JavaScript.
- Inhalte sind ohne JavaScript vollständig erreichbar. Die Klasse `js` am `html`-Element setzt `assets/lab.js` vor dem ersten Bild.
- Tippflächen mindestens 44 px. Fokusrahmen 2 px, auf Nacht in `--color-focus-night`.
- [Evolution] Team-Block (`.team`) am Handy (bis 40rem): Porträt und Name nebeneinander, der Terminknopf darunter über die ganze Breite; alle drei Knöpfe sind gleich breit.
- Fuß am Handy (bis 40rem): je Gruppe eine Zeile, links die Bezeichnung, rechts die Links nebeneinander (44 px Tippfläche). Die drei Namen unter dem Gruß stehen nur ab 40rem.
- [Evolution] Einleitungen (`.lead`) brechen ausgeglichen um (`text-wrap: balance`): kein einzelnes Wort in der letzten Zeile. Fließtext bleibt bei `pretty`.
- Niedrige Fenster (Höhe bis 28rem: Handy im Querformat, 400 % Zoom): der Kopf (`.mast`) scrollt mit, statt feststehend 17 bis 40 % der Höhe zu belegen.
- Sehr große Browser-Schrift am Handy (Breite bis 19.5rem): Telefonnummern dürfen umbrechen; im Partner-Kästchen (`.feld__mensch`) steht das Porträt über dem Namen.
- Themen am Handy (bis 40rem, mit Skript): Die drei Kästchen klappen auf und zu, das erste ist offen. Der Knopf (`.feld__auf`) liegt über der Kopfzeile, heißt wie das Fokusfeld und zeigt Plus oder Minus wie die Formate-Tafel. Ohne Skript und ab 40rem steht alles offen, der Wortlaut bleibt vollständig im HTML. Unter 360 px ist der Name eine Stufe kleiner, bei sehr großer Schrift steht das Zeichen über dem Namen.
- Ablauf am Handy (bis 40rem, `.gang--4`): eine senkrechte Linie, je Schritt ein Quadrat mit Titel und Satz, alles offen. Die drei Schritte des KI-Checks (`.gang--3`) stehen nur ab 40rem; am Handy sagen es Vorspann und Signale.
- Schlussband am Handy (360 px bis 40rem): E-Mail und Telefon als schmale Zeilen, Beschriftung links, Angabe ausgeschrieben rechts, ohne Pfeil. Darunter steht die Angabe unter der Beschriftung. Bei sehr großer Schrift stehen die drei Porträts über der Beschriftung.
- Abstände am Handy (bis 40rem): jeder Abschnitt hat oben und unten 40 px, unter Linie und Überschrift stehen 24 px. Keine Sonderwerte je Abschnitt.
- Klappknopf (`.auf`, Bausteine mit `data-klapp`): ein Muster für Band, Themen, Werdegang und KI-Auswertung. Nur bis 40rem und mit Skript; der Zustand steht in `aria-expanded` und `is-offen`. Offen beginnen Partner und das erste Fokusfeld; alle Werdegänge beginnen zu, die Profil-Links liegen darin. Preise, Kontaktwege, Namen und Terminknöpfe klappen nie ein.
- Belege am Handy: die Zahl groß links (`.usp dt b`), ohne Zahl das violette Quadrat. Ab 40rem steht die Zahl im Satz.
- Preise am Handy: Name und Festpreis in der ersten Zeile, Tage und Preis pro Person in der zweiten; unter 360 px steht der Preis pro Person in einer dritten. Tage als Quadrate (`data-tage`), der Transfertag bei 2 + 1 im Umriss. Bündel als verbundene Stationen (`.kette`), ab 40rem als Satz.
- Verbund am Handy ab 360 px (`.verbund`): Mutter und Tochter als zwei Felder, verbunden durch Linie und Quadrat.
- Fokusfelder am Handy (`.panel--fokus`, bis 40rem): drei kurze Reiter in einer Zeile (`.seg__rest` bleibt für Vorleseprogramme), voller Name als Überschrift, vier Themen mit Quadrat, „Inhalte im Detail“ klappt auf, darunter Partner und Termin.
- Blickführung, in jeder Breite und auf jeder Seite: Jeder Abschnitt beginnt gleich: Trenner mit Quadrat, große Überschrift, eine violette Leitzeile (`.leit`), die sagt, wozu der Abschnitt da ist oder was zu tun ist. Höchstens ein Satz. Ausnahmen: der erste Abschnitt nach dem Einstieg (dessen Trenner steht direkt darüber), die Stationen-Linie auf /fokusfelder und der Schluss, dessen Überschrift schon die Aussage ist. Das Terminfeld am Ende ist violett. Am Handy (bis 40rem) zusätzlich: Violett bleibt an Punkten, Ziffern und Linien. Klappzeichen ohne Kasten, Nebenwege im Einstieg als Textlink. Nach dem Einstieg zeigt die Kopfzeile Seite und Abschnitt (`data-label`), den Knopf `.mast__cta` statt der Sprachwahl (die steht im offenen Menü) und den Fortschritt als Linie; steht ein großer Knopf im Bild, wird der kleine zum Umriss. Reihenfolge am Ende der Startseite: KI-Check, Ablauf, Termin.
- Formate am Handy (`.panel--drei`, bis 40rem): fünf kurze Reiter, ab 360 px in einer Zeile; Problem, Name, Ergebnis mit Quadraten; „Ablauf und Zielgruppe“ klappt auf (Ablauf, Beispielaufbau, Für wen); Vor Ort, Festpreis, Einstieg und Terminknopf stehen offen. Preisliste: Tage und Preis pro Person gedämpft. Eigenes Programm: vier Schritte als Raster, die Fragen klappen auf.
- Leitsatz der Fokusfelder (`.linie`, alle Breiten): Strategie, Führung und Zahlen als drei Quadrate auf einer Linie, darunter der Satz.
- Personen am Handy ab 360 px (Kontakt, Fokusfelder): Porträt links, Name und Terminknopf rechts daneben.
- Nur am Handy sichtbar (`.nur-handy`): das Problem über dem Formatnamen und die Zwischenknöpfe. Nur dort ausgeblendet (`.nicht-handy`): die Übersicht auf /innolab, deren Angaben in Reitern und Preisen stehen.
- Fuß am Handy: auf den sechs Hauptseiten ohne E-Mail und Telefon, weil beides direkt darüber steht (`KONTAKT_DARUEBER` in build.py). Läuft der KI-Check, erscheinen sie wieder.
- Nur belegte Angaben. Preise nur auf `/innolab`.
- Quellen sind `tools/` und `assets/`. Die erzeugten HTML-Dateien und `lab.build.css` werden nie von Hand geändert.

## Befund vor der Aufwertung

Das System ist in sich stimmig: Alle Farben laufen über Tokens (`audit.py` erzwingt das), Abstände fast immer, es gibt zwei Schriftgewichte
für Überschriften und eines für Text, alle Ecken sind eckig. Die Schwäche liegt nicht im System, sondern in der
Inszenierung: Abschnitte haben fast dasselbe Gewicht, die Schriftstufen zwischen 1 rem und 1.5625 rem tragen fast
alles, und Bewegung fehlt. Die Aufwertung nutzt deshalb vorhandene Tokens stärker (Display-Stufen, `--dur-long`,
`--section-gap-l`) und führt keine neuen Farben, Schriften oder Radien ein.
