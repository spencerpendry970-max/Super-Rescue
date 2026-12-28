<?php if ( ! defined( 'ABSPATH' ) ) exit; ?>
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Your Magnus Flow 360 reel</title><meta name="theme-color" content="#050412">
<link rel="icon" href="<?php echo esc_url( "$img/mushroom.webp" ); ?>">
<style>
@font-face{font-family:Fondamento;src:url(<?php echo esc_url( "$img/fondamento.woff2" ); ?>);font-display:swap}
*{box-sizing:border-box;margin:0}[hidden]{display:none!important}
body{min-height:100svh;background:#050412 url(<?php echo esc_url( "$img/bg.webp" ); ?>) center/cover fixed;color:#f3f1ff;font:500 17px/1.45 system-ui,sans-serif;display:grid;place-items:center;padding:16px}
main{width:min(100%,400px);background:rgb(13 17 64/.96);border:3px solid #4ee8ff;border-radius:28px;box-shadow:0 0 32px rgb(78 232 255/.5);padding:20px 18px 22px;display:grid;gap:14px;justify-items:center;text-align:center}
.wm{width:min(78%,260px)}h1{font:400 28px/1.1 Fondamento,serif;color:#ffe282;text-wrap:balance}
video{height:min(56svh,560px);max-width:100%;aspect-ratio:9/16;border-radius:16px;background:#050412;display:block}
button,.btn{font:400 24px/1.1 Fondamento,serif;color:#050412;background:linear-gradient(#ffe282,#ffaa28 45%,#ff5f3c);border:0;border-radius:16px;padding:14px 26px;min-height:52px;width:100%;text-decoration:none;cursor:pointer;display:block}
.second{background:#141a5a;color:#f3f1ff;box-shadow:inset 0 0 0 2px #4ee8ff}button:focus-visible,a:focus-visible{outline:3px solid #ffe282;outline-offset:3px}button:disabled{opacity:.6}
.actions{display:grid;gap:10px;width:100%}p{color:#d5d7f5;text-wrap:balance}a.shop{color:#4ee8ff}
#done{display:grid;gap:14px;justify-items:center;width:100%}#wait{display:grid;gap:14px;justify-items:center;padding:12px 0}#wait img{width:130px;animation:b 1s ease-in-out infinite alternate}@keyframes b{to{transform:translateY(-8px) rotate(4deg)}}
@media(prefers-reduced-motion:reduce){#wait img{animation:none}}
</style>
</head>
<body>
<main>
<img class="wm" src="<?php echo esc_url( "$img/wordmark.webp" ); ?>" alt="Magnus Flow">
<div id="wait"><img src="<?php echo esc_url( "$img/mushroom.webp" ); ?>" alt=""><h1>Your reel is almost ready</h1><p id="waitMsg" aria-live="polite">Keep this page open. It will play as soon as it's here.</p></div>
<div id="done" hidden>
<h1>Your 360 reel</h1>
<video id="v" playsinline controls loop muted autoplay></video>
<div class="actions"><button id="save">Save my reel</button><button id="share" class="second" hidden>Share</button></div>
<p id="tip" aria-live="polite"></p>
</div>
<?php if ( $shop ) : ?><a class="shop" href="<?php echo esc_url( $shop ); ?>">See Magnus Flow light-up flow toys</a><?php endif; ?>
</main>
<script>
(() => {
  const $ = id => document.getElementById(id), name = 'Magnus Flow 360 reel.mp4';
  const ios = /iP(hone|ad|od)/.test(navigator.userAgent) || (/Mac/.test(navigator.platform) && navigator.maxTouchPoints > 1);
  let file, tries = 0;
  const canShare = f => { try { return !!navigator.canShare && navigator.canShare({ files: [f] }); } catch { return false; } };
  const sheet = async () => { try { await navigator.share({ files: [file] }); } catch (e) { if (e.name !== 'AbortError') plain(); } };
  function plain() { const a = document.createElement('a'); a.href = file ? URL.createObjectURL(file) : $('v').src; a.download = name; document.body.append(a); a.click(); a.remove(); $('tip').textContent = ios ? 'Look in the Files app, under Downloads.' : 'Saved to your downloads.'; }
  async function play(url) {
    $('wait').hidden = true; $('done').hidden = false; $('v').src = url; $('v').play().catch(() => {});
    // On iPhone the share sheet is the way to get a video into Photos, so the file is fetched ahead of the tap.
    if (ios) { $('save').textContent = 'Save or share'; $('tip').textContent = 'Then tap "Save Video" to keep it in Photos.'; $('save').disabled = true; }
    try { const r = await fetch(url); if (!r.ok) throw 0; file = new File([await r.blob()], name, { type: 'video/mp4' }); } catch { }
    $('save').disabled = false; const s = file && canShare(file); $('save').onclick = ios && s ? sheet : plain; if (!ios && s) { $('share').hidden = false; $('share').onclick = sheet; }
    if (ios && !s) { $('save').textContent = 'Save my reel'; $('tip').textContent = ''; }
  }
  async function check() {
    try { const s = await (await fetch('?check=' + Date.now(), { cache: 'no-store' })).json(); if (s.ready) return play(s.url); } catch { }
    if (++tries === 20) $('waitMsg').textContent = 'The booth is still sending it. You can close this page and open the same link later.';
    setTimeout(check, tries < 40 ? 3000 : 15000);
  }
  const s = <?php echo wp_json_encode( $state ); ?>; s.ready ? play(s.url) : setTimeout(check, 2000);
})();
</script>
</body>
</html>
