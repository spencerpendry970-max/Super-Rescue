import { native, onEvent, isApp } from './native.js';
import { makeReel } from './reel.js';
import { RECORD_MS } from './timeline.js';

const $ = id => document.getElementById(id), wait = ms => new Promise(r => setTimeout(r, ms));
const store = { get: (k, d) => { try { return JSON.parse(localStorage[k]); } catch { return d; } }, set: (k, v) => { localStorage[k] = JSON.stringify(v); } };
const cfg = { rotate: '0', frame: 'frame-nye', secs: '3', ...store.get('cfg', {}) };
let recent = store.get('recent', []), cam = { state: 'off', msg: 'GoPro not connected' }, job = null, digits = '', sentTimer, recWait;

function show(id) { for (const s of document.querySelectorAll('.screen')) s.hidden = s.id !== id; if (id !== 'send') $('play').pause(); }
function toast(msg, ms = 6000) { $('toast').textContent = msg; $('toast').hidden = false; clearTimeout(toast.t); toast.t = setTimeout(() => { $('toast').hidden = true; }, ms); }
$('toast').onclick = () => { $('toast').hidden = true; };
const now = () => performance.now();

// ---- camera
function drawCam() {
  const c = $('cam'); c.className = 'chip ' + (cam.state === 'ready' ? 'ready' : ['off', 'error'].includes(cam.state) ? '' : 'busy');
  const label = cam.state === 'ready' ? `GoPro ready${cam.battery >= 0 ? ` · ${cam.battery}% battery` : ''}${cam.warn ? ' · ' + cam.warn : ''}` : cam.state === 'off' ? 'GoPro not connected' : cam.state === 'error' ? 'GoPro needs attention' : cam.msg;
  c.lastElementChild.textContent = label; $('camInfo').textContent = cam.msg; $('connect').disabled = !['off', 'error', 'ready'].includes(cam.state); $('connect').textContent = cam.state === 'ready' ? 'Reconnect' : 'Connect GoPro';
}
onEvent(e => {
  if (e.type === 'gopro') { cam = { ...cam, warn: '', ...e }; drawCam(); if (e.state === 'error' || e.state === 'off') { if (!$('settings').hidden) return; toast(e.msg); } }
  if (e.type === 'rec') recWait?.(e);
  if (e.type === 'sms') drawText();
  if (e.type === 'text') textDone(e);
});

// ---- filming
async function film(source) {
  if (job?.busy) return toast('Finishing the last reel. Try again in a few seconds.', 3000);
  if (!source && cam.state !== 'ready') { openSettings(); toast('Connect the GoPro first, or tap "Practice without a GoPro".'); return; }
  const me = job = { id: 'mf' + Date.now(), busy: true, source };
  digits = ''; drawNum(); resetSend();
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
    const [buf, art, beat] = await Promise.all([load(), fetch(`img/${cfg.frame}.png`).then(r => r.blob()).then(createImageBitmap), fetch('media/beat.aac').then(r => r.arrayBuffer())]);
    const reel = await makeReel(buf, { art, beat, rotate: +cfg.rotate, maxTextBytes: native.sms().maxBytes, onProgress: p => { if (job === me) say('Adding the magic', .42 + p * .55); } });
    await native.save(me.id, 'full', reel.full); if (reel.text) await native.save(me.id, 'text', reel.text);
    me.busy = false; me.done = true; me.noText = !reel.text;
    remember({ id: me.id, at: Date.now(), status: 'Saved' });
    if (job === me && !$('send').hidden) preview(reel.full);
    if (me.number) sendNow(me);
  } catch (err) { fail(me, err); }
}
function fail(me, err) {
  console.error(err); me.busy = false; if (me.number) toast(`One reel could not be made: ${err.message}`, 12000);
  if (job !== me) return; job = null; show('home'); toast(`${err.message}. Please film again.`.replace('..', '.'), 12000);
}

// ---- send screen
function resetSend() { const v = $('play'); if (v.src) { URL.revokeObjectURL(v.src); v.removeAttribute('src'); } v.hidden = true; v.muted = true; $('sound').hidden = true; $('making').hidden = false; say('Getting your video', .02); }
function say(msg, f) { $('makeMsg').textContent = msg; $('bar').style.transform = `scaleX(${f})`; }
function preview(bytes) { const v = $('play'); v.src = URL.createObjectURL(new Blob([bytes], { type: 'video/mp4' })); v.hidden = false; $('making').hidden = true; $('sound').hidden = false; v.play().catch(() => {}); }
$('sound').onclick = () => { $('play').muted = false; $('play').currentTime = 0; $('play').play(); $('sound').hidden = true; };
const pretty = d => d.length < 4 ? d : d.length < 7 ? `(${d.slice(0, 3)}) ${d.slice(3)}` : `(${d.slice(0, 3)}) ${d.slice(3, 6)}-${d.slice(6)}`;
const valid = d => /^[2-9]\d{2}[2-9]\d{6}$/.test(d);
function drawNum() { $('num').textContent = digits ? pretty(digits) : '(555) 555-5555'; $('num').classList.toggle('empty', !digits); $('text').disabled = !valid(digits); }
for (const k of ['1', '2', '3', '4', '5', '6', '7', '8', '9', 'Clear', '0', 'Delete']) {
  const b = document.createElement('button'); b.textContent = k; if (k.length > 1) b.style.fontSize = 'calc(var(--u)*1.9)';
  b.onclick = () => { digits = k === 'Clear' ? '' : k === 'Delete' ? digits.slice(0, -1) : (digits + k).replace(/^1/, '').slice(0, 10); drawNum(); }; $('keys').append(b);
}
const words = () => cfg.frame === 'frame-nye' ? 'Your Magnus Flow 360 reel is here! Happy New Year!' : 'Your Magnus Flow 360 reel is here!';
$('text').onclick = () => {
  const me = job; if (!me || !valid(digits)) return;
  me.number = '+1' + digits; $('sentTitle').textContent = me.done ? 'Sending the reel' : 'Finishing the reel'; const hand = native.sms().handoff; $('sentSub').textContent = `To ${pretty(digits)}. ${hand ? 'Messages will open. Press send there, then come back.' : 'You can bring up the next guest.'}`;
  digits = ''; drawNum(); show('sent'); if (me.done) sendNow(me);
  clearTimeout(sentTimer); if (!hand) sentTimer = setTimeout(() => { if (!$('sent').hidden) home(); }, 8000);
};
function sendNow(me) {
  remember({ id: me.id, number: me.number, status: 'Sending' });
  const s = native.sms();
  if (s.handoff) {                                // no line of its own: hand the reel to the Messages app, but never in the middle of the next guest
    if ($('sent').hidden && $('settings').hidden) return textDone({ id: me.id, ok: false, msg: 'Ready to send from Messages' });
    $('sentTitle').textContent = 'Press send in Messages'; remember({ id: me.id, status: 'Opened in Messages' }); return native.openMessages(me.id, me.number, words());
  }
  if (me.noText || !s.canSend) return textDone({ id: me.id, ok: false, msg: me.noText ? 'The video is too big for your phone carrier' : s.why || 'Texting is not set up' });
  native.sendText(me.id, me.number, words());
}
function textDone(e) {
  const r = recent.find(r => r.id === e.id); if (!r) return;
  // Once a text is out, keep only the last four digits.
  if (e.ok && !$('sent').hidden) $('sentTitle').textContent = 'Text sent!';
  remember(e.ok ? { id: e.id, status: 'Texted', last4: r.number?.slice(-4), number: undefined } : { id: e.id, status: 'Not sent', why: e.msg });
  if (!e.ok) toast(`A text did not send: ${e.msg}. Retry it in Booth settings, under Recent reels.`, 12000);
}
function home() { clearTimeout(sentTimer); if (!job?.busy) job = null; resetSend(); show('home'); }
$('next').onclick = home; $('skip').onclick = home;
$('again').onclick = () => { const s = job?.source; if (job?.busy) return toast('Hang on, still making this one.', 2500); const id = job?.id; job = null; if (id) forget(id); film(s instanceof Blob ? undefined : s); };
$('shootCancel').onclick = () => { job = null; show('home'); };
$('start').onclick = () => film();

// ---- recent reels
function remember(x) { const i = recent.findIndex(r => r.id === x.id); if (i < 0) recent.unshift(x); else recent[i] = { ...recent[i], ...x }; while (recent.length > 60) native.remove(recent.pop().id); store.set('recent', recent); drawRecent(); }
function forget(id) { recent = recent.filter(r => r.id !== id); native.remove(id); store.set('recent', recent); drawRecent(); }
function drawRecent() {
  const ul = $('recent'); ul.replaceChildren(); if (!recent.length) { ul.textContent = 'Reels you make will show up here.'; }
  for (const r of recent) {
    const li = document.createElement('li'), s = document.createElement('span'), box = document.createElement('div'); box.className = 'row';
    s.textContent = `${new Date(r.at).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' })} · ${r.status}${r.number ? ' · ' + pretty(r.number.slice(2)) : r.last4 ? ' · number ending ' + r.last4 : ''}${r.status === 'Not sent' && r.why ? ' · ' + r.why : ''}`;
    const btn = (t, f) => { const b = document.createElement('button'); b.textContent = t; b.onclick = f; box.append(b); };
    if (r.number) { btn('Text again', () => sendNow({ id: r.id, number: r.number })); btn('Open in Messages', () => native.openMessages(r.id, r.number, words())); }
    btn('Share', () => native.share(r.id)); li.append(s, box); ul.append(li);
  }
}
$('clear').onclick = () => { if (job?.busy) return toast('A reel is still being made. Try again in a moment.'); if (confirm('Clear the list and all guest phone numbers? Videos saved in your gallery stay there.')) { for (const r of recent) native.remove(r.id); recent = []; store.set('recent', recent); drawRecent(); } };

// ---- settings
function drawText() { const s = native.sms(); $('textInfo').textContent = s.canSend ? `Ready. Reels are sent from this device's own phone number.` : s.why || ''; $('allowText').hidden = !s.needsPermission; }
function openSettings() { drawText(); drawCam(); drawRecent(); show('settings'); }
$('gear').onclick = $('cam').onclick = openSettings;
$('closeSet').onclick = () => show('home');
$('connect').onclick = () => native.connect(); $('allowText').onclick = () => native.allowText();
$('manualBtn').onclick = () => { $('manual').hidden = !$('manual').hidden; };
$('manual').onsubmit = e => { e.preventDefault(); if ($('ssid').value.trim() && $('pass').value.trim()) native.join($('ssid').value.trim(), $('pass').value.trim()); };
for (const k of ['rotate', 'frame', 'secs']) { $(k).value = cfg[k]; $(k).onchange = () => { cfg[k] = $(k).value; store.set('cfg', cfg); }; }
$('practice').onclick = () => film('practice'); $('pick').onclick = () => $('file').click();
$('file').onchange = () => { const f = $('file').files[0]; $('file').value = ''; if (f) film(f); };

for (const r of recent) if (r.status === 'Sending') { r.status = 'Not sent'; r.why = 'The app was closed'; }
window.mfBack = () => { if ($('home').hidden && $('shoot').hidden && !job?.busy) home(); };
drawCam(); drawNum(); drawRecent(); show('home'); native.ready();
if (!isApp) document.documentElement.dataset.browser = '1';
