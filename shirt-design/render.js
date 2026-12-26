const {chromium}=require('playwright'),fs=require('fs');(async()=>{const b=await chromium.launch();
const w=process.argv[2]||'dubs',base=fs.existsSync(w+'.svg')?w:'peace-love-'+w;const s=fs.readFileSync(`${base}.svg`,'utf8');
const p=await b.newPage({viewport:{width:4500,height:5400}});
await p.setContent('<style>body{margin:0}svg{display:block}</style>'+s);
await p.screenshot({path:`${base}-print.png`,omitBackground:true});
const q=await b.newPage({viewport:{width:1500,height:1000}});
const u='data:image/svg+xml;base64,'+Buffer.from(s).toString('base64');
const tee=(x,f,sh)=>`<g transform="translate(${x} 0)"><path d="M255 105Q375 175 495 105L590 145Q650 175 680 260L725 400L600 445L570 365L575 905Q375 930 175 905L180 365L150 445L25 400L70 260Q100 175 160 145Z" fill="${f}"/><path d="M255 105Q375 175 495 105L480 98Q375 150 270 98Z" fill="${sh}"/><path d="M255 105Q375 175 495 105M238 112Q375 200 512 112M180 365Q184 310 172 270M570 365Q566 310 578 270" fill="none" stroke="${sh}" stroke-width="3"/><image href="${u}" x="207" y="225" width="340" height="408"/></g>`;
await q.setContent(`<style>body{margin:0}</style><svg width="1500" height="1000" style="background:#c9c5bd">${tee(0,'#17151a','#38343d')}${tee(750,'#f6f1e4','#d5cdbb')}</svg>`);
await q.waitForTimeout(1500);
await q.screenshot({path:`mockup-${w}.png`});await b.close()})()
