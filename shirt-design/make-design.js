// Builds the "I'm on a Side-Quest" shirt design as an SVG with all text converted to paths,
// then renders transparent PNGs with Playwright.
const fs = require('fs');
const path = require('path');
const opentype = require('opentype.js');
const { chromium } = require('playwright');

const OUT = process.argv[2];
fs.mkdirSync(OUT, { recursive: true });

const font = opentype.parse(fs.readFileSync(
  require.resolve('@fontsource/luckiest-guy/files/luckiest-guy-latin-400-normal.woff')).buffer
);

// Fit a line of text to a target width, centered on cx, with its bottom edge at `bottom`.
function textPath(str, cx, bottom, targetW) {
  const probe = font.getPath(str, 0, 0, 100).getBoundingBox();
  const size = 100 * targetW / (probe.x2 - probe.x1);
  const p0 = font.getPath(str, 0, 0, size);
  const b = p0.getBoundingBox();
  const x = cx - (b.x1 + b.x2) / 2;
  const y = bottom - b.y2;
  return { d: font.getPath(str, x, y, size).toPathData(2), h: b.y2 - b.y1 };
}

const C = {
  gold: '#F2C14E', goldDark: '#B8811F', ink: '#1C1633',
  purple: '#3D2E99', purpleLight: '#5B4BD1', purpleDeep: '#271D6B',
  cream: '#FFF4DC', steel: '#DCE2EE', steelDark: '#9AA4BA', grip: '#3B3456', gripLight: '#6A6290',
};

const shield = 'M170,250 Q450,196 730,250 L722,560 Q704,806 450,934 Q196,806 178,560 Z';
const shieldInner = 'M206,280 Q450,236 694,280 L687,556 Q671,774 450,890 Q229,774 213,556 Z';

// ---- Text layout: each line is sized to the largest that stays inside the stitched border ----
// Inner border geometry (matches shieldInner).
function innerHalfW(y) {
  if (y < 280) return 0;
  if (y <= 556) return 244 - 7 * (y - 280) / 276;
  // quadratic (213,556) ctrl (229,774) -> (450,890); solve for t by bisection
  let lo = 0, hi = 1;
  for (let i = 0; i < 40; i++) {
    const t = (lo + hi) / 2, yy = (1 - t) ** 2 * 556 + 2 * t * (1 - t) * 774 + t * t * 890;
    if (yy < y) lo = t; else hi = t;
  }
  if (y >= 890) return 0;
  const t = lo, x = (1 - t) ** 2 * 213 + 2 * t * (1 - t) * 229 + t * t * 450;
  return 450 - x;
}
const innerTop = x => { const t = Math.min(1, Math.max(0, (x - 206) / 488)); return 280 - 88 * t * (1 - t); };
const PAD = 26; // clearance between letters (incl. shadow) and the dashed border
const fits = (x, y) => innerHalfW(y) - Math.abs(x - 450) >= PAD && y - innerTop(x) >= PAD;

// Lay out a line along a circular arc (bend>0 arches up, bend<0 smiles, 0 straight).
// Baseline passes through (450, by) at its centre. Returns transformed path + bounds.
function layLine(str, size, by, bend) {
  const glyphs = font.stringToGlyphs(str), scale = size / font.unitsPerEm;
  const adv = glyphs.map((g, i) => (g.advanceWidth + (i < glyphs.length - 1 ? font.getKerningValue(g, glyphs[i + 1]) : 0)) * scale);
  const W = adv.reduce((a, b) => a + b, 0);
  const R = bend ? 1 / Math.abs(bend) : 0;
  const cmds = []; let s = -W / 2;
  glyphs.forEach((g, i) => {
    const mid = s + adv[i] / 2; s += adv[i];
    let px, py, rot;
    if (!bend) { px = 450 + mid; py = by; rot = 0; }
    else { const a = mid / R; px = 450 + R * Math.sin(a); py = bend > 0 ? by + R - R * Math.cos(a) : by - R + R * Math.cos(a); rot = bend > 0 ? a : -a; }
    const c = Math.cos(rot), sn = Math.sin(rot), ox = -g.advanceWidth * scale / 2;
    const T = (x, y) => [px + (x + ox) * c - y * sn, py + (x + ox) * sn + y * c];
    for (const k of g.getPath(0, 0, size).commands) {
      const o = { type: k.type };
      for (const [a, b] of [['x', 'y'], ['x1', 'y1'], ['x2', 'y2']]) if (k[a] !== undefined) [o[a], o[b]] = T(k[a], k[b]);
      cmds.push(o);
    }
  });
  const P = new opentype.Path(); P.commands = cmds;
  const pts = cmds.filter(k => k.x !== undefined);
  const b = P.getBoundingBox();
  return { d: P.toPathData(2), pts, top: b.y1, bottom: b.y2, left: b.x1, right: b.x2 };
}
// Largest size (<= maxSize) whose outline, and its drop shadow, stay inside the border.
function fitLine(str, by, bend, maxSize) {
  let lo = 10, hi = maxSize;
  for (let i = 0; i < 30; i++) {
    const m = (lo + hi) / 2, L = layLine(str, m, by, bend);
    const ok = L.pts.every(p => fits(p.x, p.y) && fits(p.x + 6, p.y + 8));
    if (ok) lo = m; else hi = m;
  }
  return layLine(str, lo, by, bend);
}

const l1 = fitLine("I'M ON A", 352, 1 / 520, 84);
const l2 = fitLine('SIDE-', 556, 0, 230);
const l3 = fitLine('QUEST', 718, -1 / 1400, 230);
const sparkY = l1.top + (l1.bottom - l1.top) * 0.55 + 14;
const sparks = [
  [l1.left - 30, sparkY, 18], [l1.right + 30, sparkY, 18],
  [450, (l3.bottom + 890) / 2 + 2, 30],
];
console.log('lines', [l1, l2, l3].map(l => [Math.round(l.top), Math.round(l.bottom), Math.round(l.left), Math.round(l.right)]));

// Sword drawn upright around x=450, then rotated so it runs top-right to bottom-left behind the shield.
const sword = `
<g transform="rotate(32 450 540) translate(0 -120)">
  <!-- blade -->
  <path d="M412,250 L488,250 L488,1040 L450,1130 L412,1040 Z" fill="${C.steel}" stroke="${C.goldDark}" stroke-width="10" stroke-linejoin="round"/>
  <path d="M450,250 L488,250 L488,1040 L450,1130 Z" fill="${C.steelDark}"/>
  <line x1="450" y1="270" x2="450" y2="1105" stroke="${C.goldDark}" stroke-width="4" opacity=".55"/>
  <!-- crossguard -->
  <path d="M262,216 Q450,190 638,216 L652,254 Q450,236 248,254 Z" fill="${C.gold}" stroke="${C.goldDark}" stroke-width="10" stroke-linejoin="round"/>
  <!-- grip -->
  <rect x="424" y="92" width="52" height="126" rx="10" fill="${C.grip}" stroke="${C.goldDark}" stroke-width="10"/>
  <g stroke="${C.gripLight}" stroke-width="9" stroke-linecap="round">
    <line x1="430" y1="120" x2="470" y2="104"/>
    <line x1="430" y1="148" x2="470" y2="132"/>
    <line x1="430" y1="176" x2="470" y2="160"/>
    <line x1="430" y1="204" x2="470" y2="188"/>
  </g>
  <!-- pommel -->
  <circle cx="450" cy="76" r="30" fill="${C.gold}" stroke="${C.goldDark}" stroke-width="10"/>
  <circle cx="441" cy="67" r="8" fill="#FFE7A3"/>
</g>`;

// Four-point sparkle
const spark = (x, y, r) =>
  `<path d="M${x},${y - r} Q${x + r * .18},${y - r * .18} ${x + r},${y} Q${x + r * .18},${y + r * .18} ${x},${y + r} Q${x - r * .18},${y + r * .18} ${x - r},${y} Q${x - r * .18},${y - r * .18} ${x},${y - r} Z" fill="${C.gold}"/>`;

function svg({ outline = true } = {}) {
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -45 900 1080" width="900" height="1080">
  ${outline ? `<!-- dark outer keyline so it reads on light shirts -->
  <g transform="rotate(32 450 540) translate(0 -120)" fill="${C.ink}" stroke="${C.ink}" stroke-width="34" stroke-linejoin="round">
    <path d="M412,250 L488,250 L488,1040 L450,1130 L412,1040 Z"/>
    <path d="M262,216 Q450,190 638,216 L652,254 Q450,236 248,254 Z"/>
    <rect x="424" y="92" width="52" height="126" rx="10"/>
    <circle cx="450" cy="76" r="30"/>
  </g>
  <path d="${shield}" fill="${C.ink}" stroke="${C.ink}" stroke-width="58" stroke-linejoin="round"/>` : ''}
  ${sword}
  <!-- shield -->
  <path d="${shield}" fill="${C.gold}" stroke="${C.goldDark}" stroke-width="10" stroke-linejoin="round" transform="translate(450 565) scale(1.045) translate(-450 -565)"/>
  <path d="${shield}" fill="${C.purple}"/>
  <!-- left-half sheen like a cut gem -->
  <path d="M170,250 Q310,222 450,214 L450,934 Q196,806 178,560 Z" fill="${C.purpleLight}" opacity=".35"/>
  <path d="${shieldInner}" fill="none" stroke="${C.cream}" stroke-width="5" stroke-dasharray="26 16" stroke-linecap="round" opacity=".8"/>
  ${sparks.map(a => spark(...a)).join('')}
  <!-- text: shadow then face -->
  <g fill="${C.purpleDeep}" transform="translate(6 8)">
    <path d="${l1.d}"/><path d="${l2.d}"/><path d="${l3.d}"/>
  </g>
  <g fill="${C.cream}">
    <path d="${l1.d}"/><path d="${l2.d}"/><path d="${l3.d}"/>
  </g>
</svg>`;
}

(async () => {
  const variants = { 'side-quest-shirt': svg({ outline: true }), 'side-quest-shirt-no-keyline': svg({ outline: false }) };
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 900, height: 1080 }, deviceScaleFactor: 5 });
  for (const [name, s] of Object.entries(variants)) {
    fs.writeFileSync(path.join(OUT, name + '.svg'), s);
    await page.setContent(`<html><body style="margin:0;background:transparent">${s}</body></html>`);
    await page.locator('svg').screenshot({ path: path.join(OUT, name + '.png'), omitBackground: true });
  }
  // Mockups on light and dark shirt colors for preview only
  const s = variants['side-quest-shirt'];
  await page.setViewportSize({ width: 1400, height: 760 });
  await page.setContent(`<html><body style="margin:0;display:flex">
    ${['#f4f1ea', '#22252b'].map(bg => `<div style="width:700px;height:760px;background:${bg};display:flex;align-items:center;justify-content:center">
      <div style="width:520px">${s.replace('width="900" height="1080"', 'width="520" height="624"')}</div></div>`).join('')}
  </body></html>`);
  const pg2 = await browser.newPage({ viewport: { width: 1400, height: 760 }, deviceScaleFactor: 1 });
  await pg2.setContent(await page.content());
  await pg2.screenshot({ path: path.join(OUT, 'preview-on-shirts.png') });
  await browser.close();
})();
