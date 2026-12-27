// Nimmt den Film Bild für Bild auf: node dreh.js <ordner> <massstab> <teil> <teile> [von=0] [bis=alle] [art=png|jpg]
// Jedes Bild hängt nur von seiner Zeit ab (Film.zeige(t)). Deshalb teilen sich mehrere Prozesse die Bilder: n % teile === teil.
// Braucht Playwright mit Chromium (NODE_PATH=$(npm root -g)) und die Filmseite unter FILM_URL.
const { chromium } = require('playwright'); const fs = require('fs');
const [ordner, ms = '1', teil = '0', teile = '1', von = '0', bis = '', art = 'png'] = process.argv.slice(2);
const URL = process.env.FILM_URL || 'http://localhost:8963/film.html';
(async () => { fs.mkdirSync(ordner, { recursive: true });
  const b = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-unsafe-swiftshader'] });
  const p = await (await b.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: +ms })).newPage();
  const fehler = []; p.on('pageerror', (e) => fehler.push(e.message.slice(0, 200))); p.on('console', (m) => { if (m.type() === 'error') fehler.push(m.text().slice(0, 200)); });
  await p.goto(URL, { waitUntil: 'load' }); await p.waitForFunction(() => window.Film, null, { timeout: 30000 }); await p.evaluate(() => window.Film.bereit);
  const { bilder, fps } = await p.evaluate(() => ({ bilder: Film.bilder, fps: Film.fps })); const ende = bis ? Math.min(+bis, bilder) : bilder;
  let neu = 0; const t0 = Date.now();
  for (let n = +von; n < ende; n++) { if (n % +teile !== +teil) continue;
    const datei = `${ordner}/${String(n).padStart(5, '0')}.${art}`; if (fs.existsSync(datei) && fs.statSync(datei).size > 0) continue;   // vorhandene Bilder bleiben: zum Neurendern löschen
    await p.evaluate((t) => window.Film.zeige(t), n / fps);
    await p.screenshot(art === 'jpg' ? { path: datei + '.tmp', type: 'jpeg', quality: 88 } : { path: datei + '.tmp', type: 'png' }); fs.renameSync(datei + '.tmp', datei); neu++;
    if (fehler.length) { console.log('FEHLER bei Bild', n, fehler.join(' | ')); process.exit(1); } }
  console.log(`Teil ${teil}/${teile}: ${neu} Bilder in ${((Date.now() - t0) / 1000).toFixed(0)} s`); await b.close(); })();
