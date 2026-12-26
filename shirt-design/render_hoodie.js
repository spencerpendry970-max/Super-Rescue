const {chromium}=require('playwright'),fs=require('fs');(async()=>{const b=await chromium.launch();
const c=fs.readFileSync('magnus-chest.svg','utf8'),a=fs.readFileSync('peace-love-wubz-colorado.svg','utf8');
const u=s=>'data:image/svg+xml;base64,'+Buffer.from(s).toString('base64');
const p=await b.newPage({viewport:{width:1200,height:1440}});
await p.setContent('<style>body{margin:0}svg{display:block}</style>'+c);
await p.screenshot({path:'magnus-chest-print.png',omitBackground:true});
const f='#1b191f',d='#121015',l='#3d3944',m='#26232b';
const body=`<path d="M262 190Q170 215 135 300Q85 470 52 800L50 850Q90 872 135 860L142 812Q165 620 205 480L200 890Q200 925 210 935L590 935Q600 925 600 890L595 480Q635 620 658 812L665 860Q710 872 750 850L748 800Q715 470 665 300Q630 215 538 190Z" fill="${f}"/>
<path d="M52 800Q95 822 142 812L135 860Q90 872 50 850ZM748 800Q705 822 658 812L665 860Q710 872 750 850ZM200 880H600V890Q600 925 590 935H210Q200 925 200 890Z" fill="${m}"/>
<path d="M205 480Q210 400 196 330M595 480Q590 400 604 330M52 800Q95 822 142 812M748 800Q705 822 658 812M200 880H600" fill="none" stroke="${l}" stroke-width="3"/>`;
const front=`${body}<path d="M262 195Q250 60 400 48Q550 60 538 195Q500 262 400 300Q300 262 262 195Z" fill="${m}"/><path d="M302 188Q300 95 400 88Q500 95 498 188Q465 235 400 268Q335 235 302 188Z" fill="${d}"/><path d="M262 195Q300 262 400 300Q500 262 538 195M302 188Q335 235 400 268Q465 235 498 188Q500 95 400 88Q300 95 302 188M400 268V300" fill="none" stroke="${l}" stroke-width="3"/>
<path d="M362 262Q352 340 360 420M438 262Q448 335 441 405" fill="none" stroke="#e9e4d8" stroke-width="6" stroke-linecap="round"/><path d="M360 420v18M441 405v18" stroke="#ffd100" stroke-width="8"/>
<path d="M285 660H515L560 780V880H240V780Z" fill="${m}" stroke="${l}" stroke-width="3"/><path d="M293 670L250 785M507 670L550 785" stroke="${l}" stroke-width="2" stroke-dasharray="6 5"/>
<image href="${u(c)}" x="470" y="345" width="92" height="110"/>`;
const back=`${body}<image href="${u(a)}" x="221" y="358" width="358" height="430"/><path d="M262 190Q258 70 400 55Q542 70 538 190Q520 300 400 340Q280 300 262 190Z" fill="${m}"/><path d="M262 190Q280 300 400 340Q520 300 538 190M400 55V340" fill="none" stroke="${l}" stroke-width="3"/>`;
const q=await b.newPage({viewport:{width:1640,height:1000},deviceScaleFactor:2});
await q.setContent(`<style>body{margin:0}</style><svg width="1640" height="1000" style="background:#c9c5bd"><g transform="translate(10 10)">${front}</g><g transform="translate(830 10)">${back}</g></svg>`);
await q.waitForTimeout(1500);await q.screenshot({path:'mockup-hoodie-colorado.png'});await b.close()})()
