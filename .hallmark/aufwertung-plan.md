# Aufwertung „Die Lücke schließt sich“: Audit und Plan

Stand 26.12.2026, Branch `aufwertung-luecke`. Grundlage: Masterprompt, `design.md`, Hallmark-Audit
(`.hallmark/before.txt`, Bilder in `.hallmark/before/`), Vorher-Bilder aller Seiten in 1440 und 390 px.

## Audit: was die Seite heute schwächt

Gemessen mit `sloplint --render --before` auf 10 Seiten: 3 FAIL, 12 REFLEX, 8 WARN. Gesichert: 59 Links, 5 Felder.

| Nr. | Befund | Fundstelle |
|---|---|---|
| 1 | Der Einstieg endet bei 1440 × 900 nach rund 610 px, der erste Bildschirm ist nicht gefüllt. Die Lücken-Grafik ist ein dünner Streifen (Balken 8 px, Quadrat 24 px). | `assets/lab.css` `.hero`, `.gapline` · `tools/lab_pages.py` `home()` |
| 2 | Die Lücke kommt genau einmal vor. Darunter erinnert nichts mehr an sie. | `home()` |
| 3 | Die Tafel nennt Ergebnisse („Scorecard“, „Change-Fahrplan“), zeigt sie aber nicht. Schrift 14 bis 25 px auf 1440 px Breite, rechts bleibt Raum leer. | `tafel()`, `TAFEL` · `.tafel` |
| 4 | Themen als drei gleiche Kästen, Ablauf als vier gleiche Kästen: Baukasten-Rhythmus, jede Naht gleich. | `themen()`, `halte()` · `.themen`, `.halte` |
| 5 | Auf der Startseite steht kein Mensch. `netz()` mit Porträts existiert, wird aber nicht genutzt. | `netz()` |
| 6 | Zwischenband „Branchen.“ ohne Masse (Gate 77). | `branchen_partner()` · `.duo` |
| 7 | Abschnittsköpfe klein unter großem Hero: Tafel-Kopf 31 px unter 84 px. Auf Impressum und Datenschutz 25 px unter 52 px (Gate 78). | `.board__head h2`, `.prose h2` |
| 8 | Bewegung nur als Farbwechsel beim Überfahren (5 Übergänge, keine Animation). | `assets/lab.css` |
| 9 | Themen-Links brechen auf 320 und 375 px in zwei bis drei Zeilen (Gate 49b). | `.themen__col h3 a` |
| 10 | KI-Check: 487 px Leere zwischen Hero-Inhalt und Bildschirmrand (Gate 79). | `tools/pages_ki.py` |
| 11 | Wortdichte: Datenschutz 265 und KI-Check 264 Wörter auf einem Bildschirm, `/en/innolab` 96. Datenschutz bleibt wörtlich (Rechtstext), beim KI-Check zählt das Werkzeug zugeklappte Antworten mit. | Hinweis, kein Umbau |

Was trägt und bleibt: Tokens und Eckigkeit, zwei Schriften, der Kernsatz, die Tafel als Verzeichnis, der dunkle erste
Bildschirm, der Briefschluss im Fuß, alle Fakten, Adressen, strukturierten Daten.

## Plan je Abschnitt (Startseite)

| Abschnitt | Heute | Neu |
|---|---|---|
| Einstieg | Überschrift, Vorspann, Aktion, darunter dünne Grafik | Erster Bildschirm ist gefüllt. Die Lücken-Grafik steht groß am unteren Rand. Beim Laden laufen die Balken aufeinander zu, das Quadrat rastet ein (höchstens 1,2 s). Ohne JavaScript und bei reduzierter Bewegung steht das Endbild. |
| Branchen und Partner | zwei Listen, dünn | bleibt inhaltlich, rückt als ruhige Zeile direkt unter den Einstieg (Phase 3) |
| Tafel | Tabelle, Zeilen verlinken | Herzstück: größere Schrift über die volle Breite, jede Zeile lässt sich öffnen. Geöffnet zeigt sie die Tage als Stationen auf einer Linie und das Ergebnis als schlichtes Objekt („Beispielaufbau“). |
| Themen | drei Kästen | drei breite Zeilen, je Fokusfeld der Partner mit Porträt, Name und Link |
| Hochschule und Praxis | vier Punkte in zwei Spalten | bleibt, ruhiger Abschnitt mit größerem Satz |
| Ablauf | vier Kästen | vier Schritte auf der Lücken-Linie, bei „Transfer“ geschlossen |
| KI-Check | Ziffer 8 im Farbfeld | eine echte Aussage aus dem Check mit ihrer Skala als Vorschau, Klick führt in den Check |
| Schluss | Satz und Schaltfläche | die geschlossene Linie, ein Satz, eine Schaltfläche |

Faden: Jede Abschnittsnaht trägt die Linie mit dem violetten Quadrat. Die Öffnung wird von oben nach unten kleiner,
am Schluss ist die Linie durchgezogen.

Eigene Vorschläge zur Umsetzung (Leitidee bleibt):
- Die erste Zeile der Tafel ist beim Laden geöffnet, damit die Tafel ohne Klick zeigt, was in ihr steckt.
  Die Wortzahl gleiche ich durch Kürzungen in anderen Abschnitten aus.
- Die geöffnete Zeile ist selbst eine geschlossene Linie: von der Ausgangslage über die Tage zum Ergebnis.
- Zeilen sind natives `details`/`summary` (wie die Fragen): mit Tastatur, Handy und ohne JavaScript bedienbar.
- Die Lade-Animation läuft nur, wenn `lab.js` die Klasse `js` gesetzt hat. So steht ohne JavaScript sofort das Endbild.

## Textentwurf (gekürzt, nichts erfunden)

Wörter in `main` heute: 315 sichtbar. Ziel: höchstens 315.

| Stelle | Heute | Entwurf |
|---|---|---|
| Vorspann | Personalentwicklung in fünf Workshop-Formaten: bei Ihnen vor Ort, an Ihrer echten Aufgabe, zum Festpreis. | Personalentwicklung in fünf Workshop-Formaten: vor Ort, an Ihrer echten Aufgabe, zum Festpreis. |
| Themen, Nebensatz | Mögliche Inhalte für Ihr Format oder Ihr eigenes Programm. | entfällt, die Zeilen sprechen selbst |
| Hochschule und Praxis, Punkt 2 | Dr. Oliver Meschkat, Trainer und Berater seit 2010. | Dr. Oliver Meschkat, Trainer seit 2010. |
| Ablauf, Schritt 3 | Bei Ihnen, mit Ihren Teams und Ihrer Fragestellung. | Mit Ihren Teams an Ihrer Fragestellung. |
| KI-Feld | 8 Aussagen aus Ihrer Sicht und der vermuteten Sicht Ihres Teams | eine Aussage aus dem Check mit Skala; „8 Aussagen“ bleibt als Angabe |

Alle anderen Sätze bleiben. Der Kernsatz, die Namen der Formate, Tage und Ergebnisse bleiben wörtlich.

## Dateien

- ändern: `tools/lab_pages.py`, `assets/lab.css`, `tools/i18n/en.json`, `.vercelignore`
- nur wenn nötig: `assets/lab.js` (kein neues Verhalten geplant), `tools/build.py` (Textauszug für `llms-full.txt`)
- neu: `design.md`, diese Datei
- unverändert: `assets/tokens.css`, `vercel.json`, alle Adressen, Sprungmarken, Weiterleitungen, strukturierte Daten,
  die Logik des KI-Checks, Impressum und Datenschutz im Wortlaut
- löschen: nichts
