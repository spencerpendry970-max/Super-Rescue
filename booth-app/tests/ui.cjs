// Walks a guest through the whole booth in a browser with a pretend GoPro. Needs playwright and jsqr. Usage: node tests/ui.cjs [screenshot folder]
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), assert = require('assert');
const root = path.join(__dirname, '../web'), shots = process.argv[2];
const types = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.mjs': 'text/javascript', '.png': 'image/png', '.jpg': 'image/jpeg', '.mp4': 'video/mp4' };
(async () => {
  const srv = http.createServer((q, r) => { const f = path.join(root, q.url === '/' ? 'index.html' : q.url.split('?')[0]); fs.existsSync(f) ? (r.setHeader('content-type', types[path.extname(f)] || 'application/octet-stream'), r.end(fs.readFileSync(f))) : (r.statusCode = 404, r.end()); }).listen(0);
  const b = await chromium.launch(), url = `http://localhost:${srv.address().port}/`, bad = [];
  const flow = async (name, viewport, fn) => {
    const p = await (await b.newContext({ viewport })).newPage(); p.on('pageerror', e => bad.push(name + ': ' + e.message)); p.on('response', r => r.status() > 399 && !r.url().includes('favicon') && bad.push(r.url()));
    const shot = async n => { if (shots) await p.screenshot({ path: `${shots}/${name}-${n}.png` }); };
    const inView = async s => { const o = await p.locator(s).boundingBox(); assert(o && o.x >= 0 && o.y >= 0 && o.x + o.width <= viewport.width + 1 && o.y + o.height <= viewport.height + 1, `${name}: ${s} is off screen ${JSON.stringify(o)}`); };
    await p.goto(url); await p.waitForTimeout(400); await fn(p, shot, inView); console.log('ok', name);
  };
  const scan = async (p, sel) => {                                                          // read the code off the screen like a phone camera would
    const png = (await p.locator(sel).screenshot()).toString('base64');
    const { d, w, h } = await p.evaluate(async b => { const i = await createImageBitmap(await (await fetch('data:image/png;base64,' + b)).blob()), c = new OffscreenCanvas(i.width, i.height).getContext('2d'); c.drawImage(i, 0, 0); return { d: [...c.getImageData(0, 0, i.width, i.height).data], w: i.width, h: i.height }; }, png);
    const t = require('jsqr')(Uint8ClampedArray.from(d), w, h)?.data; assert.match(t || 'unreadable', /^https:\/\/example\.com\/reel\/[A-Za-z0-9]{12}$/); return t;
  };
  const top = p => p.evaluate(() => JSON.parse(localStorage.recent || '[]')[0] || {}), status = (p, s) => p.waitForFunction(s => (JSON.parse(localStorage.recent || '[]')[0] || {}).status === s, s, { timeout: 90000 });
  await Promise.all([
    flow('tablet', { width: 800, height: 1280 }, async (p, shot, inView) => {
      await inView('#start'); await inView('#gear'); await shot('1-home');
      await p.click('#start'); assert(await p.isVisible('#settings')); await p.click('#connect'); await p.waitForFunction(() => document.querySelector('#cam').classList.contains('ready')); await p.waitForTimeout(6100); await shot('2-settings');
      await p.click('#closeSet'); await p.click('#start'); await p.waitForTimeout(900); await shot('3-count'); await p.waitForSelector('.live'); await p.waitForTimeout(2000); await shot('4-film');
      await p.waitForSelector('#send:not([hidden])'); const early = await scan(p, '#qr'); await inView('#qr'); await inView('#next'); await inView('#again'); await shot('5-making');
      await p.waitForSelector('#play:not([hidden])', { timeout: 60000 }); assert(await p.evaluate(() => document.querySelector('#play').duration > 4.9)); await status(p, 'Online'); await shot('6-ready'); const first = await top(p); assert.equal(early, 'https://example.com/reel/' + first.code);
      await p.click('#again'); await p.waitForSelector('#send:not([hidden])', { timeout: 20000 }); assert.equal(await scan(p, '#qr'), early); await p.waitForFunction(id => { const r = JSON.parse(localStorage.recent); return r[0].id !== id && r[0].status === 'Online'; }, first.id, { timeout: 60000 });   // same link, new reel
      assert.equal((await top(p)).code, first.code); assert.equal(await p.evaluate(() => JSON.parse(localStorage.recent).length), 1); await p.click('#next'); assert(await p.isVisible('#home'));
    }),
    flow('phone', { width: 360, height: 740 }, async (p, shot, inView) => {               // no internet: the code still works, and the reel uploads later
      await inView('#start'); await inView('#gear'); await shot('1-home'); await p.evaluate(() => { localStorage.recent = JSON.stringify([{ id: 'mf1', at: 1, status: 'Not sent', number: '+15552345678', why: 'x' }]); }); await p.reload(); await p.waitForTimeout(300); assert(!(await p.evaluate(() => localStorage.recent)).includes('555'));
      await p.evaluate(() => { window.offline = true; }); await p.click('#gear'); await p.click('#practice'); await p.waitForSelector('#send:not([hidden])', { timeout: 15000 }); const a = await scan(p, '#qr'); await inView('#next'); await inView('#again'); await shot('5-making'); await p.click('#next');
      await status(p, 'Waiting'); await p.click('#gear'); assert.match(await p.textContent('#linkInfo'), /1 reel is waiting/); await shot('8-recent'); await p.locator('#recent li').first().locator('text=Show QR code').click();
      assert.equal(await scan(p, '#qr2'), a); await inView('#codeDone'); await shot('9-code'); await p.click('#codeDone'); await p.evaluate(() => { window.offline = false; document.querySelector('#toast').hidden = true; }); await p.click('#retry'); await status(p, 'Online');
      await p.waitForFunction(() => document.querySelector('#toast').hidden, null, { timeout: 9000 }); await p.locator('#recent li').nth(1).locator('text=Show QR code').click(); assert.notEqual(await scan(p, '#qr2'), a);        // a reel left from the texting version gets its own code
    }),
    flow('android', { width: 800, height: 1280 }, async p => {                               // same screens, but talking to the Android side
      await p.addInitScript(() => {
        window.got = {}; window.ups = []; const ev = (ms, e) => setTimeout(() => mfEvent(e), ms);
        window.MF = { ready() { ev(10, { type: 'gopro', state: 'ready', msg: 'HERO11 Black connected', battery: 60 }); }, connect() {}, site: () => 'https://example.com', remove() {},
          record(ms) { ev(50, { type: 'rec', phase: 'started' }); ev(400, { type: 'rec', phase: 'stopped' }); ev(500, { type: 'rec', phase: 'done', url: '/media/demo.mp4' }); },
          write(id, kind, b64, first, last) { const g = got[kind] ||= { s: '', firsts: 0, lasts: 0 }; g.s += atob(b64); g.firsts += first; g.lasts += last; return true; }, upload(id, code) { ups.push([id, code, !!got.full?.lasts]); ev(50, { type: 'up', id, state: 'online', msg: '' }); } };
      });
      await p.reload(); await p.waitForSelector('.chip.ready'); await p.click('#start'); await p.waitForSelector('#send:not([hidden])', { timeout: 15000 }); await status(p, 'Online'); const t = await top(p);
      const r = await p.evaluate(async () => { const v = document.createElement('video'); v.src = URL.createObjectURL(new Blob([Uint8Array.from(got.full.s, c => c.charCodeAt(0))])); await new Promise((o, n) => { v.onloadedmetadata = o; v.onerror = n; }); return { ups, kinds: Object.keys(got), full: [v.duration, v.videoWidth, v.videoHeight, got.full.firsts, got.full.lasts] }; });
      assert.deepEqual(r.ups, [[t.id, t.code, true]]); assert.deepEqual(r.kinds, ['full']); assert.deepEqual(r.full.slice(1), [720, 1280, 1, 1]); assert(Math.abs(r.full[0] - 5) < .1);
    }),
    flow('landscape', { width: 1280, height: 800 }, async (p, shot, inView) => {
      await inView('#start'); await shot('1-home'); await p.click('#gear'); await p.setInputFiles('#file', { name: 'x.mp4', mimeType: 'video/mp4', buffer: Buffer.from('not a video') });
      await p.waitForSelector('#toast:not([hidden])'); assert(await p.isVisible('#home')); assert.match(await p.textContent('#toast'), /film again/i);
      await p.click('#start'); assert(await p.isVisible('#settings')); await p.click('#practice'); await p.waitForSelector('#shoot:not([hidden])'); await p.click('#shootCancel'); assert(await p.isVisible('#home'));
      await p.click('#gear'); await p.click('#practice'); await p.waitForSelector('#send:not([hidden])', { timeout: 15000 }); await scan(p, '#qr'); await inView('#qr'); await inView('#next'); await inView('#again'); await shot('5-making');
    }),
  ]);
  await b.close(); srv.close(); assert.deepEqual(bad, []); console.log('All booth screens passed');
})().catch(e => { console.error(e); process.exit(1); });
