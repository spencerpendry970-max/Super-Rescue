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

const l1 = textPath("I'M ON A", 450, 372, 330);
const l2 = textPath('SIDE-', 450, 560, 470);
const l3 = textPath('QUEST', 450, 740, 410);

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
  ${spark(258, 330, 22)}${spark(642, 330, 22)}${spark(450, 830, 26)}${spark(300, 790, 13)}${spark(600, 790, 13)}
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
