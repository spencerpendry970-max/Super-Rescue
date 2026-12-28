// The bridge to the Android side. In a plain browser a stand-in is used, so the whole booth can be tried and tested.
const listeners = new Set();
window.mfEvent = e => listeners.forEach(f => f(e));
export const onEvent = f => listeners.add(f);
const app = window.MF;
export const isApp = !!app;

const CHUNK = 768 * 1024;                       // multiple of 3, so base64 pieces join cleanly
function b64(u8) { let s = ''; for (let i = 0; i < u8.length; i += 0x8000) s += String.fromCharCode(...u8.subarray(i, i + 0x8000)); return btoa(s); }

const later = (ms, e) => setTimeout(() => window.mfEvent(e), ms);
const fake = {
  urls: {},
  connect() { later(50, { type: 'gopro', state: 'searching', msg: 'Looking for your GoPro' }); later(300, { type: 'gopro', state: 'ready', msg: 'HERO12 Black connected', battery: 88 }); },
  join() { this.connect(); }, record(ms) { later(100, { type: 'rec', phase: 'started' }); later(100 + ms, { type: 'rec', phase: 'stopped' }); later(300 + ms, { type: 'rec', phase: 'downloading', pct: 60 }); later(500 + ms, { type: 'rec', phase: 'done', url: 'media/demo.mp4' }); },
  cancel() {}, site: () => 'https://example.com', retry() { for (const [i, c] of Object.entries(this.queue)) this.upload(i, c); }, leave() { later(10, { type: 'gopro', state: 'off', msg: 'GoPro disconnected' }); }, queue: {},
  upload(id, code) { later(50, { type: 'up', id, state: 'sending', msg: '' }); if (window.offline) { this.queue[id] = code; later(300, { type: 'up', id, state: 'waiting', msg: 'No internet right now' }); } else { delete this.queue[id]; later(500, { type: 'up', id, state: 'online', msg: '' }); } }, share() {}, ready() {},
};

export const native = {
  ready: () => (app || fake).ready(),
  connect: () => (app || fake).connect(),
  join: (s, p) => (app || fake).join(s, p),
  record: ms => (app || fake).record(ms),
  cancel: () => (app || fake).cancel(),
  site: () => (app || fake).site(),
  upload: (id, code) => (app || fake).upload(id, code),
  retry: () => (app || fake).retry(),
  leave: () => (app || fake).leave(),
  share: id => (app || fake).share(id),
  async save(id, kind, bytes) {
    if (!app) { fake.urls[id + kind] = URL.createObjectURL(new Blob([bytes], { type: 'video/mp4' })); return; }
    for (let i = 0; i < bytes.length; i += CHUNK) { if (!app.write(id, kind, b64(bytes.subarray(i, i + CHUNK)), i === 0, i + CHUNK >= bytes.length)) throw new Error('This tablet is out of storage space'); await 0; }
  },
  remove: id => app?.remove(id),
};
