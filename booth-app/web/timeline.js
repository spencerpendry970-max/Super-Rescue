// The one Magnus Flow video style: 5.0 s at 30 fps. One continuous take with smooth speed changes, no hard cuts.
export const FPS = 30, LENGTH = 5, FRAMES = FPS * LENGTH;
export const SOURCE_SECONDS = 5.2;    // how much of the GoPro clip the reel uses
export const RECORD_MS = 5400;        // how long the GoPro records (a little spare)

// [reel time, playback speed]. Speeds blend smoothly from one point to the next. 0.5 is the slowest that stays smooth at 60 fps.
const SPEED = [[0, 1.9], [.75, 1.9], [1.35, .5], [2.8, .5], [3.3, 1.75], [4.0, 1.75], [4.6, .5], [5, .5]];
const START = .1;

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const ease = (t, a, b) => { const x = clamp((t - a) / (b - a)); return x * x * x * (x * (x * 6 - 15) + 10); };
const speed = t => { const i = Math.max(1, SPEED.findIndex(p => t <= p[0])), [a, u] = SPEED[i - 1], [b, v] = SPEED[i]; return u + (v - u) * ease(t, a, b); };
const STEP = 1 / 600, table = [START]; for (let i = 0; i <= LENGTH / STEP + 1; i++) table.push(table[i] + speed(Math.min(LENGTH, (i + .5) * STEP)) * STEP);
export function sourceTime(t) { const x = clamp(t, 0, LENGTH) / STEP, i = Math.floor(x + 1e-6); return table[i] + (table[i + 1] - table[i]) * (x - i); }

export function look(t) {
  const slow = ease(t, .95, 1.45) * (1 - ease(t, 2.75, 3.15)), bump = (a, w) => { const x = clamp(1 - Math.abs(t - a) / w); return x * x * (3 - 2 * x); };
  return {
    zoom: 1.02 + .13 * (1 - ease(t, -.35, .95)) + .07 * clamp((t - 1) / 1.9) * (1 - ease(t, 2.75, 3.4)) + .05 * ease(t, 3.8, 5.2),
    rush: .10 * (1 - ease(t, -.1, .7)) + .035 * bump(3.05, .3),       // soft zoom blur on the way in, and as the speed picks up
    blur: 3.5 * (1 - ease(t, -.1, .55)) + 2.6 * ease(t, 4.15, 4.6),    // comes into focus, then softens behind the closing logo
    light: ease(t, -.12, .35) * (1 - .68 * ease(t, 4.15, 4.6)),
    trails: .55 * slow,
    art: ease(t, .55, 1.05) * (1 - ease(t, 4.05, 4.3)),
    end: ease(t, 4.25, 4.65),
  };
}
