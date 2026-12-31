// Turns a raw clip into the finished reel, entirely on this device.
import { createFile, DataStream, Endianness } from './vendor/mp4box.mjs';
import { Muxer, ArrayBufferTarget } from './vendor/mp4-muxer.mjs';
import { FPS, FRAMES, LENGTH, SOURCE_SECONDS, sourceTime, look } from './timeline.js';

// Sides are multiples of 16, which phone and tablet video encoders need.
const FULL = { w: 720, h: 1280, bitrate: 8_000_000 };
const AUDIO_BYTES = 70_000;

function demux(buffer) {
  return new Promise((resolve, reject) => {
    const file = createFile(); let track; const samples = [];
    file.onError = e => reject(new Error('That video could not be read (' + e + ')'));
    file.onReady = info => {
      track = info.videoTracks[0];
      if (!track) return reject(new Error('That file has no video in it'));
      file.onSamples = (id, user, list) => { for (const s of list) samples.push(s); };
      file.setExtractionOptions(track.id, null, { nbSamples: 1000 });
      file.start();
    };
    buffer.fileStart = 0; file.appendBuffer(buffer); file.flush();
    if (!track || !samples.length) return reject(new Error('That video is empty or incomplete'));
    const entry = file.getTrackById(track.id).mdia.minf.stbl.stsd.entries[0];
    const box = entry.avcC || entry.hvcC || entry.vpcC || entry.av1C;
    const ds = new DataStream(undefined, 0, Endianness.BIG_ENDIAN); box.write(ds);
    const m = track.matrix || [65536, 0, 0, 0, 65536];
    const turn = (Math.round(Math.atan2(m[1], m[0]) / (Math.PI / 2)) + 4) % 4 * 90;
    const t0 = Math.min(...samples.slice(0, 40).map(s => s.cts));
    resolve({
      turn, samples: samples.map(s => ({ t: (s.cts - t0) / s.timescale, d: s.duration / s.timescale, key: s.is_sync, data: s.data })),
      config: { codec: track.codec, codedWidth: track.video.width, codedHeight: track.video.height, description: new Uint8Array(ds.buffer, 8), hardwareAcceleration: 'no-preference' },
    });
  });
}

function parseAac(buf) {
  const b = new Uint8Array(buf), frames = [], rates = [96000, 88200, 64000, 48000, 44100, 32000];
  let rate = 44100, channels = 2, cfg;
  for (let i = 0; i + 7 < b.length;) {
    const len = ((b[i + 3] & 3) << 11) | (b[i + 4] << 3) | (b[i + 5] >> 5), head = b[i + 1] & 1 ? 7 : 9;
    if (b[i] !== 0xff || len < head) break;
    if (!cfg) {
      const obj = (b[i + 2] >> 6) + 1, f = (b[i + 2] >> 2) & 15; channels = ((b[i + 2] & 1) << 2) | (b[i + 3] >> 6); rate = rates[f];
      cfg = new Uint8Array([(obj << 3) | (f >> 1), ((f & 1) << 7) | (channels << 3)]);
    }
    frames.push(b.slice(i + head, i + len)); i += len;
  }
  return { frames, rate, channels, cfg };
}

// Find the see-through window in the frame art so the clip fills exactly that space.
function opening(img) {
  const w = 180, h = 320, c = new OffscreenCanvas(w, h), x = c.getContext('2d'); x.drawImage(img, 0, 0, w, h);
  const a = x.getImageData(0, 0, w, h).data; let l = w, r = 0, t = h, b = 0;
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) if (a[(j * w + i) * 4 + 3] < 250) { l = Math.min(l, i); r = Math.max(r, i); t = Math.min(t, j); b = Math.max(b, j); }
  return { x: (l - 1) / w, y: (t - 1) / h, w: (r - l + 3) / w, h: (b - t + 3) / h };
}

const VERT = `#version 300 es
in vec2 p; out vec2 uv; void main(){ uv=p*.5+.5; gl_Position=vec4(p,0.,1.); }`;
const TRAIL = `#version 300 es
precision highp float; in vec2 uv; out vec4 o; uniform sampler2D cur, old; uniform float keep;
void main(){ vec2 q=vec2(uv.x,1.-uv.y); vec3 c=textureLod(cur,q,1.5).rgb, n=textureLod(cur,q,4.).rgb; float l=max(c.r,max(c.g,c.b)), sat=(max(n.r,max(n.g,n.b))-min(n.r,min(n.g,n.b)))/max(.05,max(n.r,max(n.g,n.b)));
 vec3 lit=mix(c,c*n/max(.05,max(n.r,max(n.g,n.b))),.6)*smoothstep(.82,.99,l)*smoothstep(.12,.4,sat);   // small colored lights leave a streak; white shirts do not
 o=vec4(max(lit,texture(old,uv).rgb*keep-.004),1.); }`;
const LOOK = `#version 300 es
precision highp float; in vec2 uv; out vec4 o;
uniform sampler2D cur, trail, art, endArt; uniform vec4 win; uniform float zoom,rush,blur,light,trails,artIn,endIn,aspect;
vec3 at(vec2 q,float lod){ return textureLod(cur,q,lod).rgb; }
vec3 soft(vec2 q){ if(blur<.05) return at(q,0.); vec2 r=vec2(.0028,.0016)*exp2(blur)*.5; vec3 v=at(q,blur)*2.;
 for(int i=0;i<8;i++){ float a=float(i)*.7854+.39; v+=at(q+vec2(cos(a),sin(a))*r,blur); } return v/10.; }
void main(){
 vec2 f=vec2(uv.x,1.-uv.y), q=(f-win.xy)/win.zw, c=(q-.5)/zoom; vec3 v=vec3(0.);
 float n=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
 if(rush>.002){ for(int i=0;i<10;i++) v+=at(.5+c*(1.-rush*(float(i)+n)/10.),blur); v/=10.; } else v=soft(.5+c);
 vec2 s=.5+c; vec3 tr=texture(trail,vec2(s.x,1.-s.y)).rgb; v+=tr*trails*(1.-clamp(v,0.,1.));
 vec3 halo=(at(s,4.)+at(s,5.)+at(s,6.))/3.; v+=halo*halo*.16;                         // gentle glow around real lights
 float g=dot(v,vec3(.2126,.7152,.0722)); v=mix(vec3(g),v,1.06);
 v=mix(v,v*v*(3.-2.*v),.22); v+=vec3(-.006,.000,.010)*(1.-g)+vec3(.014,.005,-.010)*g;   // slightly cool shadows, warm highlights
 vec2 e=vec2((q.x-.5)*aspect,q.y-.5); v*=1.-.32*smoothstep(.32,.72,length(e)); v*=light;
 v=clamp(v,0.,1.)+(n-.5)/255.;
 vec4 a=texture(art,f)*artIn, z=texture(endArt,(f-.5)/(.965+.035*endIn)+.5)*endIn;
 v=v*(1.-a.a)+a.rgb; v=v*(1.-z.a)+z.rgb; o=vec4(v,1.);
}`;

class Painter {
  constructor(w, h, art, end, win) {
    this.canvas = new OffscreenCanvas(w, h);
    const gl = this.gl = this.canvas.getContext('webgl2', { alpha: false, antialias: false, preserveDrawingBuffer: true });
    if (!gl) throw new Error('This device cannot draw the effects (no WebGL 2)');
    const make = fs => {
      const p = gl.createProgram();
      for (const [k, s] of [[gl.VERTEX_SHADER, VERT], [gl.FRAGMENT_SHADER, fs]]) {
        const sh = gl.createShader(k); gl.shaderSource(sh, s); gl.compileShader(sh);
        if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(sh)); gl.attachShader(p, sh);
      }
      gl.bindAttribLocation(p, 0, 'p'); gl.linkProgram(p); return p;
    };
    this.trail = make(TRAIL); this.look = make(LOOK); this.win = win; this.w = w; this.h = h;
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    const tex = min => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, min], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.MIRRORED_REPEAT], [gl.TEXTURE_WRAP_T, gl.MIRRORED_REPEAT]]) gl.texParameteri(gl.TEXTURE_2D, k, v); return t; };
    this.cur = tex(gl.LINEAR_MIPMAP_LINEAR); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); this.framed = win.w < .97;
    [this.art, this.end] = [art, end || art].map(i => { const t = tex(gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, i); gl.generateMipmap(gl.TEXTURE_2D); return t; }); this.hasEnd = !!end;
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    this.tw = w >> 1; this.th = h >> 1;
    this.buf = [0, 1].map(() => { const t = tex(gl.LINEAR); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, this.tw, this.th, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT); return { t, f }; });
  }
  draw(bitmap, t) {
    const gl = this.gl, L = look(t), [a, b] = this.buf, bind = (u, x) => { gl.activeTexture(gl.TEXTURE0 + u); gl.bindTexture(gl.TEXTURE_2D, x); };
    bind(0, this.cur); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, bitmap); gl.generateMipmap(gl.TEXTURE_2D);
    const set = (p, o) => { for (const k in o) { const u = gl.getUniformLocation(p, k), v = o[k]; Array.isArray(v) ? gl.uniform4f(u, ...v) : ['cur', 'old', 'trail', 'art', 'endArt'].includes(k) ? gl.uniform1i(u, v) : gl.uniform1f(u, v); } };
    gl.useProgram(this.trail); bind(1, a.t); gl.bindFramebuffer(gl.FRAMEBUFFER, b.f); gl.viewport(0, 0, this.tw, this.th); set(this.trail, { cur: 0, old: 1, keep: .9 }); gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.useProgram(this.look); bind(1, b.t); bind(2, this.art); bind(3, this.end); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, this.w, this.h);
    // a full border stays up the whole time, so it has no closing card and the picture stays clear to the end
    const calm = this.framed || !this.hasEnd, tail = calm && t > 2.5;
    set(this.look, { cur: 0, trail: 1, art: 2, endArt: 3, win: [this.win.x, this.win.y, this.win.w, this.win.h], aspect: this.win.w * this.w / (this.win.h * this.h), zoom: L.zoom, rush: L.rush, blur: tail ? 0 : L.blur, light: tail ? 1 : L.light, trails: L.trails, artIn: calm ? 1 : L.art, endIn: calm ? 0 : L.end });
    gl.drawArrays(gl.TRIANGLES, 0, 3); this.buf = [b, a];
  }
  close() { this.gl.getExtension('WEBGL_lose_context')?.loseContext(); }
}

const tick = () => new Promise(r => setTimeout(r, 4));

class Output {
  constructor(size, codec, audio) {
    this.size = size; this.target = new ArrayBufferTarget();
    this.mux = new Muxer({ target: this.target, fastStart: 'in-memory', firstTimestampBehavior: 'offset', video: { codec: 'avc', width: size.w, height: size.h, frameRate: FPS }, audio: { codec: 'aac', numberOfChannels: audio.channels, sampleRate: audio.rate } });
    this.enc = new VideoEncoder({ output: (c, m) => this.mux.addVideoChunk(c, m), error: e => { this.error = e; } });
    this.enc.configure({ codec, width: size.w, height: size.h, bitrate: size.bitrate, framerate: FPS, bitrateMode: 'variable', latencyMode: 'quality', avc: { format: 'avc' } });
    const us = 1024e6 / audio.rate;
    audio.frames.forEach((f, i) => { if (i * us < LENGTH * 1e6) this.mux.addAudioChunkRaw(f, 'key', Math.round(i * us), Math.round(us), i ? undefined : { decoderConfig: { codec: 'mp4a.40.2', numberOfChannels: audio.channels, sampleRate: audio.rate, description: audio.cfg } }); });
  }
  add(canvas, k) {
    if (this.error) throw this.error;
    const f = new VideoFrame(canvas, { timestamp: Math.round(k * 1e6 / FPS), duration: Math.round(1e6 / FPS) }); this.enc.encode(f, { keyFrame: this.size.oneKey ? k === 0 : k % FPS === 0 }); f.close();
  }
  async finish() { await this.enc.flush(); if (this.error) throw this.error; this.mux.finalize(); this.enc.close(); return new Uint8Array(this.target.buffer); }
  cancel() { if (this.enc.state !== 'closed') this.enc.close(); }
}

async function pickCodecs(size) {
  const ok = [];
  for (const codec of ['avc1.4d0028', 'avc1.42e028', 'avc1.640028', 'avc1.42001f'])
    if ((await VideoEncoder.isConfigSupported({ codec, width: size.w, height: size.h, bitrate: size.bitrate, framerate: FPS, avc: { format: 'avc' } }).catch(() => ({}))).supported) ok.push(codec);
  return ok;
}

async function render(clip, sizes, codec, opt) {
  const { art, end, audio, win, rotate, onProgress } = opt, { samples } = clip, outs = [];
  const total = samples[samples.length - 1].t + samples[samples.length - 1].d, fit = Math.min(1, total / SOURCE_SECONDS);
  const order = samples.map((s, i) => i).sort((a, b) => samples[a].t - samples[b].t), times = order.map(i => samples[i].t);
  // Each reel frame blends every camera frame that passes while it is on screen, like a real shutter. That is what makes the fast parts smooth.
  const want = Array.from({ length: FRAMES }, (_, k) => {
    const a = sourceTime(k / FPS) * fit, b = Math.max(a + 1e-4, sourceTime((k + 1) / FPS) * fit), list = [];
    for (let i = 0; i < times.length && times[i] < b; i++) { const e = i + 1 < times.length ? times[i + 1] : Infinity, w = Math.min(b, e) - Math.max(a, times[i]); if (w > (b - a) * .08) list.push([i, w]); }
    return list.length ? list : [[times.length - 1, 1]];
  }), uses = new Map(); for (const l of want) for (const [i] of l) uses.set(i, (uses.get(i) || 0) + 1);
  const pics = new Map(), W = sizes[0].w, H = sizes[0].h, bw = Math.round(win.w * W), bh = Math.round(win.h * H), turn = (clip.turn + rotate) % 360;
  const grab = new OffscreenCanvas(bw, bh), gx = grab.getContext('2d'); let failure, reached = 0, fed = false;
  const byStamp = new Map(times.map((t, i) => [Math.round(t * 1e6), i]));
  const dec = new VideoDecoder({
    error: e => { failure = e; },
    output: f => {
      try {
        const i = byStamp.get(f.timestamp);
        if (i !== undefined && uses.has(i) && !pics.has(i)) {
          const sw = f.displayWidth, sh = f.displayHeight, side = turn % 180 !== 0, vw = side ? sh : sw, vh = side ? sw : sh, k = Math.max(bw / vw, bh / vh);
          gx.setTransform(1, 0, 0, 1, bw / 2, bh / 2); gx.rotate(turn * Math.PI / 180); gx.drawImage(f, -sw * k / 2, -sh * k / 2, sw * k, sh * k);
          pics.set(i, grab.transferToImageBitmap());
        }
      } catch (e) { failure = e; } finally { f.close(); }
    },
  });
  const paint = new Painter(W, H, art, end, win), blend = new OffscreenCanvas(bw, bh), bx = blend.getContext('2d', { alpha: false });
  try {
    if (!(await VideoDecoder.isConfigSupported(clip.config).catch(() => ({}))).supported) throw new Error('This device cannot play that video type (' + clip.config.codec + ')');
    dec.configure(clip.config);
    for (const s of sizes) outs.push(new Output(s, codec, audio));
    const last = Math.max(...uses.keys()), stop = times[last] + .3;
    const feeder = (async () => {
      for (const s of samples) {
        if (s.t > stop) break;
        // stay just ahead of the reel so a tablet never has to hold the whole clip in memory
        while (!failure && (dec.decodeQueueSize > 12 || s.t > reached + .35)) await tick();
        if (failure) return;
        dec.decode(new EncodedVideoChunk({ type: s.key ? 'key' : 'delta', timestamp: Math.round(s.t * 1e6), duration: Math.round(s.d * 1e6), data: s.data }));
      }
      await dec.flush();
    })().catch(e => { failure ||= e; }).finally(() => { fed = true; });
    for (let k = 0; k < FRAMES; k++) {
      let sum = 0;
      for (const [i, w] of want[k]) {
      reached = Math.max(reached, times[i]); let waited = performance.now();
      while (!pics.has(i)) {
        if (failure) throw failure;
        if (fed && !pics.has(i)) { const near = [...pics.keys()].sort((a, b) => Math.abs(a - i) - Math.abs(b - i))[0]; if (near === undefined) throw new Error('No pictures came out of that video'); pics.set(i, await createImageBitmap(pics.get(near))); break; }
        if (performance.now() - waited > 15000) throw new Error('The video decoder stopped responding');
        await tick();
      }
      sum += w; bx.globalAlpha = w / sum; bx.drawImage(pics.get(i), 0, 0);
      const n = uses.get(i) - 1; uses.set(i, n); if (!n) pics.get(i).close();
      }
      paint.draw(blend, k / FPS); outs[0].add(paint.canvas, k);
      onProgress?.((k + 1) / FRAMES);
      const waited = performance.now();
      while (outs.some(o => o.enc.encodeQueueSize > 6)) { if (outs.some(o => o.error)) throw outs.find(o => o.error).error; if (performance.now() - waited > 15000) throw new Error('The video encoder stopped responding'); await tick(); }
      if (k % 5 === 4) await tick();
    }
    await feeder;
    return await Promise.all(outs.map(o => o.finish()));
  } catch (e) { failure = e; outs.forEach(o => o.cancel()); throw e; } finally { for (const p of pics.values()) p.close(); if (dec.state !== 'closed') dec.close(); paint.close(); }
}

export async function makeReel(buffer, { art, end, beat, rotate = 0, onProgress }) {
  if (!('VideoEncoder' in self)) throw new Error('Update "Android System WebView" in the Play Store, then try again');
  const clip = await demux(buffer), audio = parseAac(beat), win = opening(art); let error;
  for (const codec of await pickCodecs(FULL)) {
    try { const [full] = await render(clip, [FULL], codec, { art, end, audio, win, rotate, onProgress }); return { full, codec }; }
    catch (e) { error = e; console.warn('Reel attempt failed', codec, e); }
  }
  throw error || new Error('This device cannot make MP4 videos');
}
