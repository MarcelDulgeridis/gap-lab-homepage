// Layoutprüfung im Browser: jede Seite der Sitemap und die Fehlerseite in sieben Breiten.
// Geprüft wird: kein waagerechter Überlauf, keine Konsolen- oder Skriptfehler, keine fehlgeschlagenen und keine
// fremden Anfragen; bei 1440 px Zielgrößen ab 24 px (WCAG 2.5.8), bei 320 px kein abgeschnittener Text mit
// vergrößerten Textabständen (WCAG 1.4.12); am Handy (320, 375, 390 px) darf kein Text über den rechten Rand laufen
// (overflow-x: clip verbirgt das vor der Überlaufprüfung).
// Zusätzlich: bei 320 px mit doppelter Browser-Schrift (32 px) läuft kein Text über den Rand, und in niedrigen Fenstern
// (Handy quer) scrollt der Kopf mit, während er am Laptop und am Handy im Hochformat stehen bleibt.
// Aufruf: python3 tools/serve.py 8960 &   dann   node tools/tests/layout.js   (Exit-Code 1 bei Befunden)
// Braucht Playwright mit Chromium. Liegt in tools/ und wird nicht ausgeliefert (.vercelignore).
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const BASE = process.env.BASE || 'http://localhost:8960';
const BREITEN = [320, 375, 390, 768, 1024, 1440, 1920];
const sitemap = fs.readFileSync(path.join(__dirname, '..', '..', 'sitemap.xml'), 'utf8');
const SEITEN = [...sitemap.matchAll(/<loc>https:\/\/www\.gap-lab\.de([^<]*)<\/loc>/g)].map((m) => m[1] || '/').concat('/404');
const ABSTAENDE = '* { line-height: 1.5 !important; letter-spacing: 0.12em !important; word-spacing: 0.16em !important; } p { margin-bottom: 2em !important; }';

const kleineZiele = () => [...document.querySelectorAll('header a, header button, main a, main button, main summary, main [role="tab"], footer a')]
  .filter((e) => e.offsetParent && e.getAttribute('aria-hidden') !== 'true')
  .map((e) => {
    const r = e.getBoundingClientRect();
    // Links im Fließtext sind von der Mindestgröße ausgenommen
    const imText = getComputedStyle(e).display === 'inline' && !!e.closest('p, dd, li, td') && e.parentElement.textContent.trim().length > e.textContent.trim().length + 3;
    return { t: e.textContent.trim().slice(0, 26), w: Math.round(r.width), h: Math.round(r.height), imText };
  })
  .filter((o) => (o.w < 24 || o.h < 24) && !o.imText)
  .map((o) => `${o.t} ${o.w}×${o.h}`);

const abgeschnitten = () => {
  const breite = document.documentElement.clientWidth;
  return [...new Set([...document.querySelectorAll('body *')]
    .filter((e) => e.children.length === 0 && e.textContent.trim() && e.offsetParent && !e.closest('[aria-hidden="true"], .visually-hidden, [hidden]'))
    .filter((e) => e.getBoundingClientRect().right > breite + 1)
    .map((e) => e.textContent.trim().slice(0, 30)))].slice(0, 5);
};

(async () => {
  const browser = await chromium.launch();
  const befunde = [];
  for (const breite of BREITEN) {
    // bypassCSP nur, damit der Test bei 320 px die Textabstände setzen darf; die Seite selbst bleibt unberührt
    const ctx = await browser.newContext({ viewport: { width: breite, height: 900 }, isMobile: breite < 500, hasTouch: breite < 500, bypassCSP: breite === 320 });
    for (const seite of SEITEN) {
      const p = await ctx.newPage();
      const meldungen = [];
      p.on('console', (m) => { if (m.type() === 'error' && !(seite === '/404' && /404/.test(m.text()))) meldungen.push('Konsole: ' + m.text().slice(0, 100)); });
      p.on('pageerror', (e) => meldungen.push('Skriptfehler: ' + e.message.slice(0, 100)));
      p.on('requestfailed', (r) => meldungen.push('Anfrage fehlgeschlagen: ' + r.url().slice(0, 100)));
      p.on('request', (r) => { if (!r.url().startsWith(BASE) && !r.url().startsWith('data:')) meldungen.push('Fremde Anfrage: ' + r.url().slice(0, 100)); });
      await p.goto(BASE + seite, { waitUntil: 'networkidle' });
      await p.evaluate(() => document.querySelectorAll('details').forEach((d) => { d.open = true; }));
      const ueber = await p.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
      if (ueber > 0) meldungen.push(`Überlauf ${ueber} px`);
      if (breite === 1440) (await p.evaluate(kleineZiele)).forEach((z) => meldungen.push('Ziel kleiner als 24 px: ' + z));
      if (breite < 500) (await p.evaluate(abgeschnitten)).forEach((t) => meldungen.push('Text über dem rechten Rand: ' + t));
      if (breite === 320) {
        await p.addStyleTag({ content: ABSTAENDE });
        (await p.evaluate(abgeschnitten)).forEach((t) => meldungen.push('Mit Textabständen abgeschnitten: ' + t));
      }
      meldungen.forEach((m) => befunde.push(`${seite} bei ${breite} px: ${m}`));
      await p.close();
    }
    await ctx.close();
  }
  // Große Browser-Schrift: Standardschrift 32 px am kleinsten Handy
  const gross = await chromium.launch({ args: ['--blink-settings=defaultFontSize=32'] });
  const gctx = await gross.newContext({ viewport: { width: 320, height: 900 } });
  for (const seite of SEITEN) {
    const p = await gctx.newPage();
    await p.goto(BASE + seite, { waitUntil: 'load' });
    (await p.evaluate(abgeschnitten)).forEach((t) => befunde.push(`${seite} bei 320 px mit Schrift 32 px: Text über dem rechten Rand: ${t}`));
    await p.close();
  }
  await gross.close();
  // Kopf: in niedrigen Fenstern nicht feststehend, sonst feststehend
  for (const [w, h, soll] of [[667, 375, 'static'], [1280, 720, 'sticky'], [390, 844, 'sticky']]) {
    const kctx = await browser.newContext({ viewport: { width: w, height: h } });
    const p = await kctx.newPage();
    await p.goto(BASE + '/', { waitUntil: 'load' });
    const ist = await p.evaluate(() => getComputedStyle(document.querySelector('.mast')).position);
    if (ist !== soll) befunde.push(`Kopf bei ${w}×${h}: ${ist} statt ${soll}`);
    await kctx.close();
  }
  await browser.close();
  befunde.forEach((b) => console.log('BEFUND', b));
  console.log(`${SEITEN.length} Seiten in ${BREITEN.length} Breiten, ${befunde.length} Befunde`);
  process.exitCode = befunde.length ? 1 : 0;
})().catch((e) => { console.error('ABBRUCH', e.message.split('\n')[0]); process.exit(1); });
