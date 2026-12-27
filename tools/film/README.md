# Imagefilm „THE GAP Lab“

Der Film entsteht aus der 3D-Bühne der dritten Variante („Das Lab im Würfel“): 90 Sekunden, 1920 × 1080, 30 Bilder je Sekunde.
Statt zu scrollen fährt eine geführte Kamera durch die Woche. Nichts hiervon wird ausgeliefert (`tools/` steht in `.vercelignore`).

## Rendern

```
cd tools/buehne && npm install        # esbuild und three, einmalig
bash tools/film/film.sh               # rund zehn Minuten auf vier Kernen
```

Voraussetzungen: Node mit Playwright und Chromium (`NODE_PATH=$(npm root -g)`), `ffmpeg`, Python 3 mit `numpy` (nur für die Ton-Skizze).
Ergebnis in `tools/film/abgabe/`: der Film ohne Ton und eine Fassung mit Ton-Skizze. Zum Testen nur den Anfang: `FILM_BIS=45 bash tools/film/film.sh`.

## Dateien

| Datei | Aufgabe |
| --- | --- |
| `www/film.js` | Drehbuch: fünf Einstellungen, Kamerafahrten, Titel, Blenden. `Film.zeige(t)` setzt genau das Bild zur Zeit `t`. |
| `www/film.css`, `www/film.html` | Titel, Schilder, Partnerkarten, Schlussbild. Schriften und Farben aus `assets/tokens.css`. |
| `buehne-film.js` | Filmfassung der Bühne (`assets/src/buehne.js`): frei führbare Kamera, Bildversatz, Wort auf der Wandfolie, leichtes Leuchten. |
| `build.mjs` | Bündelt die Bühne nach `www/buehne.film.js` (nicht eingecheckt). |
| `dreh.js` | Nimmt Bild für Bild auf. Jedes Bild hängt nur von seiner Zeit ab, deshalb rendern drei Prozesse nebeneinander. |
| `bild.js` | Standbilder zu einzelnen Zeiten, zum Prüfen von Ausschnitt und Titeln. |
| `ton.py` | Ton-Skizze: ruhige Fläche und leise Töne zu den Titeln, rein gerechnet. Nicht abgehört, nur gemessen (-14 LUFS). |

## Ändern

- Look: `LOOK` in `www/film.js`. `a` ist hell mit tief stehender Sonne, `b` hell mit gezeichneten Kanten, `c` der dunkle Lichtraum (Stand des Films). Die Werte stehen in `LOOKS` in `buehne-film.js`.
- Texte: die `block(...)`-Zeilen in `www/film.js`. Nur Aussagen, die auf der Website stehen.
- Kamera: die Stützpunkte je Einstellung, `[Zeit, Takt, Kamera, Versatz x, Schleier, Versatz y]`.
- Nach einer Änderung die betroffenen Bilder in `voll/` löschen; `dreh.js` rendert nur, was fehlt.

Regeln: Titel liegen nie über der weißen Tischplatte, das Wort an der Wand bleibt im Bild, Blenden gehen auf Schwarz, das Schlussbild bleibt stehen.
Porträts werden nur zugeschnitten, nicht verändert. Keine Zahlen, Kunden, Zitate oder Logos, die nicht belegt sind.
