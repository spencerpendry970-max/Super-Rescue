// Draws the clean logo overlays (1080x1920, see-through). Needs playwright. Usage: node tools/make_overlays.cjs
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), W = path.join(__dirname, '../web');
const d = (f, t) => `data:${t};base64,${fs.readFileSync(path.join(W, f)).toString('base64')}`;
const css = `@font-face{font-family:F;src:url(${d('vendor/fondamento.woff2', 'font/woff2')})}*{margin:0}body{width:1080px;height:1920px;position:relative;color:#fff6e4;font-family:F;text-align:center}
.low{position:absolute;inset:auto 0 0;height:460px;background:linear-gradient(transparent,rgb(5 4 18/.18) 45%,rgb(5 4 18/.62))}
.mark{position:absolute;left:0;right:0;bottom:84px;display:flex;align-items:center;justify-content:center;gap:22px}.mark img{height:128px}.mark b{font:400 76px/1 F;display:block;text-align:left}.mark i{font:400 34px/1 F;display:block;text-align:left;margin-top:12px;opacity:.88}
.end{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:34px}.end img{height:430px}.end b{font:400 142px/1 F}.end i{font:400 62px/1 F;opacity:.92}.end u{width:120px;height:3px;background:#ffe282}`;
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } }), m = `<img src="${d('img/mushroom.png', 'image/png')}">`;
  const out = async (n, h) => { await p.setContent(`<style>${css}</style>${h}`); await p.evaluate(() => document.fonts.load('40px F').then(() => document.fonts.ready)); await p.screenshot({ path: path.join(W, `img/${n}.png`), omitBackground: true }); };
  for (const [n, line] of [['clean-nye', 'New Year’s Eve 2027'], ['clean', '']]) {
    await out(n, `<div class="low"></div><div class="mark">${m}<div><b>Magnus Flow</b>${line && `<i>${line}</i>`}</div></div>`);
    await out(n + '-end', `<div class="end">${m}<b>Magnus Flow</b><u></u><i>${line || '360 Video Booth'}</i></div>`);
  }
  await b.close();
})();
