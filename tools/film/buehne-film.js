/* FILMFASSUNG der Bühne (Imagefilm): wie assets/src/buehne.js, dazu frei führbare Kamera, Bildversatz und fester Formatwechsel.
   Die Bühne der Startseite: ein Raum, eine Kamera, eine Woche.
   Quelle. Ausgeliefert wird assets/buehne.build.js (node tools/buehne/build.mjs), geladen von assets/lab.js.
   Regeln: Farben nur aus den Tokens (tokens.css), Texte nur aus dem HTML, Werte nur über element.style,
   gezeichnet wird nur, wenn sich etwas ändert. Kein Inhalt lebt nur hier: Alles steht auch als Text auf der Seite. */
import {
  WebGLRenderer, Scene, PerspectiveCamera, Color, Group, Mesh, BoxGeometry, PlaneGeometry, CylinderGeometry,
  MeshStandardMaterial, MeshBasicMaterial, LineSegments, EdgesGeometry, LineBasicMaterial,
  DirectionalLight, HemisphereLight, SpotLight, PointLight, Matrix4, Vector3, CanvasTexture,
  SRGBColorSpace, PCFShadowMap, NoToneMapping,
} from "three";
import { FORMATE, netz, falte, winkelWuerfel, winkelRaum } from "../../assets/src/netze.js";
import { WebGLRenderTarget, HalfFloatType, Vector2 } from "three";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";

/* ---------- Maße in Metern ---------- */
const A = 0.4;                       // Kante des Würfels
const S = 2.4;                       // ein Feld im Raummaßstab
const ZW = -1.6;                     // Wandlinie des Labs
const ZR = ZW - 2 * S - 0.12;        // Rückwand Ihres Raums: Dahinter passt das flache Netz ganz auf den Boden
const TL = 2.1, TD = 1.0, TH = 0.74, TT = 0.056;   // Tischhälfte: Länge, Tiefe, Höhe, Plattenstärke
const LUECKE = 0.64;                 // Lücke zwischen den Tischhälften
const YC = TH - TT / 2;              // Mitte der Platte: von vorn die Linie der beiden Balken
const BREITE = 2 * TL + LUECKE;      // von vorn: Balken, Lücke, Balken
const D = 0.022;                     // Plattenstärke der Würfelflächen (in Feldern)
const GRAD = Math.PI / 180;

const lerp = (a, b, t) => a + (b - a) * t;
const klemm = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);
const st = (a, b, x) => { const t = klemm((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const bogen = (a, b, c, d, x) => st(a, b, x) * (1 - st(c, d, x));

/* ---------- Die drei Looks und der Rohbau ---------- */
const LOOKS = {
  roh: { tag: "paper2", boden: "paper3", wand: "paper2", tisch: "paper", moebel: "rule", lab: "accent", folie: "paper", modell: "ink", sonne: 2.0, himmel: 1.05, tief: 1, kanten: 0, glut: 0 },
  a: { tag: "paper", boden: "paper2", wand: "paper", tisch: "paper3", moebel: "soft", lab: "accent", folie: "paper3", modell: "deep", sonne: 2.55, himmel: 0.55, tief: 0.5, kanten: 0, glut: 0 },
  b: { tag: "paper3", boden: "paper3", wand: "paper3", tisch: "paper3", moebel: "paper3", lab: "accent", folie: "paper", modell: "paper3", sonne: 0.75, himmel: 2.3, tief: 1.2, kanten: 1, glut: 0 },
  c: { tag: "night", boden: "night2", wand: "night", tisch: "night2", moebel: "night2", lab: "accent", folie: "night2", modell: "accNight", sonne: 0.22, himmel: 0.07, tief: 1, kanten: 0, glut: 1 },
};
const TOKEN = { paper: "--color-paper", paper2: "--color-paper-2", paper3: "--color-paper-3", ink: "--color-ink", muted: "--color-muted", rule: "--color-rule", accent: "--color-accent", soft: "--color-accent-soft", deep: "--color-accent-deep", night: "--color-night", night2: "--color-night-2", onNight: "--color-on-night", accNight: "--color-accent-fill-night" };

/* Kamera: [Takt, Ziel x y z, Seitenwinkel, Höhenwinkel, Abstand, Bildwinkel]. Zwischen zwei Marken wird weich gefahren. */
const FAHRT = [
  [0.0, 0, YC, 0, 0, 0, 20, 14],
  [0.06, 0, YC, 0, 0, 0, 20, 14],
  [0.9, 0, 0.8, 0, 32, 16, 11.5, 26],
  [1.5, 0, 1.15, 0.1, 22, 11, 6.4, 24],
  [2.3, 0, 0.35, 1.5, 26, 30, 7.2, 26],
  [2.92, 0, 1.0, -0.2, 30, 21, 14.5, 28],
  [3.5, 0, 1.3, -1.1, 12, 9, 10, 26],
  [4.5, 0, 1.0, 0, -52, 18, 13, 28],
  [5.5, 0, 0.95, 0, -20, 20, 7.4, 24],
  [6.5, 0, 0.76, 0, -10, 38, 6.8, 24],
  [7.5, 0, 1.0, 0, 0, 6, 8.5, 24],
  [8.5, 0, 0, ZW, 0, 86, 27, 28],
  [9.5, 0, 0.95, -0.4, 0, 9, 9.6, 24],
  [10.5, 0, 1.15, 0, 0, 7, 8.6, 24],
  [11.5, 0, 0.9, 0, 26, 14, 12, 28],
  [12.5, 0, 1.0, 0, 34, 20, 14.5, 28],
  [13.5, 0, 0.45, 0.6, 0, 0, 10, 20],
  [14.0, 0, 0.45, 0.6, 0, 0, 10, 20],
];
const WEIT = [0, 1.0, -0.2, 30, 21, 14.5, 28];   // Standort bei angehaltener Bewegung

function starte(wurzel) {
  const bild = wurzel.querySelector(".woche__bild"), canvas = bild.querySelector("canvas");
  const takte = [...wurzel.querySelectorAll("[data-takt]")].map((el) => ({ el, t: +el.dataset.takt, spanne: +(el.dataset.spanne || 1) }));
  const html = document.documentElement;
  const suche = new URLSearchParams(location.search);

  /* ---------- Farben aus den Tokens ---------- */
  const F = {};
  (() => {
    const cs = getComputedStyle(html), c = document.createElement("canvas"); c.width = c.height = 1;
    const x = c.getContext("2d", { willReadFrequently: true });
    for (const k in TOKEN) {
      x.clearRect(0, 0, 1, 1); x.fillStyle = cs.getPropertyValue(TOKEN[k]).trim(); x.fillRect(0, 0, 1, 1);
      const d = x.getImageData(0, 0, 1, 1).data; F[k] = new Color().setRGB(d[0] / 255, d[1] / 255, d[2] / 255, SRGBColorSpace);
    }
  })();
  const SCHWARZ = new Color(0, 0, 0);

  /* ---------- Zustand ---------- */
  const Z = {
    T: 0, zielT: 0, look: LOOKS[suche.get("look")] ? suche.get("look") : "roh",
    von: netz("sprint"), zu: netz("sprint"), mix: 1, mixStart: 0,
    oeffnung: null, oeffnungBei: 0, platz: -1, ruhe: false, fest: false, uhr: null, w: 1, h: 1,
  };
  const jetzt = () => (Z.uhr === null ? performance.now() : Z.uhr);

  const renderer = new WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
  renderer.outputColorSpace = SRGBColorSpace; renderer.toneMapping = NoToneMapping;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = PCFShadowMap;
  const szene = new Scene(); szene.background = new Color();
  const kamera = new PerspectiveCamera(26, 1, 0.1, 140);
  const satz = new EffectComposer(renderer, new WebGLRenderTarget(4, 4, { type: HalfFloatType, samples: 4 }));
  const leuchten = new UnrealBloomPass(new Vector2(4, 4), 0.5, 0.6, 0.2);
  satz.addPass(new RenderPass(szene, kamera)); satz.addPass(leuchten); satz.addPass(new OutputPass());

  /* ---------- Material je Rolle ---------- */
  const neu = () => new MeshStandardMaterial({ roughness: 1, metalness: 0 });
  const M = { boden: neu(), wand: neu(), tisch: neu(), platte: neu(), moebel: neu(), folie: neu(), modell: neu(), raster: neu(), gelenk: neu() };
  const labM = [0, 1, 2, 3, 4, 5].map(neu);
  const strich = new LineBasicMaterial(), strichHell = new LineBasicMaterial();
  const kanten = [];
  const koerper = (geo, mat, schatten = true, hell = false) => {
    const m = new Mesh(geo, mat); m.castShadow = schatten; m.receiveShadow = true;
    const k = new LineSegments(new EdgesGeometry(geo), hell ? strichHell : strich); k.visible = false; m.add(k); kanten.push(k);
    return m;
  };
  const kasten = (b, h, t, mat, schatten, hell) => koerper(new BoxGeometry(b, h, t), mat, schatten, hell);

  /* ---------- Ihr Raum: Boden, Wand, Tisch, Plätze, Folie ---------- */
  const boden = new Mesh(new PlaneGeometry(80, 44), M.boden); boden.rotation.x = -Math.PI / 2; boden.position.set(0, 0, ZR + 22); boden.receiveShadow = true;
  const wand = new Mesh(new PlaneGeometry(80, 14), M.wand); wand.position.set(0, 7, ZR); wand.receiveShadow = true;
  szene.add(boden, wand);

  const tisch = new Group(); szene.add(tisch);
  const haelften = [-1, 1].map((seite) => {
    const g = new Group();
    const platte = kasten(TL, TT, TD, M.platte); platte.position.y = YC;
    const fuss = kasten(0.9, TH - TT, 0.56, M.tisch); fuss.position.y = (TH - TT) / 2;
    g.add(platte, fuss); g.userData.seite = seite; tisch.add(g); return g;
  });
  const plaetze = [-1.55, 0, 1.55].map((x) => { const p = kasten(0.42, 0.46, 0.42, M.moebel); p.position.set(x, 0.23, -0.98); tisch.add(p); return p; });

  const folie = new Group(); szene.add(folie);
  const kacheln = [];
  for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) {
    const k = kasten(0.585, 0.425, 0.02, M.folie, false);
    k.userData = { x: (c - 1.5) * 0.6, y: 1.75 + (1 - r) * 0.44, c, r };
    folie.add(k); kacheln.push(k);
  }

  /* Film: ein Wort auf der Folie */
  const wortC = document.createElement("canvas"); wortC.width = 1200; wortC.height = 660;
  const wort = new Mesh(new PlaneGeometry(2.4, 1.32), new MeshBasicMaterial({ map: new CanvasTexture(wortC), transparent: true, depthWrite: false }));
  wort.material.map.colorSpace = SRGBColorSpace; wort.renderOrder = 3; szene.add(wort);
  let wortJetzt = null;
  if (document.fonts && document.fonts.load) document.fonts.load("500 176px Outfit").then(() => { wortJetzt = null; }, () => {});
  const maleWort = (text) => {
    if (text === wortJetzt) return; wortJetzt = text;
    const x = wortC.getContext("2d"); x.clearRect(0, 0, 1200, 660);
    x.fillStyle = "#" + F.night.getHexString(SRGBColorSpace); x.font = "500 176px Outfit, sans-serif"; x.textAlign = "center"; x.textBaseline = "middle";
    if ("letterSpacing" in x) x.letterSpacing = "-5px";
    x.fillText(text, 600, 338); wort.material.map.needsUpdate = true;
  };

  /* ---------- Der Würfel: sechs Flächen an Scharnieren ---------- */
  const traeger = new Group(), netzG = new Group(); traeger.add(netzG); szene.add(traeger);
  const zahlen = [];
  const flaechen = [0, 1, 2, 3, 4, 5].map((i) => {
    const f = kasten(0.985, D, 0.985, labM[i], true, true); f.matrixAutoUpdate = false;
    const c = document.createElement("canvas"); c.width = c.height = 128;
    const z = new Mesh(new PlaneGeometry(0.24, 0.24), new MeshBasicMaterial({ map: new CanvasTexture(c), transparent: true, depthWrite: false }));
    z.rotation.x = -Math.PI / 2; z.position.set(-0.32, D / 2 + 0.002, 0.32); z.userData.c = c; f.add(z); zahlen.push(z);
    netzG.add(f); return f;
  });
  const gelenke = [0, 1, 2, 3, 4].map(() => { const g = new Mesh(new CylinderGeometry(0.02, 0.02, 0.62, 10), M.gelenk); g.matrixAutoUpdate = false; g.visible = false; netzG.add(g); return g; });
  const maleZahlen = () => zahlen.forEach((z, i) => {
    const c = z.userData.c, x = c.getContext("2d"); x.clearRect(0, 0, 128, 128);
    x.fillStyle = "#" + F.paper.getHexString(SRGBColorSpace); x.font = "500 92px Outfit, sans-serif"; x.textAlign = "center"; x.textBaseline = "middle";
    x.fillText(String(i + 1), 64, 70); z.material.map.colorSpace = SRGBColorSpace; z.material.map.needsUpdate = true;
  });
  maleZahlen();
  if (document.fonts && document.fonts.load) document.fonts.load("500 92px Outfit").then(() => { maleZahlen(); fordere(); }, () => {});

  /* ---------- Was im Lab entsteht (Rohbau: einfache Körper) ---------- */
  const modell = new Group(); szene.add(modell);
  const teile = [[0.5, 0.18, -0.3], [0.3, 0.3, 0.1], [0.2, 0.44, 0.35]].map(([b, h, x], i) => {
    const t = kasten(b, h, 0.3, M.modell); t.userData = { x, h, feld: [[-0.54, -0.31], [0, 0.31], [0.54, -0.31]][i] }; modell.add(t); return t;
  });
  const raster = new Group(); szene.add(raster);
  for (let r = -1; r <= 1; r++) for (let c = -1; c <= 1; c++) { const k = kasten(0.5, 0.012, 0.28, M.raster, false); k.position.set(c * 0.54, 0, r * 0.31); raster.add(k); }
  const kiwand = new Group(); szene.add(kiwand);
  const mauer = kasten(0.07, 1.25, TD, M.tisch); mauer.position.y = 0.625;
  const saeuleF = kasten(0.5, 0.82 * 1.3, 0.5, M.modell); saeuleF.position.set(-0.95, 0.82 * 0.65, 0);
  const saeuleT = kasten(0.5, 0.41 * 1.3, 0.5, M.modell); saeuleT.position.set(0.95, 0.41 * 0.65, 0);
  kiwand.add(mauer, saeuleF, saeuleT);
  const ergebnis = new Group(); szene.add(ergebnis);
  const blatt = kasten(0.92, 0.02, 0.62, M.raster); ergebnis.add(blatt);
  for (let i = -1; i <= 1; i++) { const k = kasten(0.24, 0.03, 0.46, M.modell, false); k.position.set(i * 0.29, 0.02, 0); ergebnis.add(k); }

  /* ---------- Licht ---------- */
  const sonne = new DirectionalLight(0xffffff, 1); sonne.castShadow = true;
  sonne.shadow.mapSize.set(2048, 2048); sonne.shadow.bias = -0.0002; sonne.shadow.normalBias = 0.05; sonne.shadow.radius = 2.5;
  Object.assign(sonne.shadow.camera, { left: -11, right: 11, top: 11, bottom: -11, near: 1, far: 70 });
  const himmel = new HemisphereLight(0xffffff, 0xffffff, 1);
  const spot = new SpotLight(0xffffff, 0, 16, 0.34, 0.7, 1.4); spot.castShadow = true; spot.shadow.mapSize.set(1024, 1024); spot.shadow.bias = -0.0006;
  const labLicht = new PointLight(0xffffff, 0, 9, 1.6), wandLicht = new PointLight(0xffffff, 0, 11, 1.5);
  szene.add(sonne, sonne.target, himmel, spot, spot.target, labLicht, wandLicht);

  function faerbe() {
    const L = LOOKS[Z.look];
    M.boden.color.copy(F[L.boden]); M.wand.color.copy(F[L.wand]); M.tisch.color.copy(F[L.tisch]); M.platte.color.copy(F[L.tisch]);
    M.moebel.color.copy(F[L.moebel]); M.folie.color.copy(F[L.folie]); M.modell.color.copy(F[L.modell]); M.raster.color.copy(F[Z.look === "c" ? "night" : Z.look === "b" ? "paper2" : "rule"]);
    M.gelenk.color.copy(F.night); M.platte.emissive.copy(F.onNight); M.folie.emissive.copy(F.onNight); M.modell.emissive.copy(F.accNight);
    labM.forEach((m) => { m.color.copy(F[L.lab]); m.emissive.copy(F.accNight); });
    strich.color.copy(F.ink); strichHell.color.copy(F.paper);
    labLicht.color.copy(F.accNight); wandLicht.color.copy(F.accNight);
    kanten.forEach((k) => { k.visible = !!L.kanten; }); gelenke.forEach((g) => { g.visible = !!L.kanten; });
    html.dataset.look = Z.look;
  }

  /* ---------- Vom Scrollstand zum Takt ---------- */
  function liesTakt() {
    const r0 = bild.getBoundingClientRect(), oben = r0.height < window.innerHeight * 0.7;
    // Lesezeile: Mitte der Bühne, oder (schmale Bildschirme) Mitte des Textbereichs unter der Bühne
    const mitte = oben ? (r0.bottom + window.innerHeight) / 2 : r0.top + r0.height * 0.5, anfang = oben ? r0.bottom : r0.top;
    let T = 0;
    for (let i = 0; i < takte.length; i++) {
      const k = takte[i], r = k.el.getBoundingClientRect();
      if (i > 0 && r.top > mitte) break;
      const lokal = i === 0 ? (anfang - r.top) / Math.max(1, r.height - (mitte - anfang)) : (mitte - r.top) / Math.max(1, r.height);
      T = k.t + k.spanne * klemm(lokal);
    }
    return T;
  }

  /* ---------- Kamera ---------- */
  const marke = [0, 0, 0, 0, 0, 0, 0];
  function kameraStand(T) {
    let i = 0; while (i < FAHRT.length - 2 && FAHRT[i + 1][0] <= T) i++;
    const a = FAHRT[i], b = FAHRT[i + 1], u = st(a[0], b[0], T);
    for (let k = 0; k < 7; k++) marke[k] = lerp(a[k + 1], b[k + 1], u);
    if (Z.ruhe && T > 0.9) { const r = st(0.9, 1.2, T); for (let k = 0; k < 7; k++) marke[k] = lerp(marke[k], WEIT[k], r); }
    return marke;
  }
  const zielV = new Vector3();
  function richteKamera(T) {
    const m = Z.kam || kameraStand(T), seite = Z.w / Z.h;
    let fov = m[6], dist = m[5];
    // Schmale Bildschirme: erst den Bildwinkel öffnen, den Rest über den Abstand holen
    if (seite < 1.6) {
      const quer = Math.tan((fov * GRAD) / 2) * 1.6, noetig = 2 * Math.atan(quer / seite) / GRAD;
      const neuFov = Math.min(noetig, Math.max(fov, 46));
      dist *= Math.tan((noetig * GRAD) / 2) / Math.tan((neuFov * GRAD) / 2); fov = neuFov;
    }
    // Einstieg: Die Bühne übernimmt genau die Stelle und Größe der Lücken-Grafik aus dem HTML
    const start = 1 - st(0.06, 0.7, T);
    let vx = (Z.vx || 0) * Z.w, vy = (Z.vy || 0) * Z.h;
    if (start > 0 && Z.grafik) {
      const g = Z.grafik, halb = Math.tan((fov * GRAD) / 2) * seite;
      const dStart = (BREITE * Z.w) / (2 * halb * g.breite) + TD / 2;
      dist = lerp(dist, dStart, start); vx = lerp(vx, Z.w / 2 - g.x, start); vy = lerp(vy, Z.h / 2 - g.y, start);
    }
    const az = m[3] * GRAD, el = m[4] * GRAD;
    zielV.set(m[0], m[1], m[2]);
    kamera.position.set(m[0] + dist * Math.sin(az) * Math.cos(el), m[1] + dist * Math.sin(el), m[2] + dist * Math.cos(az) * Math.cos(el));
    kamera.fov = fov; kamera.aspect = seite; kamera.lookAt(zielV);
    kamera.setViewOffset(Z.w, Z.h, vx, vy, Z.w, Z.h);
  }

  /* ---------- Die Woche: alles, was vom Takt abhängt ---------- */
  const m4 = new Matrix4(), m4b = new Matrix4(), ecke = new Vector3();
  const B_LUECKE = [0, YC - A / 2, 0], B_OBEN = [0, TH + 0.5, 0.1], B_BODEN = [0, 0.004, 2.05], B_RAUM = [0, 0.004, ZW], B_TISCH = [0, TH + 0.004, 0], B_ENDE = [0, 0, 0.6];
  const mischeP = (a, b, t, heben = 0) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t) + Math.sin(Math.PI * t) * heben, lerp(a[2], b[2], t)];

  function zeichne() {
    const T = Z.T, L = LOOKS[Z.look];

    // Licht: Montagmorgen wird es hell, zwischen den Tagen kurz Nacht, am fünften Tag aus, vor „Ihr Raum“ Nacht
    let licht = st(0.1, 0.8, T);
    for (let n = 4; n <= 7; n++) licht *= 1 - 0.8 * (1 - st(0, 0.07, Math.abs(T - n)));
    const tag5 = bogen(7.05, 7.3, 7.82, 7.98, T);
    const amTisch = bogen(9.08, 9.35, 9.85, 10, T);
    const nacht = bogen(12.84, 12.98, 13.02, 13.2, T);
    licht *= (1 - 0.94 * tag5) * (1 - 0.5 * amTisch) * (1 - nacht);
    let stunde = 8 + T * 0.4;
    if (T >= 3 && T < 7) stunde = 8.5 + 9 * (T - Math.floor(T));
    else if (T >= 7 && T < 8) stunde = 8.5 + 3.5 * (T - 7);
    else if (T >= 8 && T < 12) stunde = 12 + (T - 8) * 1.5;
    else if (T >= 12 && T < 13) { const u = (T - 12) * 3, i = Math.min(2, Math.floor(u)), h = [8, 12, 15, 18.5]; stunde = lerp(h[i], h[i + 1], st(0.15, 0.85, u - i)); }
    else if (T >= 13) stunde = 8.5;
    const lauf = klemm((stunde - 7) / 11), sAz = lerp(-64, 64, lauf) * GRAD, sEl = (13 + 42 * Math.sin(Math.PI * klemm((stunde - 6.5) / 12))) * L.tief * GRAD;
    sonne.position.set(Math.sin(sAz) * Math.cos(sEl) * 30, Math.sin(sEl) * 30, Math.cos(sAz) * Math.cos(sEl) * 30 + 1);
    sonne.target.position.set(0, 0, 0.4);
    sonne.intensity = L.sonne * licht * (0.62 + 0.38 * Math.sin(sEl / L.tief));
    himmel.intensity = L.himmel * licht;
    szene.background.copy(F.night).lerp(F[L.tag], licht);
    const glut = L.glut ? 1 : 1 - licht;

    // Tisch: Am Ende der dritten Einstellung schließt sich die Lücke. Vor „Ihr Raum“ ist der Raum leer.
    const offen = 1 - st(2.82, 2.98, T), da = T < 13;
    const gl = Z.grafik, start = gl ? 1 - st(0.06, 0.7, T) : 0, einh = gl ? BREITE / gl.breite : 0;
    const lang = start > 0 ? lerp(TL, gl.balken * einh, start) : TL, spalt = start > 0 ? lerp(LUECKE, gl.spalt * einh, start) : LUECKE;
    const dick = start > 0 ? lerp(TT, gl.dick * einh, start) : TT, tief = gl ? lerp(0.02, TD, st(0.06, 0.3, T)) : TD;
    haelften.forEach((g) => {
      g.position.x = g.userData.seite * ((spalt / 2) * offen + lang / 2);
      // Von vorn ist die Platte ein Balken: Im Startbild ist sie nur eine Leiste an der Vorderkante, dann wächst sie in die Tiefe
      g.children[0].scale.set(lang / TL, dick / TT, tief / TD); g.children[0].position.z = (TD - tief) / 2;
    });
    plaetze.forEach((p) => { p.visible = !Z.ohnePlaetze; }); tisch.visible = da; M.platte.emissiveIntensity = glut * (L.glut ? 0.92 : 1);

    // Folie an der Wand: Tag 1 zerbricht sie, am Freitag steht eine neue
    const bruch = st(3.15, 3.8, T) * (1 - st(11.45, 11.9, T)), weg = st(3.85, 4.15, T) * (1 - st(11.45, 11.6, T));
    // Die Folie hängt an der Rückwand. Wächst das Lab, kommt sie nach vorn an die Wandlinie; am Freitag hängt sie wieder hinten.
    const vorn = T < 2 ? 0 : T < 3 ? st(0.6, 0.8, Z.oeffnung === null ? st(0.06, 0.94, T - 2) : Z.oeffnung) : T < 11 ? 1 : 1 - st(11.3, 11.5, T);
    const fz = lerp(ZR + 0.06, ZW + 0.09, vorn), fy = lerp(2.3, 1.75, vorn), fs = lerp(1.7, 1, vorn);
    folie.visible = da; M.folie.emissiveIntensity = L.glut ? 0.35 * licht + 0.25 * st(0.3, 0.9, T) : 0;
    kacheln.forEach((k) => {
      const { x, y, c, r } = k.userData, fall = bruch * bruch;
      k.position.set((x + (c - 1.5) * 0.5 * bruch) * fs, lerp(fy + (y - 1.75) * fs, 0.03 + r * 0.02, fall), fz + bruch * (0.5 + 0.22 * ((c * 3 + r * 5) % 4)));
      k.rotation.set(bruch * (1.2 + 0.3 * r), 0, bruch * (c - 1.5) * 0.5); k.scale.setScalar(Math.max(0.001, (1 - weg) * fs));
    });

    const amEnde = T > 6;
    maleWort(amEnde ? "Gelebt" : "Beschlossen");
    wort.visible = da && !!Z.wort; wort.position.set(0, fy, fz + 0.02); wort.scale.setScalar(fs);
    wort.material.opacity = amEnde ? st(11.93, 11.99, T) : st(0.35, 0.8, T) * (1 - st(2.46, 2.6, T));

    // Würfel und Netz
    const wechsel = Z.mix < 1, e = st(0.3, 0.7, Z.mix), q = !wechsel ? 1 : Z.mix < 0.3 ? 1 - Z.mix / 0.3 : Z.mix > 0.7 ? (Z.mix - 0.7) / 0.3 : 0;
    const n = Z.mix < 0.5 ? Z.von : Z.zu, wA = Z.von.zellen[Z.von.wurzel], wB = Z.zu.zellen[Z.zu.wurzel];
    const wx = lerp(wA.x, wB.x, e), wz = lerp(wA.z, wB.z, e);
    let f = 1, g = 0, s = A, P = B_LUECKE, mitte = 1, dreh = 0, sichtbar = true, auf = 0;
    if (T < 2) { P = mischeP(B_LUECKE, B_OBEN, st(1.0, 1.38, T)); dreh = st(1.05, 1.95, T) * Math.PI * 2; }
    else if (T < 3) {
      const k = Z.oeffnung === null ? st(0.06, 0.94, T - 2) : Z.oeffnung; auf = k;
      P = mischeP(B_OBEN, B_BODEN, st(0, 0.18, k), 0.25); f = 1 - st(0.2, 0.58, k);
      const w = st(0.6, 0.8, k); s = lerp(A, S, w); mitte = 1 - w; if (w > 0) P = mischeP(B_BODEN, B_RAUM, w); g = st(0.8, 1, k);
    } else if (T < 11) { f = 0; s = S; P = B_RAUM; mitte = 0; g = 1 - bogen(8.05, 8.3, 8.72, 8.97, T); auf = 1; }
    else if (T < 12) {
      const r = T - 11, w = st(0.3, 0.55, r); f = st(0.55, 0.82, r); g = 1 - st(0.05, 0.3, r);
      s = lerp(S, A, w) * (1 - st(0.86, 0.98, r)); mitte = w; P = mischeP(B_RAUM, B_TISCH, w, 0.3); sichtbar = r < 0.98; auf = 1 - r;
    } else if (T < 13) sichtbar = false;
    else { s = 0.9; P = B_ENDE; }
    if (start > 0 && gl.quadrat) {
      // Die Flächen sind Platten und stehen nach außen über: Außenmaß = Kante mal (1 + 2 D)
      const kante = (gl.quadrat * einh) / (1 + 2 * D); s = lerp(s, kante, start);
      P = [P[0], lerp(P[1], YC - kante / 2, start), lerp(P[2], TD / 2 - kante * (0.5 + D), start)];
    }
    traeger.visible = sichtbar; traeger.position.set(P[0], P[1], P[2]); traeger.rotation.y = dreh;
    netzG.scale.setScalar(Math.max(0.0001, s)); netzG.position.set(-s * wx * mitte, 0, -s * wz * mitte);

    const flach = wechsel && q === 0;
    const winkel = f > 0 ? winkelWuerfel(n, f * q + (1 - q) * 0) : winkelRaum(n, g * q);
    if (f > 0 && q < 1) for (let i = 0; i < 6; i++) winkel[i] *= 1;   // beim Formatwechsel klappt der Würfel ganz auf
    const mat = falte(n, f > 0 ? winkelWuerfel(n, f * q) : winkel);
    flaechen.forEach((fl, i) => {
      if (flach) {
        const a = Z.von.zellen[i], b = Z.zu.zellen[i];
        fl.matrix.makeTranslation(lerp(a.x, b.x, e), -D / 2 + Math.sin(Math.PI * e) * (0.1 + 0.06 * i), lerp(a.z, b.z, e));
      } else { const z = n.zellen[i]; fl.matrix.fromArray(mat[i]).multiply(m4.makeTranslation(z.x, -D / 2, z.z)); }
      const decke = n.zellen[i].r === 3 ? g * q : 0;
      labM[i].emissiveIntensity = Math.max(glut, L.glut ? 0.85 : 0, decke * 0.9);
      zahlen[i].material.opacity = Z.ohneZahlen ? 0 : L.kanten ? 1 : klemm((1 - f) * 2) * (T < 11.9 ? 1 : 0);
    });
    let gi = 0;
    if (L.kanten && !flach) n.zellen.forEach((z, i) => {
      if (z.eltern < 0) return;
      const gel = gelenke[gi++];
      gel.matrix.fromArray(mat[z.eltern]).multiply(m4.makeTranslation(z.kante[0], 0, z.kante[2])).multiply(z.achse === "z" ? m4b.makeRotationX(Math.PI / 2) : m4b.makeRotationZ(Math.PI / 2));
    });
    gelenke.forEach((x, i) => { x.visible = !!L.kanten && !flach && i < gi; });

    // Violettes Licht unter der Decke, sobald der Raum steht
    const deckenfeld = n.zellen.findIndex((z) => z.r === 3);
    labLicht.intensity = deckenfeld >= 0 && sichtbar ? g * q * (L.glut ? 9 : 4.5) * (0.35 + 0.65 * (L.glut ? 1 : licht)) : 0;
    if (deckenfeld >= 0) labLicht.position.set(n.zellen[deckenfeld].x * S, S - 0.25, ZW + S * 0.5);
    // Lichtraum: Die Flächen selbst beleuchten den Raum
    const wandfeld = n.zellen.findIndex((z) => z.r === 2);
    wandLicht.intensity = L.glut && sichtbar && T >= 2 ? (wandfeld >= 0 ? g * q * 14 : 0) + (1 - g) * (1 - f) * 5 * (s / S) : 0;
    wandLicht.position.set(wandfeld >= 0 ? n.zellen[wandfeld].x * S * g : P[0], 1.3, lerp(P[2] + 0.5, ZW + 1.3, g));

    // Tag 3 bis 5: Modell, Raster, Scheinwerfer
    const hoch = st(5.15, 5.7, T), geteilt = bogen(6.2, 6.7, 6.9, 7.1, T), seitlich = st(8.0, 8.3, T);
    modell.visible = T > 5.1 && da; modell.position.set(lerp(0, 1.25, seitlich), TH, 0);
    teile.forEach((t) => {
      const u = t.userData; t.scale.y = Math.max(0.001, hoch);
      t.position.set(lerp(u.x, u.feld[0], geteilt), (u.h * hoch) / 2 + 0.012 * geteilt, lerp(0, u.feld[1], geteilt));
    });
    M.modell.emissiveIntensity = L.glut ? 0.85 : 0;
    const feld = bogen(6.05, 6.3, 6.9, 7.1, T); raster.visible = feld > 0.001; raster.position.set(0, TH + 0.006, 0); raster.scale.set(feld, 1, feld);
    let sx = 0;
    if (amTisch > 0) { const wahl = Z.platz >= 0 ? Z.platz : Math.min(2, Math.floor(klemm((T - 9.2) / 0.6) * 3)); if (Z.lichtX !== null && Z.lichtX !== undefined) Z.sx = Z.lichtX; else Z.sx += (plaetze[wahl].position.x - Z.sx) * (Z.fest ? 1 : 0.18); sx = Z.sx; }
    spot.intensity = tag5 * 70 + amTisch * 55;
    spot.position.set(tag5 > 0 ? 0.6 : sx * 0.6, 4.6, tag5 > 0 ? 3.2 : 1.6); spot.target.position.set(tag5 > 0 ? 0 : sx, tag5 > 0 ? TH + 0.2 : 0.75, tag5 > 0 ? 0 : -0.9);

    // Zwei Seiten einer Wand
    const mauerHoch = bogen(10.08, 10.4, 10.85, 11, T);
    kiwand.visible = mauerHoch > 0.001; kiwand.position.y = TH; kiwand.scale.y = Math.max(0.001, mauerHoch);

    // Freitag: Was gebaut wurde, bleibt auf dem Tisch
    const bleibt = st(11.45, 11.85, T); ergebnis.visible = bleibt > 0.001 && da; ergebnis.position.set(-0.75, TH + 0.012, 0); ergebnis.scale.setScalar(Math.max(0.001, bleibt));

    richteKamera(T);
    if (Z.bloom) { leuchten.strength = Z.bloom[0]; leuchten.radius = Z.bloom[1]; leuchten.threshold = Z.bloom[2]; satz.render(); } else renderer.render(szene, kamera);
    meldeStand(T, auf);
  }

  /* ---------- Was die Bühne ans HTML zurückgibt: Uhr, Regler, Würfel als Knopf ---------- */
  const uhr = wurzel.querySelector(".uhr__jetzt"), zeiten = [...wurzel.querySelectorAll(".uhr__zeiten li")].map((li) => [+li.dataset.t, li.textContent]);
  const regler = wurzel.querySelector("#oeffnung"), knopf = wurzel.querySelector(".wuerfelknopf");
  let letzteZeit = null, letzteStation = null;
  function meldeStand(T, auf) {
    let text = ""; for (const [t, x] of zeiten) if (t <= T) text = x;
    if (uhr && text !== letzteZeit) { uhr.textContent = text; letzteZeit = text; }
    if (regler && Z.oeffnung === null && T >= 2 && T < 3) regler.value = String(Math.round(auf * 100));
    wurzel.classList.toggle("woche--fahrt", T > 0.05);
    const jetztNr = T >= 2.6 && T < 8.3 ? klemm((T - 3) / 5) * 0.999 : -1, merk = Z.zu.id + (jetztNr < 0 ? "" : Math.floor(jetztNr * 30));
    if (merk !== letzteStation) {
      letzteStation = merk;
      wurzel.querySelectorAll(".tage li.ist-jetzt").forEach((li) => li.classList.remove("ist-jetzt"));
      const liste = wurzel.querySelectorAll('.tage[data-fuer="' + Z.zu.id + '"] li');
      if (jetztNr >= 0 && liste.length) liste[Math.min(liste.length - 1, Math.floor(jetztNr * liste.length))].classList.add("ist-jetzt");
    }
    if (knopf) {
      const an = T > 13.3 && !Z.oben; knopf.classList.toggle("ist-wuerfel", an);   // schmale Bildschirme: Der Knopf bleibt im Text, der Würfel ist antippbar
      if (an) {
        let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
        for (const dx of [-0.45, 0.45]) for (const dy of [0, 0.9]) { ecke.set(B_ENDE[0] + dx, dy, B_ENDE[2] + 0.45).project(kamera); x0 = Math.min(x0, ecke.x); x1 = Math.max(x1, ecke.x); y0 = Math.min(y0, ecke.y); y1 = Math.max(y1, ecke.y); }
        const r = bild.getBoundingClientRect();
        knopf.style.left = r.left + ((x0 + 1) / 2) * Z.w + "px"; knopf.style.top = r.top + ((1 - y1) / 2) * Z.h + "px";
        knopf.style.width = ((x1 - x0) / 2) * Z.w + "px"; knopf.style.height = ((y1 - y0) / 2) * Z.h + "px";
      } else if (knopf.style.left) { knopf.style.left = knopf.style.top = knopf.style.width = knopf.style.height = ""; }
    }
  }

  /* ---------- Takt: gezeichnet wird nur, wenn sich etwas ändert ---------- */
  let offen = false, zuletzt = 0;
  function fordere() { if (!offen) { offen = true; requestAnimationFrame(bildlauf); } }
  function bildlauf(zeit) {
    offen = false;
    const dt = Math.min(64, zeit - zuletzt || 16); zuletzt = zeit;
    Z.zielT = liesTakt();
    const rest = Z.zielT - Z.T;
    Z.T = Z.fest || Math.abs(rest) < 0.0004 ? Z.zielT : Z.T + rest * (1 - Math.exp(-dt / 95));
    if (Z.mix < 1) Z.mix = klemm((jetzt() - Z.mixStart) / 1500);
    if (Z.oeffnung !== null && Math.abs(Z.zielT - Z.oeffnungBei) > 0.12) Z.oeffnung = null;   // Wer weiterscrollt, übergibt wieder ans Scrollen
    zeichne();
    if (Z.T !== Z.zielT || Z.mix < 1 || (Z.sx !== undefined && Math.abs(spot.target.position.x - Z.sx) > 0.002 && spot.intensity > 0)) fordere();
  }
  function groesse() {
    const r = bild.getBoundingClientRect(); Z.w = Math.max(1, Math.round(r.width)); Z.h = Math.max(1, Math.round(r.height));
    renderer.setPixelRatio(window.devicePixelRatio || 1); renderer.setSize(Z.w, Z.h, false); satz.setPixelRatio(window.devicePixelRatio || 1); satz.setSize(Z.w, Z.h);
    Z.oben = Z.h < window.innerHeight * 0.7; Z.grafik = null;
    for (const g of document.querySelectorAll(".gapline")) {
      const balken = g.querySelectorAll(".gapline__bar"); if (balken.length < 2 || !balken[0].getClientRects().length) continue;
      const a = balken[0].getBoundingClientRect(), b = balken[1].getBoundingClientRect();
      // Bezug: die Bühne selbst (Standbild) oder der erste Takt, der bei Scrollstand null genau auf der Bühne liegt
      const bezug = bild.contains(g) ? r : takte[0].el.getBoundingClientRect();
      const q = g.querySelector(".gapline__sq"), qr = q ? q.getBoundingClientRect() : null;
      Z.grafik = { breite: b.right - a.left, x: (a.left + b.right) / 2 - bezug.left, y: a.top + a.height / 2 - bezug.top,
        balken: a.width, dick: a.height, spalt: b.left - a.right, quadrat: qr ? qr.width : 0 };
    }
    fordere();
  }
  Z.sx = 0;

  function setzeFormat(id) {
    if (!FORMATE.includes(id) || id === Z.zu.id) return;
    Z.von = Z.mix < 0.5 ? Z.von : Z.zu; Z.zu = netz(id); Z.mix = 0; Z.mixStart = jetzt(); fordere();
  }
  document.addEventListener("lab:format", (e) => setzeFormat(e.detail));
  document.addEventListener("lab:oeffnung", (e) => { Z.oeffnung = klemm(e.detail); Z.oeffnungBei = Z.zielT; fordere(); });
  document.addEventListener("lab:platz", (e) => { Z.platz = e.detail; fordere(); });
  document.addEventListener("lab:ruhe", (e) => { Z.ruhe = !!e.detail; fordere(); });
  // Der Würfel ist der Knopf: Am Ende führt ein Klick auf den Würfel zum Termin (der Link im Text bleibt der Weg für Tastatur und Vorleser)
  canvas.addEventListener("click", (e) => {
    if (Z.T < 13.3 || !knopf) return;
    const r = canvas.getBoundingClientRect(); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (const dx of [-0.45, 0.45]) for (const dy of [0, 0.9]) { ecke.set(B_ENDE[0] + dx, dy, B_ENDE[2] + 0.45).project(kamera); x0 = Math.min(x0, ecke.x); x1 = Math.max(x1, ecke.x); y0 = Math.min(y0, ecke.y); y1 = Math.max(y1, ecke.y); }
    const x = ((e.clientX - r.left) / r.width) * 2 - 1, y = 1 - ((e.clientY - r.top) / r.height) * 2;
    if (x >= x0 && x <= x1 && y >= y0 && y <= y1) knopf.click();
  });
  window.addEventListener("scroll", fordere, { passive: true });
  window.addEventListener("resize", groesse);
  canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); html.classList.remove("buehne-laeuft"); });
  canvas.addEventListener("webglcontextrestored", () => { html.classList.add("buehne-laeuft"); fordere(); });

  faerbe(); groesse();
  if (html.dataset.format) { Z.von = Z.zu = netz(html.dataset.format); }
  Z.T = Z.zielT = liesTakt(); zeichne();
  html.classList.add("buehne-laeuft");
  const leiste = wurzel.querySelector(".woche__leiste"); if (leiste) leiste.hidden = false;

  /* Für Aufnahmen und Tests: festen Stand setzen und sofort zeichnen */
  window.GapBuehne = {
    takt: () => Z.T,
    stand: (T) => kameraStand(T).slice(),
    punkt: (x, y, z) => { ecke.set(x, y, z).project(kamera); return [((ecke.x + 1) / 2) * Z.w, ((1 - ecke.y) / 2) * Z.h]; },
    masse: { TL, TD, TH, TT, LUECKE, YC, A, S, ZW, ZR },
    bild(opt = {}) {
      if (opt.look && LOOKS[opt.look]) { Z.look = opt.look; faerbe(); }
      if (opt.uhr !== undefined) Z.uhr = opt.uhr;
      Z.kam = opt.kam || null; Z.ohnePlaetze = !!opt.ohnePlaetze; Z.wort = !!opt.wort; Z.bloom = opt.bloom || null; Z.lichtX = opt.lichtX === undefined ? null : opt.lichtX; Z.ohneZahlen = !!opt.ohneZahlen; Z.vx = opt.vx || 0; Z.vy = opt.vy || 0;
      if (opt.platz !== undefined) Z.platz = opt.platz;
      if (opt.zu) { Z.von = netz(opt.von || opt.zu); Z.zu = netz(opt.zu); Z.mix = opt.mix === undefined ? 1 : opt.mix; }
      if (opt.format) setzeFormat(opt.format);
      if (opt.oeffnung !== undefined) { Z.oeffnung = opt.oeffnung; Z.oeffnungBei = liesTakt(); }
      Z.fest = true; Z.T = Z.zielT = opt.T !== undefined ? opt.T : liesTakt();
      if (!opt.zu && Z.mix < 1) Z.mix = opt.mix !== undefined ? opt.mix : klemm((jetzt() - Z.mixStart) / 1500);
      zeichne(); return Z.T;
    },
    frei() { Z.fest = false; Z.uhr = null; Z.oeffnung = null; fordere(); },
    /* Scrollstand, an dem der Takt T erreicht ist */
    ort(T) {
      const r0 = bild.getBoundingClientRect(), oben = r0.height < window.innerHeight * 0.7;
      const mitte = oben ? (r0.bottom + window.innerHeight) / 2 : r0.top + r0.height * 0.5, anfang = oben ? r0.bottom : r0.top;
      let k = takte[0]; for (const x of takte) if (x.t <= T) k = x;
      const r = k.el.getBoundingClientRect(), lokal = klemm((T - k.t) / k.spanne), oberkante = r.top + window.scrollY;
      return k === takte[0] ? lokal * (r.height - (mitte - anfang)) : oberkante + lokal * r.height - mitte;
    },
  };
}

const wurzel = document.querySelector(".woche");
if (wurzel) {
  try { starte(wurzel); } catch (fehler) {
    document.documentElement.classList.remove("woche-voll", "buehne-laeuft");   // ohne WebGL 2: die stehende Fassung
    if (window.console) console.warn("Bühne nicht gestartet:", fehler && fehler.message);
  }
}
