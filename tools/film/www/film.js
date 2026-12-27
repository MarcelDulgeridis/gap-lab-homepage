/* THE GAP Lab: Imagefilm aus der Bühne der dritten Variante.
   Alles hängt nur von der Filmzeit t ab: Film.zeige(t) setzt Bühne, Kamera und Titel für genau dieses Bild.
   So lässt sich der Film Bild für Bild aufnehmen, in beliebiger Reihenfolge und auf mehreren Prozessen.
   Texte: aus der Website (Startseite, Formate, Über uns). Nichts erfunden: keine Zahlen, Kunden, Zitate oder Logos. */
(() => {
  const B = window.GapBuehne, MASS = B.masse, YC = MASS.YC, ZW = MASS.ZW, TH = MASS.TH;
  const FPS = 30, LOOK = "c", LEUCHTEN = [0.06, 0.35, 0.6];
  const klemm = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);
  const weich = (x) => { x = klemm(x); return x * x * (3 - 2 * x); };
  const aus = (x) => 1 - Math.pow(1 - klemm(x), 4);
  const lerp = (a, b, u) => a + (b - a) * u;
  const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html !== undefined) e.innerHTML = html; return e; };
  const ebene = document.getElementById("ebene"), schwarz = document.getElementById("schwarz"), schleier = document.getElementById("schleier"), marke = document.getElementById("marke");

  /* ---------- Weiche Fahrt durch Stützpunkte (monoton, ohne Überschwingen) ---------- */
  function fahrt(xs, ys) {
    const n = xs.length, h = [], d = [], m = new Array(n).fill(0);
    for (let i = 0; i < n - 1; i++) { h[i] = xs[i + 1] - xs[i]; d[i] = (ys[i + 1] - ys[i]) / h[i]; }
    for (let i = 1; i < n - 1; i++) if (d[i - 1] * d[i] > 0) m[i] = (3 * (h[i - 1] + h[i])) / ((2 * h[i] + h[i - 1]) / d[i - 1] + (h[i] + 2 * h[i - 1]) / d[i]);
    return (x) => {
      if (x <= xs[0]) return ys[0]; if (x >= xs[n - 1]) return ys[n - 1];
      let i = 0; while (x > xs[i + 1]) i++;
      const u = (x - xs[i]) / h[i], u2 = u * u, u3 = u2 * u;
      return (2 * u3 - 3 * u2 + 1) * ys[i] + (u3 - 2 * u2 + u) * h[i] * m[i] + (-2 * u3 + 3 * u2) * ys[i + 1] + (u3 - u2) * h[i] * m[i + 1];
    };
  }
  /* Eine Einstellung. Stützpunkte: [Zeit ab Beginn, Takt, Kamera oder null (= Kamera der Website bei diesem Takt), Versatz x, Schleier, Versatz y] */
  function nahme(von, dauer, punkte) {
    const ts = punkte.map((p) => von + p[0]);
    const kan = (f) => fahrt(ts, punkte.map(f));
    const kam = punkte.map((p) => p[2] || B.stand(p[1]));
    const T = kan((p) => p[1]), k = [0, 1, 2, 3, 4, 5, 6].map((i) => fahrt(ts, kam.map((c) => c[i])));
    const vx = kan((p) => p[3] || 0), sch = kan((p) => p[4] || 0), vy = kan((p) => p[5] || 0);
    return { von, bis: von + dauer, T, wert: (t) => ({ T: T(t), kam: k.map((f) => f(t)), vx: vx(t), vy: vy(t), sch: sch(t) }) };
  }

  /* ---------- Die fünf Einstellungen ---------- */
  // A: vom Zeichen in den Raum, vom Würfel ins Lab, durch die Woche (eine Fahrt ohne Schnitt)
  const A = nahme(0, 51.4, [
    [0.0, 0.03, [0, YC, 0, 0, 0, 20.8, 14], 0, 0],
    [4.4, 0.055, [0, YC, 0, 0, 0, 19.8, 14], 0, 0],
    [10.2, 0.9, [0.3, 1.1, -1.2, 18, 9, 13, 26], -0.05, 0, 0.03],
    [15.0, 1.5, [0.5, 0.66, -0.8, 15, 3, 11.8, 23], -0.1, 0, 0.03],
    [21.6, 1.97, [0.45, 0.62, -0.6, 14, 2, 10.8, 24], -0.11, 0, 0.03],
    [24.2, 2.3, [0, 0.3, 1.8, 22, 28, 5.6, 26], -0.13, 0.3],
    [26.4, 2.55, [0, 0.25, 1.4, 27, 31, 6.4, 26], -0.14, 0.5],
    [28.0, 2.69, [0, 0.6, 0.4, 29, 26, 11.6, 27], -0.21, 0.7],
    [29.8, 2.94, [0, 1.0, -0.2, 30, 21, 15.6, 28], -0.18, 0.9],
    [30.4, 3.0, [0, 1.03, -0.3, 28, 20, 15.2, 28], -0.16, 1],
    [33.0, 3.12, [0, 1.1, -0.5, 23, 16.5, 14.2, 27.3], -0.13, 1],
    [34.7, 3.5, null, -0.13, 1],
    [36.6, 4.0, null, -0.13, 1],
    [38.3, 4.5, null, -0.13, 1],
    [40.1, 5.0, null, -0.13, 1],
    [41.8, 5.5, null, -0.13, 1],
    [43.6, 6.0, null, -0.13, 1],
    [45.3, 6.5, null, -0.13, 1],
    [47.1, 7.0, null, -0.11, 1],
    [49.2, 7.5, null, -0.1, 1],
    [51.4, 7.9, [0, 1, 0, 0, 6, 8.0, 24], -0.1, 1],
  ]);
  // B: Freitag, 17 Uhr
  const Bf = nahme(A.bis, 10.4, [
    [0, 11.0, [0, 1.0, -0.3, 16, 17, 15.5, 28], -0.12, 0.9],
    [2.8, 11.5, [0, 0.95, -0.2, 22, 14.5, 12.6, 27.5], -0.12, 0.8],
    [5.4, 11.86, [0, 1.05, -0.6, 25, 13, 11.5, 27], -0.11, 0.7],
    [6.8, 11.93, [0, 1.1, -0.8, 26, 12.5, 11.2, 26.5], -0.1, 0.7],
    [8.4, 11.995, [0, 1.15, -1.0, 27, 12, 11.0, 26], -0.1, 0.7],
    [10.4, 11.999, [0, 1.17, -1.05, 28.5, 11.6, 10.7, 26], -0.1, 0.7],
  ]);
  // C: fünf Formate, fünf Netze (Blick von oben)
  const C = nahme(Bf.bis, 10.6, [
    [0, 8.5, [0, 0, ZW, -5, 86, 28.5, 28], -0.16, 0],
    [10.6, 8.5, [0, 0, ZW, 5, 86, 26.5, 28], -0.16, 0],
  ]);
  // D: am Tisch
  const D = nahme(C.bis, 9.6, [
    [0, 9.5, [0, 0.95, -0.4, 0, 8, 9.8, 24], 0, 0.9],
    [9.6, 9.5, [0, 0.95, -0.4, 0, 8, 9.2, 24], 0, 0.9],
  ]);
  // E: Schlussbild
  const E = nahme(D.bis, 8.4, [
    [0, 0.03, [0, YC, 0, 0, 0, 20.6, 14], 0, 0, 0.17],
    [8.4, 0.03, [0, YC, 0, 0, 0, 19.6, 14], 0, 0, 0.17],
  ]);
  const NAHMEN = [A, Bf, C, D, E], DAUER = E.bis;
  /* Blenden über Schwarz: [Mitte, raus, rein] */
  const BLENDEN = [[0, 0, 0.7], [Bf.von, 0.55, 0.6], [C.von, 0.28, 0.3], [D.von, 0.28, 0.3], [E.von, 0.5, 0.7]];   // Das Schlussbild bleibt bis zum letzten Bild stehen
  const dunkel = (t) => { let d = 0; for (const [m, raus, rein] of BLENDEN) { if (raus && t <= m && t > m - raus) d = Math.max(d, weich((t - (m - raus)) / raus)); if (rein && t >= m && t < m + rein) d = Math.max(d, 1 - weich((t - m) / rein)); } return d; };
  /* Zeit, zu der in der ersten Einstellung ein Takt erreicht ist */
  const zeitBei = (T) => { let a = A.von, b = A.bis; for (let i = 0; i < 40; i++) { const m = (a + b) / 2; if (A.T(m) < T) a = m; else b = m; } return (a + b) / 2; };

  /* ---------- Titel: Zeilen fahren hinter einer Kante hoch ---------- */
  const BLOECKE = [];
  function block(von, bis, zeilen, cls) {
    const b = el("p", "block" + (cls ? " " + cls : ""));
    const zs = zeilen.map(([art, text, ab]) => { const z = el("span", "z z--" + art), s = el("span", "", text); z.appendChild(s); b.appendChild(z); return { z, s, ab }; });
    ebene.appendChild(b); BLOECKE.push({ von, bis, zs, b }); return b;
  }
  function setzeZeile(s, t, von, bis) {
    const rein = aus((t - von) / 0.75), raus = weich((t - (bis - 0.32)) / 0.32);
    s.style.transform = "translateY(" + ((1 - rein) * 108 - raus * 10).toFixed(2) + "%)";
    s.style.opacity = (klemm((t - von) / 0.18) * (1 - raus)).toFixed(3);
  }
  const zeigeBloecke = (t) => BLOECKE.forEach(({ von, bis, zs, b }) => {
    const an = t >= von - 0.05 && t <= bis + 0.05; b.style.visibility = an ? "visible" : "hidden"; if (!an) return;
    zs.forEach(({ s, ab }, i) => setzeZeile(s, t, von + (ab === undefined ? i * 0.1 : ab), bis));
  });

  // A
  block(5.3, 9.9, [["t", "Montag, 8 Uhr."], ["s", "Ihr Besprechungsraum."], ["s", "An der Wand hängt der Beschluss."]]);
  block(10.4, 14.8, [["t", "Der Tisch hat"], ["t", "eine Lücke."], ["s", "In der Lücke steht ein Würfel."]]);
  block(15.2, 22.5, [["t", "Wo hakt es?"], ["p", "Ideen bleiben Folien.", 0.9], ["p", "Räume bremsen das Lernen.", 1.6], ["p", "Seminare vermitteln nur Stoff.", 2.3], ["p", "Wandel stockt im Team.", 3.0], ["p", "Innovation bleibt unbelegt.", 3.7]]);
  block(23.0, 26.5, [["t", "Der Würfel"], ["t", "geht auf."]]);
  block(26.9, 30.1, [["t", "Aus Ihrem Raum"], ["t", "wird ein Lab."]]);
  block(30.5, 33.3, [["l", "InnoLab Sprint"], ["t2", "Fünf Tage,"], ["t2", "und Sie machen mit."]]);
  const TAGE = [["Montag", "Challenge", "Fragestellung schärfen."], ["Dienstag", "Verstehen", "Persona, Kaufmotive, Point of View."], ["Mittwoch", "Ideen", "Prototyp in 3D."], ["Donnerstag", "Umsetzen", "Business Model Canvas."], ["Freitag", "Pitch", "Fünf-Minuten-Pitch"]];
  const TAG_AB = 33.6, TAG_BIS = A.bis - 0.45;
  const tagZeit = TAGE.map((_, i) => [i === 0 ? TAG_AB : zeitBei(3 + i + 0.06), i === 4 ? TAG_BIS : zeitBei(4 + i - 0.07)]);
  TAGE.forEach(([tag, was, wie], i) => block(tagZeit[i][0], tagZeit[i][1], i === 4 ? [["l", tag], ["t", was], ["s", wie], ["s", "vor Entscheidern."]] : [["l", tag], ["t", was], ["s", wie]], "block--tag"));
  const schritte = el("ol", "schritte", "<li></li><li></li><li></li><li></li><li></li>"); ebene.appendChild(schritte);

  // B
  const b0 = Bf.von;
  block(b0 + 0.35, b0 + 3.3, [["t", "Freitag, 17 Uhr."], ["s", "Das Lab ist wieder ein Würfel."]]);
  block(b0 + 3.7, b0 + 6.8, [["t2", "Was Ihr Team gebaut hat,"], ["t2", "bleibt auf dem Tisch."]]);
  block(b0 + 7.2, b0 + 10.1, [["t2", "An der Wand steht jetzt:"], ["t", "Gelebt."]]);

  // C
  const c0 = C.von;
  block(c0 + 0.3, c0 + 10.3, [["t", "Fünf Formate."], ["s", "Ein Würfel hat elf Netze."], ["s", "Fünf davon sind unsere Formate."]], "block--oben");
  const FORMATE = [["Ideen bleiben Folien.", "InnoLab Sprint", "sprint"], ["Räume bremsen das Lernen.", "InnoLab Design", "design"], ["Seminare vermitteln nur Stoff.", "Learning Design 4.0", "learning-design"], ["Wandel stockt im Team.", "Change Leadership", "change-leadership"], ["Innovation bleibt unbelegt.", "Innovation Scorecard", "scorecard"]];
  const formate = el("ol", "formate"); ebene.appendChild(formate);
  const formatLi = FORMATE.map(([lage, name]) => { const li = el("li", "", "<small>" + lage + "</small><strong>" + name + "</strong>"); formate.appendChild(li); return li; });
  const F_AB = [1.5, 3.25, 5.0, 6.75, 8.5].map((x) => c0 + x), F_ENDE = c0 + 10.3;

  // D
  const d0 = D.von;
  block(d0 + 0.3, d0 + 9.3, [["t", "Am Tisch."], ["s", "Drei Partner aus"], ["s", "Hochschule und Praxis."]]);
  const PARTNER = [["Dr.", "Oliver Meschkat", "Strategie, Vertrieb & Innovation", "portrait-oliver-meschkat.jpg", -1.55, 1.4], ["Prof. Dr.", "Constantin Schubart", "Leadership & Organisation", "portrait-constantin-schubart.webp", 0, 3.6], ["Prof. Dr.", "Marcel Dulgeridis", "Finance & Transformation", "portrait-marcel-dulgeridis.webp", 1.55, 5.8]];
  const partner = PARTNER.map(([titel, name, feld, bild]) => { const f = el("figure", "partner", '<img src="assets/img/' + bild + '" alt=""><figcaption><span>' + titel + "</span><strong>" + name + "</strong><span>" + feld.replace("&", "&amp;") + "</span></figcaption>"); ebene.appendChild(f); return f; });
  const lichtX = fahrt([0, 1.0, 3.1, 4.0, 5.3, 6.2, 9.6].map((x) => d0 + x), [-1.55, -1.55, -1.55, 0, 0, 1.55, 1.55]);

  // Lücken-Grafik am Anfang: drei Schilder, die an Balken und Würfel hängen
  const SCHILDER = [["Beschlossen", -(MASS.LUECKE / 2 + MASS.TL / 2), 1.0, ""], ["Gelebt", MASS.LUECKE / 2 + MASS.TL / 2, 1.8, ""], ["THE GAP <b>Lab</b>", 0, 2.7, " schild--lab"]].map(([text, x, ab, cls]) => { const e = el("p", "schild" + cls, text); ebene.appendChild(e); return { e, x, ab }; });

  // Schlussbild
  const e0 = E.von, ende = el("div", "ende"); ebene.appendChild(ende);
  const ENDE = [["ende__marke", "THE GAP <b>Lab</b>", 0.8], ["ende__claim", "Wir schließen die Lücke zwischen Beschluss und Alltag.", 1.5], ["ende__text", "Personalentwicklung in fünf Workshop-Formaten:", 2.2], ["ende__text ende__text--2", "vor Ort, an Ihrer echten Aufgabe, zum Festpreis.", 2.3], ["ende__netz", "www.gap-lab.de", 3.2], ["ende__ruf", "Das Erstgespräch dauert 20 bis 30 Minuten und kostet nichts.", 3.3]].map(([cls, text, ab]) => { const z = el("span", "z " + cls), s = el("span", "", text); z.appendChild(s); ende.appendChild(z); return { s, ab: e0 + ab }; });

  /* ---------- Ein Bild ---------- */
  function stand(t) { let n = NAHMEN[NAHMEN.length - 1]; for (const x of NAHMEN) if (t < x.bis) { n = x; break; } return [n, n.wert(t)]; }
  function zeige(t, ueber) {
    t = klemm(t / DAUER) * DAUER;
    const [n, w0] = stand(t), w = Object.assign(w0, ueber || {});
    const opt = { T: w.T, look: LOOK, uhr: 1e9, kam: w.kam, vx: w.vx, vy: w.vy, bloom: LEUCHTEN, ohneZahlen: true, ohnePlaetze: true, wort: true, zu: "sprint", von: "sprint", mix: 1, platz: -1 };
    if (n === C) {
      let i = 0; while (i < 4 && t >= F_AB[i + 1] - 0.95) i++;
      if (i > 0 && t < F_AB[i] + 0.15) { opt.von = FORMATE[i - 1][2]; opt.zu = FORMATE[i][2]; opt.mix = lerp(0.3, 0.7, weich((t - (F_AB[i] - 0.95)) / 1.1)); }
      else { opt.von = opt.zu = FORMATE[i][2]; }
    }
    if (n === D) opt.lichtX = lichtX(t);
    B.bild(opt);
    schwarz.style.opacity = dunkel(t).toFixed(3);
    schleier.style.opacity = w.sch.toFixed(3);
    marke.style.opacity = (weich((t - 5.0) / 0.8) * (1 - weich((t - (D.von - 0.3)) / 0.3)) * 0.92).toFixed(3);
    zeigeBloecke(t);

    // Schilder der Lücken-Grafik
    SCHILDER.forEach(({ e, x, ab }) => {
      const o = weich((t - ab) / 0.6) * (1 - weich((t - 4.3) / 0.5)); e.style.opacity = o.toFixed(3); if (o <= 0) return;
      const p = B.punkt(x, YC - MASS.TT / 2, MASS.TD / 2); e.style.left = p[0].toFixed(1) + "px"; e.style.top = (p[1] + 36 + (1 - aus((t - ab) / 0.7)) * 14).toFixed(1) + "px";
    });

    // Fünf Tage
    const sAn = weich((t - TAG_AB) / 0.5) * (1 - weich((t - (TAG_BIS - 0.3)) / 0.3)); schritte.style.opacity = sAn.toFixed(3);
    if (sAn > 0) { const tag = Math.max(0, Math.min(4, Math.floor(w.T - 3 + 0.03))); [...schritte.children].forEach((li, i) => { li.className = i < tag ? "war" : i === tag ? "ist" : ""; }); }

    // Fünf Formate
    const fAn = n === C;
    formate.style.visibility = fAn ? "visible" : "hidden";
    if (fAn) formatLi.forEach((li, i) => {
      const rein = aus((t - (c0 + 0.9 + i * 0.1)) / 0.7), raus = weich((t - (F_ENDE - 0.3)) / 0.3);
      const ab = i === 0 ? c0 + 0.9 : F_AB[i] - 0.35, bis = i === 4 ? 1e9 : F_AB[i + 1] - 0.35;
      const an = weich((t - ab) / 0.35) * (1 - weich((t - bis) / 0.35));
      li.style.opacity = (rein * (1 - raus) * lerp(0.4, 1, an)).toFixed(3);
      li.style.transform = "translateY(" + ((1 - rein) * 18).toFixed(2) + "px)";
      li.style.setProperty("--an", an.toFixed(3));
    });

    // Drei Partner: Die Karten stehen auf dem Tisch
    partner.forEach((f, i) => {
      const ab = d0 + PARTNER[i][5], rein = aus((t - ab) / 0.8), raus = weich((t - (d0 + 9.25)) / 0.3), an = n === D && t >= ab - 0.02;
      f.style.visibility = an ? "visible" : "hidden"; if (!an) return;
      const p = B.punkt(PARTNER[i][4] * 1.02, TH, 0.1);
      f.style.left = p[0].toFixed(1) + "px"; f.style.top = (p[1] - f.offsetHeight).toFixed(1) + "px";
      f.style.opacity = (klemm((t - ab) / 0.3) * (1 - raus)).toFixed(3);
      f.style.transform = "translateX(-50%) translateY(" + ((1 - rein) * -26).toFixed(2) + "px)";
    });

    // Schlussbild
    ende.style.visibility = n === E ? "visible" : "hidden";
    if (n === E) ENDE.forEach(({ s, ab }) => setzeZeile(s, t, ab, 1e9));
    return w.T;
  }

  const bereit = Promise.all([
    document.fonts.load('500 88px "Outfit"'), document.fonts.load('400 34px "Onest"'), document.fonts.ready,
    ...[...document.images].map((i) => (i.decode ? i.decode().catch(() => {}) : Promise.resolve())),
  ]).then(() => { B.bild({ T: 0.5, look: LOOK, uhr: 1e9, wort: true }); zeige(0); return true; });

  window.Film = { dauer: DAUER, fps: FPS, bilder: Math.round(DAUER * FPS), zeige, bereit, zeitBei, tagZeit, stand: (t) => stand(t)[1], schnitte: NAHMEN.map((n) => n.von) };
})();
