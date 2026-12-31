import { native, onEvent, isApp } from './native.js';
import { makeReel } from './reel.js';
import { RECORD_MS } from './timeline.js';
import qrcode from './vendor/qrcode.mjs';

const $ = id => document.getElementById(id), wait = ms => new Promise(r => setTimeout(r, ms));
const store = { get: (k, d) => { try { return JSON.parse(localStorage[k]); } catch { return d; } }, set: (k, v) => { localStorage[k] = JSON.stringify(v); } };
const cfg = { rotate: '0', frame: 'clean-nye', secs: '3', ...store.get('cfg', {}) };
if (cfg.v !== 2) { cfg.v = 2; cfg.frame = 'clean-nye'; store.set('cfg', cfg); }      // version 2.1 brought the clean look
let recent = store.get('recent', []), cam = { state: 'off', msg: 'GoPro not connected' }, job = null, shown = null, recWait;

function show(id) { for (const s of document.querySelectorAll('.screen')) s.hidden = s.id !== id; if (id !== 'send') $('play').pause(); }
function toast(msg, ms = 6000) { $('toast').textContent = msg; $('toast').hidden = false; clearTimeout(toast.t); toast.t = setTimeout(() => { $('toast').hidden = true; }, ms); }
$('toast').onclick = () => { $('toast').hidden = true; };
const now = () => performance.now();

// ---- camera
function drawCam() {
  const c = $('cam'); c.className = 'chip ' + (cam.state === 'ready' ? 'ready' : ['off', 'error'].includes(cam.state) ? '' : 'busy');
  const label = cam.state === 'ready' ? `GoPro ready${cam.battery >= 0 ? ` · ${cam.battery}% battery` : ''}${cam.warn ? ' · ' + cam.warn : ''}` : cam.state === 'off' ? 'GoPro not connected' : cam.state === 'error' ? 'GoPro needs attention' : cam.msg;
  c.lastElementChild.textContent = label; $('camInfo').textContent = cam.msg; $('connect').disabled = !['off', 'error', 'ready'].includes(cam.state); $('leave').hidden = cam.state !== 'ready'; $('connect').textContent = cam.state === 'ready' ? 'Reconnect' : 'Connect GoPro';
}
onEvent(e => {
  if (e.type === 'gopro') { cam = { ...cam, warn: '', ...e }; drawCam(); if (e.state === 'error' || e.state === 'off') { if (!$('settings').hidden) return; toast(e.msg); } }
  if (e.type === 'rec') recWait?.(e);
  if (e.type === 'up') uploaded(e);
});

// ---- filming
async function film(source, redo) {
  if (job?.busy) return toast('Finishing the last reel. Try again in a few seconds.', 3000);
  if (!source && cam.state !== 'ready') { openSettings(); toast('Connect the GoPro first, or tap "Practice without a GoPro".'); return; }
  // Filming again keeps the same link, so a guest who already scanned gets the new reel.
  const me = job = { id: 'mf' + Date.now(), code: redo?.code || newCode(), replaces: redo?.id, busy: true, source };
  resetSend(); drawCode('qr', me.code); $('upMsg').textContent = 'You can scan now. The reel will appear on your phone when it is ready.';
  if (source instanceof Blob) { show('send'); return process(me, () => source.arrayBuffer()); }
  show('shoot'); $('shoot').classList.remove('live'); $('shootLead').textContent = 'Guest on the platform'; $('shootSub').textContent = 'Start the spin on 1'; $('shootCancel').hidden = false; arc(0);
  const secs = +cfg.secs, t0 = now();
  while (now() - t0 < secs * 1000) { if (job !== me) return; $('count').textContent = Math.ceil(secs - (now() - t0) / 1000); arc((now() - t0) / 1000 / secs); await wait(40); }
  if (job !== me) return;
  $('shootCancel').hidden = true;
  try {
    let url = 'media/demo.mp4';
    if (source === 'practice') { live(me); await wait(RECORD_MS); show('send'); }
    else url = await new Promise((ok, no) => {
      const limit = setTimeout(() => no(new Error('The GoPro stopped answering. Check that it is on, then try again.')), 90000);
      recWait = e => {
        if (e.phase === 'started') live(me);
        if (e.phase === 'stopped') { show('send'); say('Getting your video', .03); }
        if (e.phase === 'downloading') say('Getting your video', .03 + e.pct / 100 * .37);
        if (e.phase === 'done' || e.phase === 'error') { clearTimeout(limit); recWait = null; e.phase === 'done' ? ok(e.url) : no(new Error(e.msg)); }
      };
      $('shootLead').textContent = 'Starting the GoPro'; native.record(RECORD_MS);
    });
    await process(me, async () => { const r = await fetch(url); if (!r.ok) throw new Error('The clip could not be opened'); return r.arrayBuffer(); });
  } catch (err) { recWait = null; fail(me, err); }
}
async function live(me) {
  $('shoot').classList.add('live'); $('shootLead').textContent = 'GoPro is filming'; $('shootSub').textContent = 'Keep the arm moving until the ring closes'; $('count').textContent = 'REC';
  const t0 = now(); while (job === me && now() - t0 < RECORD_MS) { arc((now() - t0) / RECORD_MS); await wait(40); }
}
const arc = f => { $('arc').style.strokeDashoffset = 566 * (1 - Math.min(1, f)); };

async function process(me, load) {
  try {
    say('Adding the magic', .42);
    const pic = n => fetch(`img/${n}.png`).then(r => r.blob()).then(createImageBitmap), clean = cfg.frame.startsWith('clean');
    const [buf, art, end, beat] = await Promise.all([load(), pic(cfg.frame), clean ? pic(cfg.frame + '-end') : null, fetch('media/beat.aac').then(r => r.arrayBuffer())]);
    const reel = await makeReel(buf, { art, end, beat, rotate: +cfg.rotate, onProgress: p => { if (job === me) say('Adding the magic', .42 + p * .55); } });
    await native.save(me.id, 'full', reel.full);
    me.busy = false; me.done = true;
    remember({ id: me.id, at: Date.now(), status: 'Saved', code: me.code }); if (me.replaces) forget(me.replaces);
    putOnline(me.id);
    if (job === me && !$('send').hidden) preview(reel.full);
  } catch (err) { fail(me, err); }
}
function fail(me, err) {
  console.error(err); me.busy = false;
  if (job !== me) return toast(`One reel could not be made: ${err.message}. Its QR code will not work.`.replace('..', '.'), 15000); job = null; show('home'); toast(`${err.message}. Please film again.`.replace('..', '.'), 12000);
}

// ---- send screen
function resetSend() { const v = $('play'); if (v.src) { URL.revokeObjectURL(v.src); v.removeAttribute('src'); } v.hidden = true; v.muted = true; $('sound').hidden = true; $('making').hidden = false; say('Getting your video', .02); }
function say(msg, f) { $('makeMsg').textContent = msg; $('bar').style.transform = `scaleX(${f})`; }
function preview(bytes) { const v = $('play'); v.src = URL.createObjectURL(new Blob([bytes], { type: 'video/mp4' })); v.hidden = false; $('making').hidden = true; $('sound').hidden = false; v.play().catch(() => {}); }
$('sound').onclick = () => { $('play').muted = false; $('play').currentTime = 0; $('play').play(); $('sound').hidden = true; };

// ---- guest links
const ABC = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789';
function newCode() { let s = ''; while (s.length < 12) for (const x of crypto.getRandomValues(new Uint8Array(24))) if (x < 224 && s.length < 12) s += ABC[x % 56]; return s; }
const link = code => `${native.site()}/reel/${code}`;
function drawCode(id, code) {
  const q = qrcode(0, 'M'); q.addData(link(code)); q.make(); const n = q.getModuleCount(); let d = '';
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (q.isDark(y, x)) d += `M${x + 4} ${y + 4}h1v1h-1z`;
  $(id).innerHTML = `<svg viewBox="0 0 ${n + 8} ${n + 8}" shape-rendering="crispEdges"><path fill="#000" d="${d}"/></svg>`;
}
function putOnline(id) { remember({ id, status: 'Uploading' }); if (native.site()) native.upload(id, recent.find(r => r.id === id).code); else uploaded({ id, state: 'waiting', msg: 'This copy of the app has no website key' }); }
const upText = r => r.status === 'Online' ? 'The reel is online. Scan to watch and save it.' : r.status === 'Waiting' ? `${r.why || 'Waiting for internet'}. You can still scan now. The reel will appear once it uploads.` : 'You can scan now. The reel is on its way.';
function uploaded(e) {
  const r = recent.find(r => r.id === e.id); if (!r) return; const was = r.status;
  remember({ id: e.id, status: { sending: r.status === 'Waiting' ? 'Waiting' : 'Uploading', online: 'Online', waiting: 'Waiting' }[e.state], why: e.state === 'waiting' ? e.msg : e.state === 'online' ? '' : r.why });
  const now = recent.find(r => r.id === e.id); if (job?.id === e.id) $('upMsg').textContent = upText(now); if (shown === e.id) $('upMsg2').textContent = upText(now); drawLinks();
  if (now.status === 'Waiting' && was !== 'Waiting' && job?.id !== e.id && shown !== e.id) toast(`A reel is waiting to upload: ${e.msg}. It keeps trying by itself.`);
}
function showCode(id) {
  let r = recent.find(r => r.id === id); if (!r.code) { remember({ id, code: newCode() }); putOnline(id); r = recent.find(r => r.id === id); }
  shown = id; drawCode('qr2', r.code); $('upMsg2').textContent = upText(r); show('code');
}
$('codeDone').onclick = () => { shown = null; openSettings(); };
function home() { shown = null; if (!job?.busy) job = null; resetSend(); show('home'); }
$('next').onclick = home;
$('again').onclick = () => { const s = job?.source; if (job?.busy) return toast('Hang on, still making this one.', 2500); const old = job; job = null; film(s instanceof Blob ? undefined : s, old); };
$('shootCancel').onclick = () => { job = null; show('home'); };
$('start').onclick = () => film();

// ---- recent reels
function remember(x) { const i = recent.findIndex(r => r.id === x.id); if (i < 0) recent.unshift(x); else recent[i] = { ...recent[i], ...x }; for (let i = recent.length - 1; recent.length > 150 && i > 0; i--) if (recent[i].status === 'Online') native.remove(recent.splice(i, 1)[0].id); store.set('recent', recent); drawRecent(); }
function forget(id) { recent = recent.filter(r => r.id !== id); native.remove(id); store.set('recent', recent); drawRecent(); }
function drawRecent() {
  const ul = $('recent'); ul.replaceChildren(); if (!recent.length) { ul.textContent = 'Reels you make will show up here.'; }
  for (const r of recent) {
    const li = document.createElement('li'), s = document.createElement('span'), box = document.createElement('div'); box.className = 'row';
    s.textContent = `${new Date(r.at).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' })} · ${r.status}${r.status === 'Waiting' && r.why ? ' · ' + r.why : ''}`;
    const btn = (t, f) => { const b = document.createElement('button'); b.textContent = t; b.onclick = f; box.append(b); };
    btn('Show QR code', () => showCode(r.id));
    btn('Share', () => native.share(r.id)); li.append(s, box); ul.append(li);
  }
}
$('clear').onclick = () => { if (job?.busy) return toast('A reel is still being made. Try again in a moment.'); if (confirm('Clear reels that are already online from this list? Guest links and gallery videos keep working.')) { recent = recent.filter(r => { const keep = r.code && r.status !== 'Online'; if (!keep) native.remove(r.id); return keep; }); store.set('recent', recent); drawRecent(); } };

// ---- settings
function drawLinks() {
  const n = recent.filter(r => r.code && r.status !== 'Online').length; $('retry').hidden = !n;
  $('linkInfo').textContent = !native.site() ? 'This copy of the app has no website key, so reels stay on this device.' : n ? `${n} ${n === 1 ? 'reel is' : 'reels are'} waiting to upload. This needs internet. If the GoPro is using the Wi-Fi, turn on mobile data or tap Disconnect above for a minute.` : 'All reels are online. Guests scan the QR code after filming.';
}
function openSettings() { drawLinks(); drawCam(); drawRecent(); show('settings'); }
$('gear').onclick = $('cam').onclick = openSettings;
$('closeSet').onclick = () => show('home');
$('connect').onclick = () => native.connect(); $('leave').onclick = () => native.leave(); $('retry').onclick = () => { native.retry(); toast('Trying again now.', 2500); };
$('manualBtn').onclick = () => { $('manual').hidden = !$('manual').hidden; };
$('manual').onsubmit = e => { e.preventDefault(); if ($('ssid').value.trim() && $('pass').value.trim()) native.join($('ssid').value.trim(), $('pass').value.trim()); };
for (const k of ['rotate', 'frame', 'secs']) { $(k).value = cfg[k]; $(k).onchange = () => { cfg[k] = $(k).value; store.set('cfg', cfg); }; }
$('practice').onclick = () => film('practice'); $('pick').onclick = () => $('file').click();
$('file').onchange = () => { const f = $('file').files[0]; $('file').value = ''; if (f) film(f); };

// Reels from the texting version: drop the phone numbers. A QR code is made for them on request.
recent = recent.map(({ number, last4, ...r }) => r.code ? r : { ...r, status: 'Saved', why: '' }); store.set('recent', recent);
window.mfBack = () => { if ($('home').hidden && $('shoot').hidden && !job?.busy) home(); };
drawCam(); drawRecent(); show('home'); native.ready();
if (!isApp) document.documentElement.dataset.browser = '1';
