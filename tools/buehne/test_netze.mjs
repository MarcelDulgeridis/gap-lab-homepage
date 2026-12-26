/* Prüft für alle fünf Netze: sechs Felder, zusammenhängend, alle verschieden, faltet sich zum geschlossenen Würfel,
   keine Fläche durchdringt beim Falten eine andere, und der Raum steht (Wand senkrecht, Decke waagerecht).
   Aufruf: node tools/buehne/test_netze.mjs */
import { FORMATE, netz, falte, winkelWuerfel, winkelRaum, ecken } from "../../assets/src/netze.js";

let fehler = 0;
const melde = (ok, text) => { if (!ok) { fehler++; console.log("FEHLER  " + text); } };
const rund = (v) => Math.round(v * 1e6) / 1e6;
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const kreuz = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const skalar = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

// Kanonische Form eines Sechslings unter Drehung und Spiegelung
function form(zellen) {
  const bilder = [];
  for (let s = 0; s < 8; s++) {
    const p = zellen.map(({ c, r }) => { let x = c, y = r; if (s & 4) x = -x; for (let k = 0; k < (s & 3); k++) [x, y] = [-y, x]; return [x, y]; });
    const mx = Math.min(...p.map((q) => q[0])), my = Math.min(...p.map((q) => q[1]));
    bilder.push(p.map(([x, y]) => (x - mx) + "," + (y - my)).sort().join(" "));
  }
  return bilder.sort()[0];
}

// Schneidet die Strecke a-b das Innere des Vierecks q? (mit Rand-Toleranz, damit Kanten sich berühren dürfen)
function sticht(a, b, q, tol = 0.02) {
  const n = kreuz(sub(q[1], q[0]), sub(q[3], q[0])), da = skalar(n, sub(a, q[0])), db = skalar(n, sub(b, q[0]));
  if (Math.abs(da) < 1e-6 || Math.abs(db) < 1e-6 || da * db > 0) return false;
  const t = da / (da - db); if (t < tol || t > 1 - tol) return false;
  const p = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
  const u = skalar(sub(p, q[0]), sub(q[1], q[0])), v = skalar(sub(p, q[0]), sub(q[3], q[0]));
  return u > tol && u < 1 - tol && v > tol && v < 1 - tol;
}

const formen = new Set();
for (const id of FORMATE) {
  const n = netz(id);
  melde(n.zellen.length === 6, id + ": nicht sechs Felder");
  formen.add(form(n.zellen));

  // 1. Geschlossen: 24 Ecken fallen auf genau 8 Würfelecken, sechs Flächenmitten in sechs Richtungen
  const zu = falte(n, winkelWuerfel(n, 1));
  const alle = [], mitten = [];
  for (let i = 0; i < 6; i++) { const e = ecken(n, zu, i); alle.push(...e); mitten.push([0, 1, 2].map((k) => (e[0][k] + e[2][k]) / 2)); }
  const verschieden = new Set(alle.map((p) => p.map(rund).join(",")));
  melde(verschieden.size === 8, id + ": " + verschieden.size + " statt 8 Würfelecken");
  for (let k = 0; k < 3; k++) { const w = [...new Set(alle.map((p) => rund(p[k])))].sort((a, b) => a - b); melde(w.length === 2 && rund(w[1] - w[0]) === 1, id + ": Kantenlänge auf Achse " + k); }
  const zentrum = [0, 1, 2].map((k) => mitten.reduce((s, m) => s + m[k], 0) / 6);
  const seiten = new Set(mitten.map((m) => sub(m, zentrum).map((v) => rund(v * 2)).join(",")));
  melde(seiten.size === 6, id + ": Flächen liegen übereinander (" + seiten.size + " von 6 Seiten belegt)");

  // 2. Beim Falten durchdringt keine Fläche eine andere
  let stich = 0;
  for (let s = 0; s <= 200; s++) {
    const m = falte(n, winkelWuerfel(n, s / 200)), q = n.zellen.map((_, i) => ecken(n, m, i));
    for (let i = 0; i < 6; i++) for (let j = 0; j < 6; j++) {
      if (i === j || n.zellen[i].eltern === j || n.zellen[j].eltern === i) continue;
      for (let k = 0; k < 4; k++) if (sticht(q[i][k], q[i][(k + 1) % 4], q[j])) stich++;
    }
  }
  melde(stich === 0, id + ": Flächen durchdringen sich beim Falten (" + stich + " Treffer)");

  // 3. Raum: Reihe 0 und 1 liegen, Reihe 2 steht, Reihe 3 liegt als Decke in Höhe 1
  const auf = falte(n, winkelRaum(n, 1));
  n.zellen.forEach((z, i) => {
    const ys = ecken(n, auf, i).map((p) => rund(p[1])), lo = Math.min(...ys), hi = Math.max(...ys);
    if (z.r <= 1) melde(lo === 0 && hi === 0, id + ": Bodenfeld " + z.nr + " liegt nicht");
    if (z.r === 2) melde(lo === 0 && hi === 1, id + ": Wandfeld " + z.nr + " steht nicht");
    if (z.r === 3) melde(lo === 1 && hi === 1, id + ": Deckenfeld " + z.nr + " liegt nicht in Höhe 1");
  });
  console.log((fehler ? "…  " : "OK  ") + id.padEnd(18) + n.name.padEnd(18) + "Stufen " + n.stufen + "   " + n.zellen.map((z) => z.c + "/" + z.r).join(" "));
}
melde(formen.size === FORMATE.length, "Zwei Formate teilen sich ein Netz");
console.log(fehler ? fehler + " Fehler" : "Alle " + FORMATE.length + " Netze falten sich zum geschlossenen Würfel, ohne Durchdringung, und sind paarweise verschieden.");
process.exit(fehler ? 1 : 0);
