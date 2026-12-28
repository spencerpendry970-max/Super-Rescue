// Opens a guest's page the way a phone would: first while the reel is still on its way, then once it arrives. Leaves one test reel on the site.
// Usage: node tests/page.cjs <site address> <reel.mp4> [screenshot folder]      (needs android/booth.key and playwright)
const { chromium, devices } = require('playwright'), fs = require('fs'), path = require('path'), assert = require('assert'), crypto = require('crypto');
const [site, file, shots] = process.argv.slice(2), key = fs.readFileSync(path.join(__dirname, '../android/booth.key'), 'utf8').trim(), reel = fs.readFileSync(file), code = 'TEST' + crypto.randomBytes(4).toString('hex');
(async () => {
  const b = await chromium.launch({ proxy: process.env.HTTPS_PROXY && !site.includes('localhost') ? { server: process.env.HTTPS_PROXY } : undefined }), bad = [];
  const phone = async (name, d, extra) => { const c = await b.newContext({ ...devices[d], acceptDownloads: true }); if (extra) await c.addInitScript(extra); const p = await c.newPage(); p.on('pageerror', e => bad.push(name + ' ' + e.message)); p.on('response', r => r.status() > 399 && bad.push(r.status() + ' ' + r.url())); const r = await p.goto(`${site}/reel/${code}`); assert.equal(r.status(), 200); assert(await p.isVisible('#wait')); if (shots) await p.screenshot({ path: `${shots}/page-${name}-wait.png` }); return p; };
  const [i, a] = await Promise.all([phone('iphone', 'iPhone 13', () => { navigator.canShare = () => true; navigator.share = async d => { window.shared = [d.files[0].name, d.files[0].size]; }; }), phone('android', 'Pixel 7')]);
  const send = k => fetch(`${site}/wp-json/magnus-booth/v1/reel/${code}`, { method: 'POST', body: reel, headers: { 'content-type': 'video/mp4', 'x-booth-key': k, 'x-reel-sha256': crypto.createHash('sha256').update(reel).digest('hex') } });
  assert.equal((await send('wrong')).status, 401); const r = await send(key); assert.equal(r.status, 200, await r.text());
  for (const [n, p] of [['iphone', i], ['android', a]]) { await p.waitForSelector('#v', { state: 'visible', timeout: 15000 }); await p.waitForFunction(() => document.querySelector('#v').currentTime > .3 && !document.querySelector('#save').disabled, null, { timeout: 20000 }); assert(await p.isHidden('#wait')); assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), n + ' page scrolls sideways'); if (shots) await p.screenshot({ path: `${shots}/page-${n}-ready.png` }); }
  await i.click('#save'); await i.waitForFunction(() => window.shared); assert.deepEqual(await i.evaluate(() => window.shared), ['Magnus Flow 360 reel.mp4', reel.length]);
  const [d] = await Promise.all([a.waitForEvent('download'), a.click('#save')]); assert.equal(d.suggestedFilename(), 'Magnus Flow 360 reel.mp4'); assert(fs.readFileSync(await d.path()).equals(reel));
  await b.close(); assert.deepEqual(bad, []); console.log('Guest page passed:', `${site}/reel/${code}`);
})().catch(e => { console.error(e); process.exit(1); });
