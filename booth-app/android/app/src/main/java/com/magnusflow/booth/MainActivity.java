package com.magnusflow.booth;

import android.Manifest;
import android.annotation.SuppressLint;
import android.app.Activity;
import android.content.*;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.*;
import android.provider.MediaStore;
import android.util.Base64;
import android.view.*;
import android.webkit.*;
import androidx.core.content.ContextCompat;
import androidx.webkit.WebViewAssetLoader;
import org.json.JSONObject;
import java.io.*;
import java.nio.file.Files;
import java.util.*;

public class MainActivity extends Activity {
    private WebView web; private GoProLink gopro; private Texter texter; private File reels, clips; private ValueCallback<Uri[]> picker; private Runnable afterAsk;

    @SuppressLint("SetJavaScriptEnabled")
    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        reels = new File(getFilesDir(), "reels"); reels.mkdirs(); clips = new File(getCacheDir(), "clips"); clips.mkdirs(); wipe(clips);
        gopro = new GoProLink(getApplicationContext(), (s, m, bat, warn) -> event("type", "gopro", "state", s, "msg", m, "battery", bat, "warn", warn));
        texter = new Texter(this, (id, ok, m) -> event("type", "text", "id", id, "ok", ok, "msg", m));
        WebViewAssetLoader.AssetsPathHandler assets = new WebViewAssetLoader.AssetsPathHandler(this);
        WebViewAssetLoader loader = new WebViewAssetLoader.Builder().addPathHandler("/app/", p -> {
            WebResourceResponse r = assets.handle(p); if (r != null && (p.endsWith(".mjs") || p.endsWith(".js"))) r.setMimeType("text/javascript"); return r;
        }).addPathHandler("/clip/", new WebViewAssetLoader.InternalStoragePathHandler(this, clips)).build();
        web = new WebView(this); web.setBackgroundColor(0xff050412); setContentView(web);
        WebSettings s = web.getSettings(); s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setMediaPlaybackRequiresUserGesture(false); s.setAllowFileAccess(false); s.setTextZoom(100);
        web.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) { return loader.shouldInterceptRequest(r.getUrl()); }
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { return true; }
            @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) { recreate(); return true; }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
                if (picker != null) picker.onReceiveValue(null); picker = cb;
                try { startActivityForResult(new Intent(Intent.ACTION_GET_CONTENT).addCategory(Intent.CATEGORY_OPENABLE).setType("video/*"), 7); } catch (ActivityNotFoundException e) { picker = null; return false; } return true;
            }
        });
        web.addJavascriptInterface(new Bridge(), "MF"); web.loadUrl("https://appassets.androidplatform.net/app/index.html");
    }
    @Override protected void onActivityResult(int q, int r, Intent d) { super.onActivityResult(q, r, d); if (q == 7 && picker != null) { picker.onReceiveValue(r == RESULT_OK && d != null && d.getData() != null ? new Uri[]{d.getData()} : null); picker = null; } }
    @Override public void onWindowFocusChanged(boolean f) {
        super.onWindowFocusChanged(f); if (!f) return;
        if (Build.VERSION.SDK_INT >= 30) { WindowInsetsController c = getWindow().getInsetsController(); if (c != null) { c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE); c.hide(WindowInsets.Type.systemBars()); } }
        else web.setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION);
    }
    @SuppressLint("GestureBackNavigation") @Override public void onBackPressed() { web.evaluateJavascript("window.mfBack&&mfBack()", null); }
    @Override protected void onDestroy() { gopro.close(); texter.close(); web.destroy(); super.onDestroy(); }

    private void event(Object... kv) { try { JSONObject o = new JSONObject(); for (int i = 0; i < kv.length; i += 2) o.put((String) kv[i], kv[i + 1]); runOnUiThread(() -> web.evaluateJavascript("window.mfEvent&&mfEvent(" + o + ")", null)); } catch (Exception e) { throw new RuntimeException(e); } }
    private static void wipe(File d) { File[] fs = d.listFiles(); if (fs != null) for (File f : fs) f.delete(); }
    private void ask(Runnable then, String... perms) {
        List<String> need = new ArrayList<>(); for (String p : perms) if (ContextCompat.checkSelfPermission(this, p) != PackageManager.PERMISSION_GRANTED) need.add(p);
        if (need.isEmpty()) { then.run(); return; } afterAsk = then; requestPermissions(need.toArray(new String[0]), 5);
    }
    @Override public void onRequestPermissionsResult(int q, String[] p, int[] g) {
        super.onRequestPermissionsResult(q, p, g); Runnable r = afterAsk; afterAsk = null; event("type", "sms"); if (r == null) return;
        for (int x : g) if (x != PackageManager.PERMISSION_GRANTED) { if (!Arrays.asList(p).contains(Manifest.permission.SEND_SMS)) event("type", "gopro", "state", "error", "msg", "The booth needs the Nearby devices permission to find the GoPro. Allow it in Android Settings, Apps, Magnus Flow 360", "battery", -1); return; }
        if (g.length > 0) r.run();
    }
    private File reel(String id, String kind) { if (!id.matches("mf\\d+") || !kind.matches("full|text")) throw new IllegalArgumentException(); return new File(reels, id + "-" + kind + ".mp4"); }
    private File best(String id) { File t = reel(id, "text"); return t.exists() ? t : reel(id, "full"); }

    private void toGallery(File f, String name) throws IOException {
        ContentValues v = new ContentValues(); v.put(MediaStore.Video.Media.DISPLAY_NAME, "Magnus Flow " + name + ".mp4"); v.put(MediaStore.Video.Media.MIME_TYPE, "video/mp4"); v.put(MediaStore.Video.Media.RELATIVE_PATH, "Movies/Magnus Flow"); v.put(MediaStore.Video.Media.IS_PENDING, 1);
        Uri u = getContentResolver().insert(MediaStore.Video.Media.EXTERNAL_CONTENT_URI, v); if (u == null) return;
        try (OutputStream o = getContentResolver().openOutputStream(u)) { Files.copy(f.toPath(), o); } v.clear(); v.put(MediaStore.Video.Media.IS_PENDING, 0); getContentResolver().update(u, v, null, null);
    }

    /** What the screens can ask Android to do. Only this app's own pages are ever loaded. */
    private class Bridge {
        @JavascriptInterface public void ready() { }
        @JavascriptInterface public void connect() { runOnUiThread(() -> ask(gopro::connect, Build.VERSION.SDK_INT >= 31 ? new String[]{Manifest.permission.BLUETOOTH_SCAN, Manifest.permission.BLUETOOTH_CONNECT} : new String[]{Manifest.permission.ACCESS_FINE_LOCATION})); }
        @JavascriptInterface public void join(String s, String p) { runOnUiThread(() -> { if (p.length() < 8) event("type", "gopro", "state", "error", "msg", "The camera's Wi-Fi password has at least 8 characters", "battery", -1); else gopro.join(s, p); }); }
        @JavascriptInterface public void record(int ms) {
            wipe(clips); String n = System.currentTimeMillis() + ".mp4"; File f = new File(clips, n);
            gopro.film(ms, f, () -> event("type", "rec", "phase", "started"), () -> event("type", "rec", "phase", "stopped"), p -> event("type", "rec", "phase", "downloading", "pct", p),
                () -> event("type", "rec", "phase", "done", "url", "/clip/" + n), m -> event("type", "rec", "phase", "error", "msg", m));
        }
        @JavascriptInterface public String sms() { try { return texter.state().toString(); } catch (Exception e) { return "{\"canSend\":false,\"maxBytes\":994000,\"why\":\"Texting is not available on this device\"}"; } }
        @JavascriptInterface public void allowText() {
            runOnUiThread(() -> { if (getPreferences(0).getBoolean("askedSms", false) && !shouldShowRequestPermissionRationale(Manifest.permission.SEND_SMS)) startActivity(new Intent(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:" + getPackageName()))); else { getPreferences(0).edit().putBoolean("askedSms", true).apply(); ask(() -> { }, Manifest.permission.SEND_SMS); } });
        }
        @JavascriptInterface public void sendText(String id, String number, String text) { File f = reel(id, "text"); if (!number.matches("\\+\\d{8,15}") || !f.exists()) { event("type", "text", "id", id, "ok", false, "msg", "That reel is no longer on this device"); return; } texter.send(id, number, text, f); }
        @JavascriptInterface public void openMessages(String id, String number, String text) { runOnUiThread(() -> { if (best(id).exists()) texter.openMessages(best(id), number, text); }); }
        @JavascriptInterface public void share(String id) { File f = reel(id, "full"); if (f.exists()) runOnUiThread(() -> startActivity(Intent.createChooser(texter.share(f), "Share reel"))); }
        @JavascriptInterface public boolean write(String id, String kind, String b64, boolean first, boolean last) {
            File f = reel(id, kind);
            try { try (FileOutputStream o = new FileOutputStream(f, !first)) { o.write(Base64.decode(b64, Base64.NO_WRAP)); } } catch (IOException e) { f.delete(); return false; }
            if (last && kind.equals("full")) try { toGallery(f, id.substring(2)); } catch (Exception e) { android.util.Log.w("booth", "gallery copy failed", e); }
            return true;
        }
        @JavascriptInterface public void remove(String id) { reel(id, "full").delete(); reel(id, "text").delete(); }
        @JavascriptInterface public void cancel() { }
    }
    @Override protected void onResume() { super.onResume(); if (web != null) event("type", "sms"); }
}
