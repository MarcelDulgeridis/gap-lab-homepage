// Funktionstest im Browser, Deutsch und Englisch: Sprachwechsel, Navigation, Handy-Menü, Tastatur, Reiter,
// Sprungadressen, Fragen, Links, KI-Check von der ersten Aussage bis zur Auswertung, ohne JavaScript, 404.
// Anfragen an die Datenbank des KI-Checks werden abgefangen: Es gehen keine echten Daten hinaus.
// Aufruf: python3 tools/serve.py 8960 &   dann   node tools/tests/funktion.js   (Exit-Code 1 bei Fehlern)
// Braucht Playwright mit Chromium. Liegt in tools/ und wird nicht ausgeliefert (.vercelignore).
const { chromium, devices } = require('playwright');
const B = process.env.BASE || 'http://localhost:8960';
const PAIRS = [['/', '/en'], ['/innolab', '/en/innolab'], ['/fokusfelder', '/en/focus-areas'], ['/ueber-uns', '/en/about-us'], ['/kontakt', '/en/contact'], ['/ki-readiness', '/en/ai-readiness'], ['/impressum', '/en/legal-notice'], ['/datenschutz', '/en/privacy']];
async function nextOrAuto(p) {
  const pos = () => p.evaluate(() => document.getElementById('viewQuestion').hidden ? 'R' : document.getElementById('qCounter').textContent);
  const c0 = await pos(); await p.waitForTimeout(650);
  if ((await pos()) === c0 && await p.isEnabled('#nextBtn')) { await p.tap('#nextBtn'); await p.waitForTimeout(150); }
}
const res = []; const ok = (c, m) => res.push((c ? 'OK     ' : 'FEHLER ') + m);
(async () => {
  const b = await chromium.launch(); const leaks = [];
  async function ctxNew(opts = {}) { const { __db, ...o } = opts; const ctx = await b.newContext(o);
    await ctx.route('**/*.supabase.co/**', r => { leaks.push(r.request().url()); return __db === 'ok' ? r.fulfill({ status: 201, body: '' }) : r.abort(); }); return ctx; }
  for (const [label, opts] of [['Desktop', { viewport: { width: 1440, height: 900 } }], ['Handy', { ...devices['iPhone 13'] }]]) {
    const ctx = await ctxNew(opts); const p = await ctx.newPage(); let bad = [];
    for (const [de, en] of PAIRS) {
      await p.goto(B + de, { waitUntil: 'networkidle' });
      await Promise.all([p.waitForURL(B + en), p.click('.lang a')]); if ((await p.getAttribute('html', 'lang')) !== 'en') bad.push(en);
      await Promise.all([p.waitForURL(B + de), p.click('.lang a')]); if ((await p.getAttribute('html', 'lang')) !== 'de') bad.push(de);
    }
    ok(!bad.length, `${label}: Sprachwechsel hin und zurück auf allen 8 Seitenpaaren ${bad.join(',')}`); await ctx.close();
  }
  { const ctx = await ctxNew({ viewport: { width: 1440, height: 900 } }); const p = await ctx.newPage(); let bad = [];
    for (const start of ['/', '/en']) { await p.goto(B + start, { waitUntil: 'networkidle' });
      const links = await p.$$eval('.mast__nav a', as => as.map(a => a.getAttribute('href')));
      for (const h of links) { await p.goto(B + start); await Promise.all([p.waitForURL(B + h), p.click(`.mast__nav a[href="${h}"]`)]);
        const cur = await p.$eval(`.mast__nav a[href="${h}"]`, a => a.getAttribute('aria-current')).catch(() => null);
        if (h !== '/kontakt' && h !== '/en/contact' && cur !== 'page') bad.push(h); }
      if ((await p.getAttribute('.wm', 'href')) !== start) bad.push('Wortmarke'); }
    const flinks = await (async () => { await p.goto(B + '/', { waitUntil: 'networkidle' }); return p.$$eval('.letter__nav a', as => as.map(a => a.getAttribute('href'))); })();
    ok(!bad.length, `Hauptnavigation DE+EN: alle Links, aktive Seite markiert ${bad.join(',')}`);
    res.push('       Fußzeilen-Links: ' + flinks.join(' ')); await ctx.close(); }
  { const ctx = await ctxNew({ ...devices['Pixel 7'] }); const p = await ctx.newPage();
    for (const [u, open, close] of [['/', 'Schließen', 'Menü'], ['/en', 'Close', 'Menu']]) {
      await p.goto(B + u, { waitUntil: 'networkidle' });
      ok(!(await p.isVisible('.mast__links')) && (await p.textContent('.mast__toggle')).trim() === close, `${u}: Menü zu, Knopf „${close}“`);
      await p.tap('.mast__toggle'); ok(await p.isVisible('.mast__links') && (await p.getAttribute('.mast__toggle', 'aria-expanded')) === 'true' && (await p.textContent('.mast__toggle')).trim() === open, `${u}: Menü auf, Knopf „${open}“`);
      await p.keyboard.press('Escape'); ok(!(await p.isVisible('.mast__links')), `${u}: Escape schließt das Menü`);
      await p.tap('.mast__toggle'); const first = p.locator('.mast__links a').first(); const href = await first.getAttribute('href');
      await Promise.all([p.waitForURL(B + href), first.tap()]); ok(!(await p.isVisible('.mast__links')), `${u}: Menüpunkt führt auf ${href}, Menü danach zu`); }
    await ctx.close(); }
  { const ctx = await ctxNew({ viewport: { width: 1280, height: 800 } }); const p = await ctx.newPage();
    await p.goto(B + '/', { waitUntil: 'networkidle' }); await p.keyboard.press('Tab');
    ok(await p.evaluate(() => document.activeElement.className === 'skip'), 'Tastatur: erster Tab-Stopp „Zum Inhalt springen“');
    await p.keyboard.press('Enter'); ok(await p.evaluate(() => location.hash === '#main'), 'Tastatur: Skip-Link springt zum Inhalt');
    let noOutline = [];
    for (let i = 0; i < 30; i++) { await p.keyboard.press('Tab'); const r = await p.evaluate(() => { const e = document.activeElement; if (!e || e === document.body) return ['', true]; const c = getComputedStyle(e); return [e.tagName + ' ' + (e.textContent || '').trim().slice(0, 20), c.outlineStyle !== 'none' && parseFloat(c.outlineWidth) > 0 || c.boxShadow !== 'none']; }); if (!r[1]) noOutline.push(r[0]); }
    ok(!noOutline.length, `Tastatur: sichtbarer Fokus auf den ersten 30 Elementen der Startseite ${noOutline.join(' | ')}`);
    for (const u of ['/innolab', '/fokusfelder', '/en/innolab', '/en/focus-areas']) {
      await p.goto(B + u, { waitUntil: 'networkidle' }); const tabs = await p.$$('[role=tab]'); await tabs[0].focus();
      await p.keyboard.press('ArrowRight'); const a = await p.evaluate(() => document.activeElement.getAttribute('aria-selected'));
      await p.keyboard.press('End'); const e = await p.evaluate(() => document.activeElement.getAttribute('aria-controls'));
      await p.keyboard.press('ArrowRight'); const w = await p.evaluate(() => document.activeElement.getAttribute('aria-controls'));
      await p.keyboard.press('Home'); const h = await p.evaluate(() => document.activeElement.getAttribute('aria-controls'));
      const ids = await p.$$eval('[role=tab]', ts => ts.map(t => t.getAttribute('aria-controls'))); const vis = await p.$$eval('[role=tabpanel]', ps => ps.filter(x => !x.hidden).length);
      ok(a === 'true' && e === ids[ids.length - 1] && w === ids[0] && h === ids[0] && vis === 1, `${u}: Reiter mit Pfeiltasten, Home/End, Umlauf, ein Panel sichtbar`); }
    await ctx.close(); }
  { const ctx = await ctxNew({ ...devices['iPhone SE'] }); const p = await ctx.newPage(); let bad = [];
    for (const id of ['sprint', 'design', 'learning-design', 'change-leadership', 'scorecard']) { await p.goto(B + '/innolab#' + id, { waitUntil: 'networkidle' }); if (!(await p.isVisible('#' + id))) bad.push(id); }
    for (const id of ['strategie-vertrieb-innovation', 'leadership-organisation', 'finance-transformation']) { for (const base of ['/fokusfelder', '/en/focus-areas']) { await p.goto(B + base + '#' + id, { waitUntil: 'networkidle' }); if (!(await p.isVisible('#' + id))) bad.push(base + id); } }
    await p.goto(B + '/', { waitUntil: 'networkidle' }); await Promise.all([p.waitForURL(B + '/innolab#change-leadership'), (async () => { await p.locator('.zeile', { has: p.locator('a[href="/innolab#change-leadership"]') }).locator('summary').tap(); await p.waitForTimeout(300); await p.tap('.zeile a[href="/innolab#change-leadership"]'); })()]); await p.waitForTimeout(200); if (!(await p.isVisible('#change-leadership'))) bad.push('Start->Change');
    await p.goto(B + '/', { waitUntil: 'networkidle' }); await Promise.all([p.waitForURL(B + '/fokusfelder#finance-transformation'), (async () => { await p.focus('.feld h3 a[href="/fokusfelder#finance-transformation"]'); await p.keyboard.press('Enter'); })()]); await p.waitForTimeout(200); if (!(await p.isVisible('#finance-transformation'))) bad.push('Start->Finance');
    { const cx = await ctxNew({ viewport: { width: 1280, height: 800 } }); const q = await cx.newPage(); await q.goto(B + '/innolab', { waitUntil: 'networkidle' }); await q.click('.tafel a[href="#scorecard"]'); await q.waitForTimeout(200); if (!(await q.isVisible('#scorecard'))) bad.push('Tafel->Scorecard'); await cx.close(); }
    ok(!bad.length, `Sprungadressen: 5 Formate, 3 Fokusfelder DE+EN, Links von Startseite und Tafel ${bad.join(',')}`);
    for (const u of ['/innolab', '/kontakt', '/ki-readiness', '/en/innolab', '/en/contact', '/en/ai-readiness']) { await p.goto(B + u, { waitUntil: 'networkidle' }); const n = await p.$$eval('#fragen details', d => d.length); await p.tap('#fragen summary'); ok(n > 0 && await p.evaluate(() => document.querySelector('#fragen details').open), `${u}: ${n} Fragen, aufklappbar`); }
    await ctx.close(); }
  { const ctx = await ctxNew({ viewport: { width: 1280, height: 800 } }); const p = await ctx.newPage();
    for (const u of ['/kontakt', '/en/contact', '/ueber-uns', '/en/about-us']) { await p.goto(B + u, { waitUntil: 'networkidle' });
      const links = await p.$$eval('main a', as => as.map(a => [a.textContent.trim().slice(0, 30), a.href]));
      const empty = links.filter(l => !l[1] || l[1].endsWith('#'));
      ok(!empty.length, `${u}: alle ${links.length} Links mit Ziel`);
      res.push(`       ${u} externe Ziele: ` + [...new Set(links.filter(l => l[1].startsWith('http') && !l[1].includes('localhost')).map(l => l[1].replace(/^https:\/\//, '')))].join(' ; ')); }
    // Kontakt: Die Buchung der Muttergesellschaft kennt nur zwei Partner, Dr. Oliver Meschkat geht per E-Mail
    for (const [u, sd, betreff] of [['/kontakt', 'https://www.schubart-dulgeridis.de/kontakt', 'Erstgespr%C3%A4ch%20mit'], ['/en/contact', 'https://www.schubart-dulgeridis.de/en/contact', 'Initial%20consultation%20with']]) {
      await p.goto(B + u, { waitUntil: 'networkidle' });
      const go = await p.$$eval('.feld__go', as => as.map(a => a.getAttribute('href')));
      ok(go.length === 3 && go[0].startsWith('mailto:') && go[0].includes('subject=' + betreff) && go[0].endsWith('Oliver%20Meschkat') && go[1] === sd + '?person=constantin' && go[2] === sd + '?person=marcel',
        `${u}: je Partner ein Weg zum Erstgespräch (Oliver per E-Mail, zwei Buchungen mit Vorauswahl)`);
      await p.click('.hero .btn--go'); await p.waitForTimeout(400);
      ok(await p.evaluate(() => location.hash === '#wer-title' && document.getElementById('wer-title').getBoundingClientRect().top < innerHeight / 2), `${u}: „Partner wählen“ springt zur Partnerwahl`); }
    await ctx.close(); }
  for (const [u, L] of [['/ki-readiness', 'de'], ['/en/ai-readiness', 'en']]) {
    const ctx = await ctxNew({ ...devices['Pixel 7'], __db: 'fail' }); const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
    await p.goto(B + u, { waitUntil: 'networkidle' });
    ok((await p.$$eval('#fieldList li', l => l.length)) === 8, `${L}: acht Signale gelistet`);
    await p.tap('main [data-start]'); await p.waitForTimeout(200);
    ok(!(await p.isEnabled('#nextBtn')), `${L}: „Weiter“ gesperrt ohne Antworten`);
    for (let i = 0; i < 8; i++) {
      // „Zurück“ vor der Antwort prüfen: Nach einer vollständigen Antwort blättert der Check nach 450 ms selbst weiter
      if (i === 2) { await p.tap('#backBtn'); await p.waitForTimeout(100); ok(await p.isChecked('#self2'), `${L}: „Zurück“ behält die Antwort`); await p.tap('#nextBtn'); await p.waitForTimeout(100); }
      await p.locator(`label[for="self${(i % 4) + 1}"]`).tap(); await p.locator(`label[for="team${i % 3}"]`).tap();
      await nextOrAuto(p);
    }
    ok(await p.isVisible('#viewResult'), `${L}: Ergebnis nach 8 Aussagen`);
    const score = (await p.textContent('#score')).trim(), gap = (await p.textContent('#gap')).trim();
    ok(/^\d{1,3}$/.test(score) && /^-?\d{1,3}$/.test(gap) && (await p.textContent('#resTitle')).trim().length > 5, `${L}: Score ${score}, Gap ${gap}, Titel befüllt`);
    const mail = decodeURIComponent(await p.getAttribute('#mailBtn', 'href')); const vs = mail.match(/vs=([0-4]{8})/);
    ok(!!vs && mail.includes(u + '?vs='), `${L}: Einladung per E-Mail mit Vergleichslink auf ${u}`);
    await p.tap('#leadBtn'); ok(await p.isVisible('#leadError'), `${L}: leeres Formular abgelehnt`);
    await p.fill('#email', 'kein-mail'); await p.tap('#leadBtn'); ok((await p.textContent('#leadError')).length > 10, `${L}: ungültige E-Mail abgelehnt`);
    await p.fill('#email', 'test@example.com'); await p.tap('#leadBtn'); ok(/Einverständnis|consent/i.test(await p.textContent('#leadError')), `${L}: ohne Einwilligung abgelehnt`);
    await p.check('#consent'); await p.tap('#leadBtn'); await p.waitForTimeout(600);
    ok(await p.isVisible('#leadError') && await p.isEnabled('#leadBtn'), `${L}: Datenbank-Ausfall: Meldung, erneut versuchen möglich`);
    await p.tap('#teamCreateBtn'); await p.waitForTimeout(600); ok(await p.isVisible('#teamError'), `${L}: Team-Link bei Ausfall mit Hinweis`);
    await p.reload({ waitUntil: 'networkidle' }); await p.waitForTimeout(300);
    ok(await p.isVisible('#returnBox'), `${L}: Wiederkehrer-Hinweis nach Neuladen`);
    ok(errs.length === 0, `${L}: keine Skriptfehler ${errs.join('|')}`); await ctx.close();
    const ctx2 = await ctxNew({ ...devices['Pixel 7'], __db: 'ok' }); const q = await ctx2.newPage(); const errs2 = []; q.on('pageerror', e => errs2.push(e.message));
    await q.goto(B + u + '?vs=' + vs[1], { waitUntil: 'networkidle' });
    ok(await q.isVisible('#vsBanner'), `${L}: Vergleichslink zeigt Hinweis`);
    await q.tap('main [data-start]'); await q.waitForTimeout(200);
    for (let i = 0; i < 8; i++) { await q.locator('label[for="self2"]').tap(); await q.locator('label[for="team2"]').tap(); await nextOrAuto(q); }
    ok(await q.isVisible('#compare') && /\d/.test(await q.textContent('#cmpDiff')), `${L}: Vergleichsansicht mit Differenz`);
    await q.fill('#email', 'test@example.com'); await q.check('#consent'); await q.tap('#leadBtn'); await q.waitForTimeout(600);
    ok(await q.isVisible('#report') && (await q.$$eval('#plan li', l => l.length)) === 3 && (await q.$$eval('#rows > *', l => l.length)) >= 8, `${L}: Freischaltung zeigt Auswertung mit 8 Signalen und 3-Schritte-Plan`);
    ok(await q.isVisible('#printBtn'), `${L}: „Als PDF speichern“ sichtbar`);
    await Promise.all([q.waitForNavigation(), q.tap('#offerBtn')]); ok(new URL(q.url()).pathname === (L === 'en' ? '/en/contact' : '/kontakt'), `${L}: Angebotsknopf führt auf ${new URL(q.url()).pathname}`);
    ok(errs2.length === 0, `${L}: keine Skriptfehler im Erfolgsfall ${errs2.join('|')}`); await ctx2.close();
  }
  { const ctx = await ctxNew({ ...devices['iPhone 13'], javaScriptEnabled: false }); const p = await ctx.newPage(); let bad = [];
    for (const u of ['/', '/innolab', '/fokusfelder', '/ueber-uns', '/kontakt', '/en', '/en/innolab']) { await p.goto(B + u);
      if (!(await p.isVisible('.mast__links a[href*="ueber-uns"], .mast__links a[href*="about-us"]'))) bad.push(u + ' Navigation');
      const all = await p.$$eval('[role=tabpanel]', ps => [ps.length, ps.filter(x => x.offsetParent).length]); if (all[0] !== all[1]) bad.push(u + ' Panels'); }
    await p.goto(B + '/ki-readiness'); const note = await p.isVisible('.nojs-note'), btn = await p.isVisible('main [data-start]');
    ok(!bad.length && note && !btn, `Ohne JavaScript: Navigation erreichbar, Reiterinhalte sichtbar, KI-Check mit Hinweis ${bad.join(',')}`); await ctx.close(); }
  // Feinschliff: Kopfzeile ohne JavaScript, Menü per Tastatur und bei niedrigem Fenster, Reiter, Sprungziele, KI-Check per Tastatur
  { const ctx = await ctxNew({ viewport: { width: 667, height: 375 }, javaScriptEnabled: false }); const p = await ctx.newPage(); await p.goto(B + '/');
    ok((await p.$eval('.mast', e => getComputedStyle(e).position)) === 'static', 'Ohne JavaScript (Querformat): Kopfzeile klebt nicht über dem Inhalt');
    await p.goto(B + '/ki-readiness'); ok((await p.$$eval('#fieldList li', l => l.length)) === 8, 'Ohne JavaScript: die acht Signale des KI-Checks stehen im HTML'); await ctx.close(); }
  { const ctx = await ctxNew({ viewport: { width: 390, height: 844 } }); const p = await ctx.newPage(); await p.goto(B + '/');
    await p.focus('.mast__toggle'); await p.keyboard.press('Enter'); const erst = await p.evaluate(() => !!document.activeElement.closest('.mast__nav'));
    for (let i = 0; i < 7; i++) await p.keyboard.press('Tab');
    ok(erst && !(await p.$eval('.mast', m => m.classList.contains('menu-open'))) && !(await p.evaluate(() => !!document.activeElement.closest('.mast'))), 'Menü per Tastatur: Fokus geht ins Menü, beim Verlassen der Kopfzeile schließt es'); await ctx.close(); }
  { const ctx = await ctxNew({ viewport: { width: 568, height: 320 } }); const p = await ctx.newPage(); await p.goto(B + '/'); await p.click('.mast__toggle');
    await p.$eval('.mast__nav', n => n.scrollTo(0, 9999)); const u = await p.$eval('.mast__nav li:last-child a', a => a.getBoundingClientRect().bottom);
    ok(u <= 320, `Menü im Querformat (568×320): letzter Eintrag durch Scrollen erreichbar (${Math.round(u)} von 320)`); await ctx.close(); }
  { const ctx = await ctxNew({ viewport: { width: 1440, height: 900 } }); const p = await ctx.newPage(); await p.goto(B + '/innolab');
    await p.click('[role=tab] >> nth=3'); const vor = await p.textContent('[role=tab][aria-selected=true]'); await p.evaluate(() => { location.hash = '#preise'; }); await p.waitForTimeout(150);
    ok((await p.textContent('[role=tab][aria-selected=true]')) === vor, 'Formate: Sprung zu den Festpreisen lässt den gewählten Reiter stehen');
    await p.goto(B + '/ueber-uns#oliver-meschkat'); await p.waitForTimeout(250); const ab = await p.evaluate(() => document.getElementById('oliver-meschkat').getBoundingClientRect().top - document.querySelector('.mast').getBoundingClientRect().bottom);
    ok(ab > 0 && ab < 60, `Über uns: Sprungziel direkt unter der Kopfzeile (${Math.round(ab)} px)`); await ctx.close(); }
  { const ctx = await ctxNew({ viewport: { width: 390, height: 700 } }); const p = await ctx.newPage(); await p.goto(B + '/ki-readiness'); await p.click('main [data-start]'); await p.waitForTimeout(200);
    await p.focus('#self0'); await p.keyboard.press('ArrowRight'); await p.keyboard.press('ArrowRight');
    ok((await p.evaluate(() => document.activeElement.id)) === 'self2' && await p.isChecked('#self2'), 'KI-Check per Tastatur: Fokus bleibt nach der Antwort in der Skala');
    await p.focus('#team0'); await p.evaluate(() => window.scrollBy(0, 500)); await p.keyboard.press('ArrowRight'); await p.waitForTimeout(700);
    const ab = await p.evaluate(() => document.getElementById('viewQuestion').getBoundingClientRect().top - document.querySelector('.mast').getBoundingClientRect().bottom);
    ok((await p.textContent('#qCounter')).includes('02') && ab >= 0, `KI-Check: die nächste Aussage beginnt unter der Kopfzeile, nicht dahinter (${Math.round(ab)} px)`); await ctx.close(); }
  { const ctx = await ctxNew({ viewport: { width: 1440, height: 900 } }); const p = await ctx.newPage();
    for (const [u, kontakt] of [['/', '/kontakt'], ['/innolab', '/kontakt'], ['/fokusfelder', '/kontakt'], ['/ueber-uns', '/kontakt'], ['/en', '/en/contact'], ['/en/innolab', '/en/contact'], ['/en/focus-areas', '/en/contact'], ['/en/about-us', '/en/contact']]) {
      await p.goto(B + u, { waitUntil: 'networkidle' });
      const w = await p.$$eval('.schluss .wege a', as => as.map(a => a.getAttribute('href')));
      ok(w.length === 3 && w[0] === kontakt && w[1].startsWith('mailto:info@') && /^tel:\+49\d+$/.test(w[2]), `${u}: Schlussband mit drei Wegen (Termin, E-Mail, Telefon)`); }
    // Terminbuttons je Partner: Constantin und Marcel zur Buchung mit Vorauswahl, Oliver ehrlich per E-Mail
    const TERMIN = { c: /^https:\/\/www\.schubart-dulgeridis\.de\/(kontakt|en\/contact)\?person=constantin$/, m: /^https:\/\/www\.schubart-dulgeridis\.de\/(kontakt|en\/contact)\?person=marcel$/, o: /^mailto:[^?]+\?subject=[^&]*Dr\.%20Oliver%20Meschkat$/ };
    const passt = hs => hs.length === 3 && hs.some(h => TERMIN.c.test(h)) && hs.some(h => TERMIN.m.test(h)) && hs.some(h => TERMIN.o.test(h));
    for (const [u, sel, wo] of [['/', '#themen .feld__mensch .termin', 'Themen'], ['/en', '#themen .feld__mensch .termin', 'Themen'], ['/fokusfelder', '.person-box .termin', 'Ansprechpartner'], ['/en/focus-areas', '.person-box .termin', 'Ansprechpartner'], ['/ueber-uns', '.team__name .termin', 'Team'], ['/en/about-us', '.team__name .termin', 'Team']]) {
      await p.goto(B + u, { waitUntil: 'networkidle' });
      const t = await p.$$eval(sel, as => as.map(a => ({ h: a.getAttribute('href'), n: a.textContent.trim() })));
      ok(passt(t.map(x => x.h)) && t.every(x => /(Schubart|Meschkat|Dulgeridis)$/.test(x.n)), `${u}: drei Terminbuttons (${wo}) mit richtigem Ziel und Namen für Screenreader`); }
    { await p.goto(B + '/', { waitUntil: 'networkidle' });
      const x = await p.$$eval('#themen .feld__mensch img', is => is.map(i => Math.round(i.getBoundingClientRect().left)));
      const n = await p.$$eval('#themen .feld__name', is => is.map(i => Math.round(i.getBoundingClientRect().left)));
      ok(x.length === 3 && new Set(x).size === 1 && new Set(n).size === 1, `/: die drei Partner stehen in einer Flucht (Porträt bei ${x[0]} px, Name bei ${n[0]} px)`);
      const pk = await p.$$eval('#themen .feld__themen li', ls => ls.filter(l => getComputedStyle(l, '::before').backgroundColor !== 'rgba(0, 0, 0, 0)' && getComputedStyle(l, '::before').width === '8px').length);
      ok(pk === 12, `/: zwölf Themen, jedes mit violettem Quadrat (${pk})`);
 }
    { await p.goto(B + '/fokusfelder', { waitUntil: 'networkidle' });
      const tabs = p.locator('[data-switch] [role="tab"]'); const sicht = [];
      for (let i = 0; i < await tabs.count(); i++) { await tabs.nth(i).click(); sicht.push(await p.locator('.person-box .termin:visible').count()); }
      ok(sicht.length === 3 && sicht.every(c => c === 1), `/fokusfelder: je gewähltem Fokusfeld genau ein sichtbarer Terminbutton (${sicht.join(', ')})`); }
    for (const u of ['/', '/en', '/kontakt', '/impressum']) { await p.goto(B + u, { waitUntil: 'networkidle' });
      const f = await p.evaluate(() => ({ gruppen: [...document.querySelectorAll('.letter__nav ul')].map(ul => ({ name: (document.getElementById(ul.getAttribute('aria-labelledby')) || {}).textContent || '', n: ul.querySelectorAll('a').length })), wm: !!document.querySelector('.letter__wm'), direkt: [...document.querySelectorAll('.letter__direkt a')].map(a => a.getAttribute('href').split(':')[0]), bg: getComputedStyle(document.querySelector('.letter')).backgroundColor }));
      ok(f.gruppen.length === 3 && f.gruppen.every(g => g.name && g.n >= 2) && f.wm && f.direkt.join() === 'mailto,tel', `${u}: Fuß mit Wortmarke, E-Mail, Telefon und drei benannten Linkgruppen (${f.gruppen.map(g => g.name + ' ' + g.n).join(', ')})`); }
    for (const u of ['/', '/en']) { await p.goto(B + u, { waitUntil: 'networkidle' }); await p.locator('.duo__logo').scrollIntoViewIfNeeded();
      const d = await p.evaluate(() => ({ spalten: document.querySelectorAll('.duo__col').length, logo: document.querySelector('.duo__logo').naturalWidth, link: document.querySelector('.duo__impl a').getAttribute('href'), zahl: document.querySelector('.schild b').textContent }));
      ok(d.spalten === 3 && d.logo === 512 && d.link === 'https://www.replain.de/', `${u}: drei Spalten, Replain-Logo geladen, Link zu Replain`);
      ok(d.zahl === '8', `${u}: KI-Feld nennt die Zahl der Aussagen (${d.zahl})`); }
    for (const u of ['/ki-readiness', '/en/ai-readiness']) { await p.goto(B + u, { waitUntil: 'networkidle' });
      const w = await p.$$eval('.schluss .wege li > *', es => es.map(e => e.tagName + ':' + (e.getAttribute('href') || '').split(':')[0]));
      await p.click('.schluss .weg--go'); await p.waitForTimeout(300);
      ok(w.join() === 'BUTTON:,A:mailto,A:tel' && await p.evaluate(() => !document.getElementById('viewQuestion').hidden), `${u}: „Check starten“ im Schlussband startet den Check, daneben E-Mail und Telefon`); }
    await ctx.close(); }
  // Themen der Startseite: am Handy aufklappbare Kästchen (das erste offen), breit und ohne Skript alles offen
  { const lage = p => p.evaluate(() => { const sicht = el => !!(el.offsetWidth || el.offsetHeight);
      return { knopf: [...document.querySelectorAll('.feld__auf')].filter(sicht).length, auf: [...document.querySelectorAll('.feld__auf')].map(k => k.getAttribute('aria-expanded')).join(),
        themen: [...document.querySelectorAll('#themen .feld__themen li')].filter(sicht).length, termin: [...document.querySelectorAll('#themen .termin')].filter(sicht).length,
        namen: [...document.querySelectorAll('.feld__auf')].every(k => (document.getElementById(k.getAttribute('aria-labelledby')) || {}).textContent && k.getAttribute('aria-controls').split(' ').every(id => document.getElementById(id))) }; });
    for (const u of ['/', '/en']) {
      const ctx = await ctxNew({ ...devices['iPhone 13'] }); const p = await ctx.newPage(); await p.goto(B + u, { waitUntil: 'networkidle' });
      const a = await lage(p); await p.locator('.feld__auf').nth(1).tap(); const b2 = await lage(p); await p.locator('.feld__auf').nth(0).tap(); const c = await lage(p);
      await p.locator('.feld__auf').nth(2).focus(); await p.keyboard.press('Enter'); const d = await lage(p);
      const breit = await p.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth);
      ok(a.knopf === 3 && a.auf === 'true,false,false' && a.themen === 4 && a.termin === 1 && a.namen, `${u} Handy: drei Themen-Kästchen, das erste offen (${a.themen} Themen, ${a.termin} Terminbutton sichtbar), Knöpfe benannt`);
      ok(b2.auf === 'true,true,false' && b2.themen === 8 && b2.termin === 2 && c.auf === 'false,true,false' && c.themen === 4 && d.auf === 'false,true,true' && d.themen === 8 && breit, `${u} Handy: Kästchen öffnen und schließen per Tipp und Tastatur (${[b2.auf, c.auf, d.auf].join(' | ')})`);
      await ctx.close();
      const bruch = [];
      for (const w of [320, 344, 360, 390]) { const cx = await ctxNew({ viewport: { width: w, height: 800 }, hasTouch: true, isMobile: true }); const pg = await cx.newPage(); await pg.goto(B + u, { waitUntil: 'networkidle' });
        const r = await pg.evaluate(() => [...document.querySelectorAll('#themen h3 a')].flatMap(el => { const t = el.firstChild, txt = t.textContent, out = []; let i = 0;
          for (const wort of txt.split(/\s+/)) { const a = txt.indexOf(wort, i); i = a + wort.length; const rg = document.createRange(); rg.setStart(t, a); rg.setEnd(t, i);
            if (new Set([...rg.getClientRects()].map(q => Math.round(q.top))).size > 1) out.push(wort); }
          return out; }));
        r.forEach(x => bruch.push(`${w}px: ${x}`)); await cx.close(); }
      ok(bruch.length === 0, `${u} Handy: Namen der Fokusfelder brechen nicht mitten im Wort (320 bis 390 px)${bruch.length ? ' (' + bruch.join('; ') + ')' : ''}`);
      const ctx2 = await ctxNew({ viewport: { width: 1440, height: 900 } }); const q = await ctx2.newPage(); await q.goto(B + u, { waitUntil: 'networkidle' }); const w = await lage(q); await ctx2.close();
      const ctx3 = await ctxNew({ ...devices['iPhone 13'], javaScriptEnabled: false }); const r = await ctx3.newPage(); await r.goto(B + u); const o = await lage(r); await ctx3.close();
      ok(w.knopf === 0 && w.themen === 12 && w.termin === 3 && o.knopf === 0 && o.themen === 12 && o.termin === 3, `${u}: breit und ohne Skript alle zwölf Themen und drei Terminbuttons offen, kein Knopf (breit ${w.themen}/${w.termin}, ohne Skript ${o.themen}/${o.termin})`); }
  }
  // Handy: Band, Werdegang und KI-Auswertung klappen auf; breit und ohne Skript steht alles offen und kein Knopf ist zu sehen
  { const FAELLE = [['/', '.duo .auf', '.duo__list, .duo__claim, .duo__dock', 'false,true,false'], ['/ueber-uns', '.team .auf', '.team__bio, .team__links', 'false,false,false'], ['/ki-readiness', '.ki-get .auf', '#auswertung-liste', 'false']];
    const EN = { '/': '/en', '/ueber-uns': '/en/about-us', '/ki-readiness': '/en/ai-readiness' };
    for (const [de, knopf, inhalt, start] of FAELLE) for (const u of [de, EN[de]]) {
      const lage = q => q.evaluate(([k, i]) => { const s = e => e.checkVisibility(); const ks = [...document.querySelectorAll(k)]; const is = [...document.querySelectorAll(i)];
        return { knoepfe: ks.filter(s).length, auf: ks.map(b => b.getAttribute('aria-expanded')).join(), zu: is.filter(e => !s(e)).length,
          stimmt: ks.every(b => b.getAttribute('aria-controls').split(' ').every(id => s(document.getElementById(id)) === (b.getAttribute('aria-expanded') === 'true'))),
          namen: ks.every(b => document.getElementById(b.getAttribute('aria-labelledby')).textContent.trim()), hoch: ks.every(b => !s(b) || b.getBoundingClientRect().height >= 44) }; }, [knopf, inhalt]);
      const c = await ctxNew({ ...devices['iPhone 13'] }); const p = await c.newPage(); await p.goto(B + u, { waitUntil: 'networkidle' }); const a = await lage(p);
      const letzter = p.locator(knopf).last(); await letzter.tap(); const b2 = await lage(p); await letzter.focus(); await p.keyboard.press('Enter'); const d = await lage(p); await c.close();
      ok(a.auf === start && a.stimmt && a.namen && a.hoch && b2.stimmt && b2.auf.endsWith('true') && d.stimmt && d.auf.endsWith('false'), `${u} Handy: ${a.knoepfe} Kästchen klappen per Tipp und Tastatur (Start ${a.auf})`);
      const c2 = await ctxNew({ viewport: { width: 1440, height: 900 } }); const q = await c2.newPage(); await q.goto(B + u, { waitUntil: 'networkidle' }); const w = await lage(q); await c2.close();
      const c3 = await ctxNew({ ...devices['iPhone 13'], javaScriptEnabled: false }); const r = await c3.newPage(); await r.goto(B + u); const o = await lage(r); await c3.close();
      ok(w.knoepfe === 0 && w.zu === 0 && o.knoepfe === 0 && o.zu === 0, `${u}: breit und ohne Skript alles offen, kein Klappknopf`); }
    const c = await ctxNew({ ...devices['iPhone 13'] }); const p = await c.newPage();
    await p.goto(B + '/ueber-uns#marcel-dulgeridis', { waitUntil: 'networkidle' }); ok(await p.isVisible('#text-marcel-dulgeridis'), '/ueber-uns#marcel-dulgeridis: der Werdegang steht offen');
    for (const u of ['/', '/innolab', '/kontakt', '/ki-readiness']) { await p.goto(B + u, { waitUntil: 'networkidle' }); ok(!(await p.isVisible('.letter__direkt')) && await p.locator('main a[href^="tel:"]:visible').count() > 0, `${u} Handy: Telefon steht im Inhalt, nicht doppelt im Fuß`); }
    await p.tap('.zwischenknopf [data-start]'); await p.waitForTimeout(300); ok(await p.evaluate(() => !document.getElementById('viewQuestion').hidden) && await p.isVisible('.letter__direkt'), '/ki-readiness Handy: „Check starten“ nach den acht Signalen startet den Check, E-Mail und Telefon dann wieder im Fuß');
    for (const u of ['/impressum', '/datenschutz']) { await p.goto(B + u, { waitUntil: 'networkidle' }); ok(await p.isVisible('.letter__direkt'), `${u} Handy: E-Mail und Telefon im Fuß`); }
    await p.goto(B + '/innolab', { waitUntil: 'networkidle' }); const tabs = p.locator('[data-switch] [role="tab"]'); let gut = 0;
    await p.evaluate(() => document.querySelector('[data-switch]').scrollIntoView()); await p.waitForTimeout(150); for (let i = 0; i < 5; i++) { await tabs.nth(i).tap(); if (await p.locator('.panel__wenn:visible').count() === 1 && await p.locator('.mast__cta[href="/kontakt"]:visible').count() === 1) gut++; }
    ok(gut === 5 && await p.locator('.preise td.num:nth-child(3):visible').count() === 5, `/innolab Handy: je Reiter Problem, Terminknopf in der Kopfzeile (${gut} von 5), fünf Festpreise offen`); await c.close(); }
  // Handy: verdichtete Bausteine zeigen ihre Angaben offen, breit bleibt die ausführliche Form
  for (const [ho, inno, ki, ff] of [['/', '/innolab', '/ki-readiness', '/fokusfelder'], ['/en', '/en/innolab', '/en/ai-readiness', '/en/focus-areas']]) {
    const sicht = async (opt) => { const c = await ctxNew(opt); const p = await c.newPage(); const o = {};
      await p.goto(B + ho); o.ablauf = await p.locator('.gang--4 li p:visible').count(); o.knopf = await p.locator('#formate .zwischenknopf a:visible').count();
      await p.goto(B + inno); o.tage = await p.$$eval('.preise td[data-tage]', ts => ts.map(t => [t.dataset.tage, (t.textContent.match(/\d+/g) || []).join('+')]).every(([a, b]) => a === b)); o.kette = await p.locator('.kette > span:visible').count(); o.person = await p.locator('.preise .mobil:visible').count();
      await p.goto(B + ki); o.schritte = await p.locator('.gang--3 li:visible').count(); o.signale = await p.locator('#fieldList li:visible').count();
      await p.goto(B + ff); o.linie = await p.locator('.linie li:visible').count(); await c.close(); return JSON.stringify(o); };
    const h = await sicht({ ...devices['iPhone 13'] }), b = await sicht({ viewport: { width: 1440, height: 900 } });
    ok(h === '{"ablauf":4,"knopf":0,"tage":true,"kette":5,"person":3,"schritte":0,"signale":8,"linie":3}', `${ho} Handy: Ablauf, Tage, Bündel, Signale und Linie vollständig (${h})`);
    ok(b === '{"ablauf":4,"knopf":0,"tage":true,"kette":5,"person":0,"schritte":3,"signale":8,"linie":3}', `${ho} breit: ausführliche Form unverändert (${b})`); }
  // Fokusfelder am Handy: Reiter in einer Zeile, vier Themen, Details zu und aufklappbar, Knopf verdeckt keinen Namen
  for (const u of ['/fokusfelder', '/en/focus-areas']) for (const w of [320, 360, 390, 430]) {
    const c = await ctxNew({ viewport: { width: w, height: 844 } }); const p = await c.newPage(); await p.goto(B + u, { waitUntil: 'networkidle' }); let gut = 0;
    for (let i = 0; i < 3; i++) { await p.locator('[role="tab"]').nth(i).click(); const q = p.locator('.panel--fokus:visible');
      const zu = await q.locator('dl').isVisible(); await q.locator('.auf').click(); const auf = await q.locator('dl').isVisible();
      const n = await q.locator('.person b').boundingBox(), k = await q.locator('.termin').boundingBox();
      const zeile = await p.$$eval('[role="tab"]', ts => new Set(ts.map(t => t.offsetTop)).size === 1 && ts.every(t => t.scrollWidth <= t.clientWidth));
      if (!zu && auf && zeile && n.y + n.height <= k.y && await q.locator('.panel__themen li:visible').count() === 4) gut++; }
    ok(gut === 3, `${u} ${w} px: drei Fokusfelder ruhig, Details klappen auf, Name frei (${gut}/3)`); await c.close(); }
  // Kopfzeile am Handy: oben Sprachwahl, nach dem Einstieg Ort und nächster Schritt in einer Zeile, Sprachwahl im offenen Menü; breit unverändert
  for (const [u, ort, ziel] of [['/', 'Themen', '/kontakt'], ['/innolab', 'Formate / Preise', '/kontakt'], ['/en/innolab', 'Formats / Prices', '/en/contact'], ['/kontakt', 'Erstgespräch / Fragen', '#wer-title']]) for (const w of [320, 360, 430, 1440]) {
    const c = await ctxNew({ viewport: { width: w, height: 760 }, reducedMotion: 'reduce' }); const p = await c.newPage(); await p.goto(B + u, { waitUntil: 'networkidle' });
    const da = async () => [await p.isVisible('.lang'), await p.isVisible('.mast__cta')].join(); const oben = await da();
    await p.evaluate((l) => { const s = [...document.querySelectorAll('main section[data-label]')].find(x => x.dataset.label === l); scrollTo(0, s.getBoundingClientRect().top + scrollY - 100); }, ort.split(' / ').pop()); await p.waitForTimeout(150); const unten = await da();
    if (w === 1440) { ok(oben === 'true,false' && unten === 'true,false' && !(await p.isVisible('.mast__ort')), `${u} breit: Kopfzeile unverändert`); await c.close(); continue; }
    const m = await p.evaluate(() => { const r = q => document.querySelector(q).getBoundingClientRect(); return { h: r('.mast').height, frei: r('.mast__cta').left - Math.max(r('.wm').right, r('.mast__ort').right), rand: r('.mast__ort').left - r('.wm').left }; });
    const t = (await p.textContent('.mast__ort')).trim(), z = await p.getAttribute('.mast__cta', 'href'); await p.click('.mast__toggle'); const menu = await da();
    ok(oben === 'true,false' && unten === 'false,true' && menu === 'true,false' && t === ort && z === ziel && m.h <= 74 && m.frei >= 4 && Math.abs(m.rand) < 1, `${u} ${w} px: Kopfzeile zeigt „${t}“ und den nächsten Schritt (${JSON.stringify(m)}, ${oben} ${unten} ${menu})`); await c.close(); }
  for (const u of ['/ki-readiness', '/en/ai-readiness']) { const c = await ctxNew({ ...devices['iPhone 13'] }); const p = await c.newPage(); await p.goto(B + u, { waitUntil: 'networkidle' });
    await p.evaluate(() => scrollTo(0, 1500)); await p.waitForTimeout(150); await p.tap('.mast__cta'); await p.waitForTimeout(300);
    ok(await p.evaluate(() => !document.getElementById('viewQuestion').hidden) && !(await p.isVisible('.mast__cta')), `${u} Handy: der Knopf in der Kopfzeile startet den Check und ist dann weg`); await c.close(); }
  // Blickführung in jeder Breite: Jeder Abschnitt hat Trenner (oder folgt direkt auf den des Einstiegs) und Leitzeile; Startseite endet KI-Check, Ablauf, Termin
  for (const u of ['/', '/innolab', '/fokusfelder', '/ueber-uns', '/kontakt', '/ki-readiness', '/en', '/en/innolab', '/en/focus-areas', '/en/about-us', '/en/contact', '/en/ai-readiness']) { const fehlt = [];
    for (const w of [320, 390, 800, 1440]) { const c = await ctxNew({ viewport: { width: w, height: 800 } }); const p = await c.newPage(); await p.goto(B + u, { waitUntil: 'networkidle' });
      fehlt.push(...await p.evaluate(w => { const da = e => !!e && e.getClientRects().length > 0; const alle = [...document.querySelectorAll('main section')].filter(s => da(s) && !s.matches('.duo, section section')); const r = [];
        alle.forEach((s, i) => { if (!i || s.matches('.board--quiet')) return; const n = s.getAttribute('aria-labelledby');
          if (![...s.querySelectorAll('.container > .naht')].some(da) && !(i === 1 && alle[0].querySelector('.naht'))) r.push(`${w} ${n} Trenner`);
          if (![...s.querySelectorAll('.leit, .statement')].some(da)) r.push(`${w} ${n} Leitzeile`); }); return r; }, w));
      if (/^\/(en)?$/.test(u) && w === 390) ok(await p.evaluate(() => { const y = q => document.querySelector(q).getBoundingClientRect().top; return y('.signal') < y('#ablauf') && y('#ablauf') < y('.schluss'); }), `${u}: KI-Check, Ablauf, Termin in dieser Folge`); await c.close(); }
    ok(!fehlt.length, `${u}: Trenner und Leitzeile in jedem Abschnitt, 320 bis 1440 px (${fehlt})`); }
  // Formate am Handy: kurze Reiter, Ergebnis und Preis offen, Ablauf und Zielgruppe klappen auf, eigenes Programm in vier Schritten
  for (const u of ['/innolab', '/en/innolab']) for (const w of [320, 360, 390, 430]) {
    const c = await ctxNew({ viewport: { width: w, height: 844 } }); const p = await c.newPage(); await p.goto(B + u, { waitUntil: 'networkidle' }); let gut = 0;
    for (let i = 0; i < 5; i++) { await p.locator('[role="tab"]').nth(i).click(); const q = p.locator('.panel--drei:visible');
      const offen = async () => [await q.locator('.route').isVisible(), await q.locator('.objekt').isVisible(), await q.locator('.facts__wer').isVisible()].join();
      const zu = await offen(); await q.locator('.auf').click(); const auf = await offen();
      const passt = await p.$$eval('[role="tab"]', (ts, w) => ts.every(t => t.scrollWidth <= t.clientWidth) && (w < 360 || new Set(ts.map(t => t.offsetTop)).size === 1), w);
      if (zu === 'false,false,false' && auf === 'true,true,true' && passt && await q.locator('.panel__themen li:visible').count() >= 3 && await q.locator('.facts dd b').isVisible()) gut++; }
    const pr = p.locator('#programm'); const a = [await pr.locator('li b:visible').count(), await pr.locator('li span:visible').count()].join(); await pr.locator('.auf').click(); const b = await pr.locator('li span:visible').count();
    ok(gut === 5 && a === '4,0' && b === 4, `${u} ${w} px: fünf Formate ruhig, Ablauf klappt auf, vier Schritte mit Fragen (${gut}/5, ${a}, ${b})`); await c.close(); }
  // Kurze Bindestrich-Wörter bleiben samt Satzzeichen in einer Zeile und im Bild; Luft unter der Canvas-Grafik
  { const bad = []; for (const w of [320, 390, 820, 1440]) { const c = await ctxNew({ viewport: { width: w, height: 800 } }); const p = await c.newPage();
      for (const u of ['/', '/innolab', '/ki-readiness', '/impressum', '/datenschutz', '/en', '/en/innolab', '/en/ai-readiness']) { await p.goto(B + u, { waitUntil: 'networkidle' });
        if (w === 390 && u.endsWith('innolab')) await p.locator('.panel--drei:visible .auf').click();
        bad.push(...await p.evaluate(k => { const r = [...document.querySelectorAll('.nw')].filter(e => { const b = [...e.getClientRects()]; return b.length > 1 || (b[0] && b[0].right > innerWidth); }).map(e => k + ' ' + e.textContent);
          const g = document.querySelector('.panel .objekt__canvas'), t = document.querySelector('.panel .objekt__teile');
          if (g && g.getClientRects().length && t.getBoundingClientRect().top - g.getBoundingClientRect().bottom < 8) r.push(k + ' Canvas zu eng'); return r; }, w + u)); } await c.close(); }
    ok(!bad.length, `Bindestrich-Wörter ungeteilt, Luft unter der Canvas-Grafik (${bad})`); }
  // Schlussband: kein Wort bricht mitten im Wort um (je Wort ein Range; mehr als eine Zeile wäre ein Umbruch im Wort)
  { const bad = [];
    for (const w of [320, 360, 375, 390, 1024]) { const ctx = await ctxNew({ viewport: { width: w, height: 800 } }); const p = await ctx.newPage();
      for (const u of ['/', '/en', '/ki-readiness']) { await p.goto(B + u, { waitUntil: 'networkidle' });
        const r = await p.evaluate(() => [...document.querySelectorAll('.schluss .weg b')].flatMap(el => { const t = el.firstChild, txt = t.textContent, out = []; let i = 0;
          for (const wort of txt.split(/\s+/)) { const a = txt.indexOf(wort, i); i = a + wort.length; const rg = document.createRange(); rg.setStart(t, a); rg.setEnd(t, i);
            if (new Set([...rg.getClientRects()].map(q => Math.round(q.top))).size > 1) out.push(wort); }
          return out; }));
        r.forEach(x => bad.push(`${w}px ${u}: ${x}`)); }
      await ctx.close(); }
    ok(bad.length === 0, `Schlussband: kein Umbruch mitten im Wort bei 320, 360, 375, 390 und 1024 px${bad.length ? ' (' + bad.join('; ') + ')' : ''}`); }
  { const ctx = await ctxNew({ viewport: { width: 1280, height: 800 } }); const p = await ctx.newPage(); const r = await p.goto(B + '/en/gibt-es-nicht');
    ok(r.status() === 404 && await p.isVisible('.hero__en a[href="/en"]'), '404: Status 404, englischer Hinweis mit Link'); await ctx.close(); }
  ok(true, `Datenbank-Anfragen abgefangen, nichts an die echte Datenbank gesendet: ${leaks.length}`);
  console.log(res.join('\n')); await b.close();
  const fehler = res.filter(r => r.startsWith('FEHLER')).length;
  console.log(`\n${res.filter(r => r.startsWith('OK')).length} bestanden, ${fehler} Fehler`); process.exitCode = fehler ? 1 : 0;
})().catch(e => { console.log(res.join('\n')); console.error('ABBRUCH', e.message.split('\n')[0]); process.exit(1); });
