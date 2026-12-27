// The one Magnus Flow video style: 5.0 s at 30 fps, cut to a 120 BPM beat.
export const FPS = 30, LENGTH = 5, FRAMES = FPS * LENGTH;
export const SOURCE_SECONDS = 5;      // how much of the GoPro clip the reel uses
export const RECORD_MS = 5400;        // how long the GoPro records (a little spare)

// [reel start, reel end, clip start, clip end]
const CUTS = [
  [0.0, 1.0, 0.2, 2.4],   // fast in
  [1.0, 3.0, 2.4, 3.4],   // slow motion + light trails
  [3.0, 3.5, 3.4, 2.2],   // rewind
  [3.5, 4.5, 2.2, 4.6],   // fast again
  [4.5, 5.0, 4.6, 4.9],   // big finish
];
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const hit = (t, at, fall) => (t < at ? 0 : Math.exp(-(t - at) / fall));

export function sourceTime(t) {
  const c = CUTS.find(c => t < c[1]) || CUTS[CUTS.length - 1];
  return c[2] + (c[3] - c[2]) * clamp((t - c[0]) / (c[1] - c[0]));
}

export function look(t) {
  const slow = clamp((t - 1) / 0.15) * clamp((3 - t) / 0.1);
  const rewind = t >= 3 && t < 3.5 ? 1 : 0;
  const cuts = hit(t, 1, .12) + hit(t, 3.5, .1) + hit(t, 4.5, .16);
  const beat = Math.exp(-((t % 0.5) / 0.12));
  return {
    zoom: 1.03 + .05 * beat * (1 - slow) + .12 * hit(t, 1, .25) + .10 * slow * clamp((t - 1) / 2) + .14 * hit(t, 4.5, .2),
    spin: .03 * Math.sin(t * 5) * slow + (rewind ? .05 * Math.sin((t - 3) * 40) : 0),
    split: .004 + .02 * cuts + .014 * rewind,
    trails: .25 + .75 * slow,
    glow: .2 + .2 * slow + .5 * hit(t, 4.5, .3),
    flash: clamp(.75 * hit(t, 1, .07) + .55 * hit(t, 3, .04) + .6 * hit(t, 3.5, .06) + .85 * hit(t, 4.5, .09)),
    tint: .10 + .22 * slow + .2 * rewind,
    scan: rewind,
    frame: 1 + .16 * beat + .2 * hit(t, 4.5, .3),
  };
}
