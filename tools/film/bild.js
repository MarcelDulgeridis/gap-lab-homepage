// Standbilder zu Filmzeiten: node bild.js "<t1,t2,...>" [massstab=1] [ordner=bilder]   (node bild.js info zeigt Dauer und Bildzahl)
const { chromium } = require('playwright'); const fs = require('fs'); const [liste, ms = '1', ordner = 'bilder'] = process.argv.slice(2);
const URL = process.env.FILM_URL || 'http://localhost:8963/film.html';
(async () => { const b = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-unsafe-swiftshader'] });
  const p = await (await b.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: +ms })).newPage();
  p.on('pageerror', (e) => console.log('FEHLER', e.message.slice(0, 300)));
  await p.goto(URL, { waitUntil: 'load' }); await p.waitForFunction(() => window.Film, null, { timeout: 30000 }); await p.evaluate(() => window.Film.bereit);
  if (liste === 'info') { console.log(JSON.stringify(await p.evaluate(() => ({ dauer: Film.dauer, bilder: Film.bilder, schnitte: Film.schnitte })))); await b.close(); return; }
  fs.mkdirSync(ordner, { recursive: true });
  for (const t of liste.split(',').map(Number)) { await p.evaluate((t) => window.Film.zeige(t), t); await p.screenshot({ path: `${ordner}/t-${t.toFixed(2).padStart(5, '0')}.png` }); }
  await b.close(); })();
