// Walks a guest through the whole booth in a browser with a pretend GoPro. Usage: node tests/ui.cjs [screenshot folder]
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
  const type = async (p, n) => { for (const c of n) await p.click(`#keys button:text-is("${c}")`); };
  await Promise.all([
    flow('tablet', { width: 800, height: 1280 }, async (p, shot, inView) => {
      await inView('#start'); await inView('#gear'); await shot('1-home');
      await p.click('#start'); assert(await p.isVisible('#settings')); await p.click('#connect'); await p.waitForFunction(() => document.querySelector('#cam').classList.contains('ready')); await p.waitForTimeout(6100); await shot('2-settings');
      await p.click('#closeSet'); await p.click('#start'); await p.waitForTimeout(900); await shot('3-count'); await p.waitForSelector('.live'); await p.waitForTimeout(2000); await shot('4-film');
      await p.waitForSelector('#send:not([hidden])'); await type(p, '5552'); await shot('5-making'); assert(await p.isDisabled('#text')); await type(p, '345678'); await inView('#text'); await inView('#skip');
      await p.waitForSelector('#play:not([hidden])', { timeout: 60000 }); await p.waitForTimeout(700); await shot('6-ready');
      assert(await p.evaluate(() => document.querySelector('#play').duration > 4.9));
      await p.click('#text'); await p.waitForTimeout(900); await shot('7-sent'); const r = await p.evaluate(() => JSON.parse(localStorage.recent)); assert.equal(r[0].status, 'Texted'); assert.equal(r[0].last4, '5678'); assert(!r[0].number);
      await p.click('#next'); assert(await p.isVisible('#home'));
    }),
    flow('handoff', { width: 800, height: 1280 }, async (p, shot) => {                    // no SIM of its own: the reel goes to the Messages app, once, and never over the next guest
      await p.evaluate(() => { window.noSim = true; }); await p.click('#gear'); await p.click('#practice'); await p.waitForSelector('#send:not([hidden])', { timeout: 15000 }); await type(p, '5552345678'); await p.click('#text');
      await p.waitForFunction(() => window.opened?.length === 1, null, { timeout: 90000 }); assert.equal(await p.evaluate(() => window.opened[0][1]), '+15552345678'); assert.equal(await p.evaluate(() => JSON.parse(localStorage.recent)[0].status), 'Opened in Messages'); await shot('1-sent');
      await p.click('#next'); await p.click('#gear'); await p.click('#practice'); await p.waitForSelector('#send:not([hidden])', { timeout: 15000 }); await type(p, '5552345679'); await p.click('#text'); await p.click('#next');
      await p.waitForFunction(() => JSON.parse(localStorage.recent)[0].status === 'Not sent', null, { timeout: 90000 }); assert.equal(await p.evaluate(() => window.opened.length), 1);
    }),
    flow('phone', { width: 360, height: 740 }, async (p, shot, inView) => {               // number typed before the reel is finished, then the text fails and is retried
      await inView('#start'); await inView('#gear'); await shot('1-home'); await p.evaluate(() => { window.failText = true; }); await p.click('#gear'); await p.click('#practice');
      await p.waitForSelector('#send:not([hidden])', { timeout: 15000 }); await type(p, '15552345678'); await inView('#skip'); await shot('5-making'); await p.click('#text'); assert(await p.isVisible('#sent'));
      await p.waitForFunction(() => (JSON.parse(localStorage.recent || '[]')[0] || {}).status === 'Not sent', null, { timeout: 60000 });
      await p.evaluate(() => { window.failText = false; }); if (await p.isVisible('#next')) await p.click('#next'); await p.click('#gear'); await shot('8-recent'); await p.click('text=Text again');
      await p.waitForFunction(() => JSON.parse(localStorage.recent)[0].status === 'Texted');
    }),
    flow('android', { width: 800, height: 1280 }, async p => {                               // same screens, but talking to the Android side
      await p.addInitScript(() => {
        window.got = {}; window.sent = []; const ev = (ms, e) => setTimeout(() => mfEvent(e), ms);
        window.MF = { ready() { ev(10, { type: 'gopro', state: 'ready', msg: 'HERO11 Black connected', battery: 60 }); }, connect() {}, sms: () => JSON.stringify({ canSend: true, maxBytes: 600000 }), remove() {},
          record(ms) { ev(50, { type: 'rec', phase: 'started' }); ev(400, { type: 'rec', phase: 'stopped' }); ev(500, { type: 'rec', phase: 'done', url: '/media/demo.mp4' }); },
          write(id, kind, b64, first, last) { const g = got[kind] ||= { s: '', firsts: 0, lasts: 0 }; g.s += atob(b64); g.firsts += first; g.lasts += last; return true; }, sendText(id, n, m) { sent.push([n, m, !!got.text?.lasts]); ev(50, { type: 'text', id, ok: true, msg: '' }); } };
      });
      await p.reload(); await p.waitForSelector('.chip.ready'); await p.click('#start'); await p.waitForSelector('#send:not([hidden])', { timeout: 15000 }); await type(p, '5552345678'); await p.click('#text');
      await p.waitForFunction(() => sent.length, null, { timeout: 90000 });
      const r = await p.evaluate(async () => { const dur = async k => { const v = document.createElement('video'); v.src = URL.createObjectURL(new Blob([Uint8Array.from(got[k].s, c => c.charCodeAt(0))])); await new Promise((o, n) => { v.onloadedmetadata = o; v.onerror = n; }); return [v.duration, v.videoWidth, v.videoHeight, got[k].firsts, got[k].lasts, got[k].s.length]; }; return { sent, full: await dur('full'), text: await dur('text') }; });
      assert.deepEqual(r.sent, [['+15552345678', 'Your Magnus Flow 360 reel is here! Happy New Year!', true]]); assert.deepEqual(r.full.slice(1, 5), [720, 1280, 1, 1]); assert(Math.abs(r.full[0] - 5) < .1 && Math.abs(r.text[0] - 5) < .1); assert.deepEqual(r.text.slice(3, 5), [1, 1]); assert(r.text[5] <= 600000);
    }),
    flow('landscape', { width: 1280, height: 800 }, async (p, shot, inView) => {
      await inView('#start'); await shot('1-home'); await p.click('#gear'); await p.setInputFiles('#file', { name: 'x.mp4', mimeType: 'video/mp4', buffer: Buffer.from('not a video') });
      await p.waitForSelector('#toast:not([hidden])'); assert(await p.isVisible('#home')); assert.match(await p.textContent('#toast'), /film again/i);
      await p.click('#start'); assert(await p.isVisible('#settings')); await p.click('#practice'); await p.waitForSelector('#shoot:not([hidden])'); await p.click('#shootCancel'); assert(await p.isVisible('#home'));
    }),
  ]);
  await b.close(); srv.close(); assert.deepEqual(bad, []); console.log('All booth screens passed');
})().catch(e => { console.error(e); process.exit(1); });
