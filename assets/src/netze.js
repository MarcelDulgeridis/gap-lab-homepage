/* Die fünf Würfelnetze und ihre Faltung. Reine Rechnung ohne Abhängigkeiten, damit Bühne und Test dieselbe benutzen.
   Ein Netz liegt in der Ebene y = 0. Spalten laufen nach +x, Reihen nach -z (auf die Rückwand zu).
   Ursprung: Mitte der Netzbreite, auf der Linie zwischen Reihe 1 und Reihe 2 (im Raum: die Kante Boden/Rückwand). */
import DATEN from "./netze.json" with { type: "json" };

export const FORMATE = Object.keys(DATEN).filter((k) => k[0] !== "_");
const RECHTS = Math.PI / 2;

const mal = (a, b) => {
  const o = new Array(16);
  for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++)
    o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3];
  return o;
};
const schub = (x, y, z) => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1];
const drehX = (w) => { const c = Math.cos(w), s = Math.sin(w); return [1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, 0, 0, 0, 1]; };
const drehZ = (w) => { const c = Math.cos(w), s = Math.sin(w); return [c, s, 0, 0, -s, c, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]; };
export const EINS = schub(0, 0, 0);
export const punkt = (m, p) => [m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12], m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13], m[2] * p[0] + m[6] * p[1] + m[10] * p[2] + m[14]];
export const richtung = (m, p) => [m[0] * p[0] + m[4] * p[1] + m[8] * p[2], m[1] * p[0] + m[5] * p[1] + m[9] * p[2], m[2] * p[0] + m[6] * p[1] + m[10] * p[2]];

/* Baut aus den sechs Feldern den Scharnierbaum: Jedes Feld hängt an genau einer Kante seines Elternfelds. */
export function netz(id) {
  const d = DATEN[id];
  const zellen = d.zellen.map(([c, r]) => ({ c, r }));
  const cs = zellen.map((z) => z.c);
  const mitteX = (Math.min(...cs) + Math.max(...cs)) / 2;
  zellen.forEach((z, i) => { z.nr = i + 1; z.x = z.c - mitteX; z.z = 1.5 - z.r; z.eltern = -1; z.tiefe = 0; });
  const wurzel = zellen.findIndex((z) => z.c === d.wurzel[0] && z.r === d.wurzel[1]);
  const offen = [wurzel], gesehen = new Set([wurzel]);
  while (offen.length) {
    const i = offen.shift(), a = zellen[i];
    zellen.forEach((b, k) => {
      if (gesehen.has(k) || Math.abs(a.c - b.c) + Math.abs(a.r - b.r) !== 1) return;
      gesehen.add(k); offen.push(k);
      b.eltern = i; b.tiefe = a.tiefe + 1;
      // Scharnier: Achse, Vorzeichen (Talfalte, die freie Kante hebt sich) und ein Punkt auf der Kante
      if (b.c !== a.c) { b.achse = "z"; b.sinn = b.c > a.c ? 1 : -1; b.kante = [(a.x + b.x) / 2, 0, a.z]; }
      else { b.achse = "x"; b.sinn = b.r > a.r ? 1 : -1; b.kante = [a.x, 0, (a.z + b.z) / 2]; }
      // Im Raum falten nur die Kanten Boden/Wand (Reihe 1|2) und Wand/Decke (Reihe 2|3)
      b.raum = b.c === a.c && Math.min(a.r, b.r) >= 1 ? Math.min(a.r, b.r) : 0;
    });
  }
  if (gesehen.size !== 6) throw new Error("Netz " + id + " hängt nicht zusammen");
  return { id, name: d.name, grund: d.grund, zellen, wurzel, stufen: Math.max(...zellen.map((z) => z.tiefe)) };
}

/* Faltet das Netz: winkel[i] ist der Winkel am Scharnier des Felds i (0 = flach, 90 Grad = gefaltet).
   Liefert je Feld eine 4x4-Matrix (spaltenweise), die das flach liegende Feld an seinen Ort bringt. */
export function falte(n, winkel) {
  const m = new Array(6);
  const baue = (i) => {
    if (m[i]) return m[i];
    const z = n.zellen[i];
    if (z.eltern < 0) return (m[i] = EINS);
    const [kx, ky, kz] = z.kante, w = winkel[i] * z.sinn;
    const dreh = z.achse === "z" ? drehZ(w) : drehX(w);
    return (m[i] = mal(baue(z.eltern), mal(schub(kx, ky, kz), mal(dreh, schub(-kx, -ky, -kz)))));
  };
  for (let i = 0; i < 6; i++) baue(i);
  return m;
}

const weich = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * t * (t * (6 * t - 15) + 10));

/* Würfel: f = 1 geschlossen, f = 0 flach. Geschlossen wird Stufe für Stufe von innen nach außen,
   geöffnet also zuerst die äußersten Flächen. ueber: wie weit sich zwei Stufen überlappen (0 bis 1). */
export function winkelWuerfel(n, f, ueber = 0.25) {
  const L = n.stufen, breite = 1 / (L - ueber * (L - 1));
  return n.zellen.map((z) => (z.eltern < 0 ? 0 : RECHTS * weich((f - (z.tiefe - 1) * breite * (1 - ueber)) / breite)));
}

/* Raum: g = 0 flach, g = 1 aufgestellt. Erst hebt sich die Wand (Reihe 2), dann klappt die Lichtdecke (Reihe 3). */
export function winkelRaum(n, g) {
  return n.zellen.map((z) => (z.raum === 1 ? RECHTS * weich(g / 0.62) : z.raum === 2 ? RECHTS * weich((g - 0.45) / 0.55) : 0));
}

/* Die vier Ecken eines Felds nach dem Falten (für Test und Kanten). */
export function ecken(n, matrizen, i) {
  const z = n.zellen[i];
  return [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]].map(([dx, dz]) => punkt(matrizen[i], [z.x + dx, 0, z.z + dz]));
}
