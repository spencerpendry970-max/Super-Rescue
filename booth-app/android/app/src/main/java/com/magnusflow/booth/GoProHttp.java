package com.magnusflow.booth;

import org.json.JSONArray;
import org.json.JSONObject;
import java.io.*;
import java.net.HttpURLConnection;
import java.net.URL;
import java.net.URLConnection;
import java.nio.charset.StandardCharsets;
import java.util.HashSet;
import java.util.Set;

/** The GoPro's own Wi-Fi commands (official "Open GoPro" HTTP API, HERO9 Black and newer). */
class GoProHttp {
    interface Opener { URLConnection open(URL u) throws IOException; }
    interface Progress { void at(int percent); }
    static final String CAMERA = "http://10.5.5.9:8080";
    final String base; final Opener opener;
    int battery = -1; long freeKb = -1; boolean busy;

    GoProHttp(String base, Opener opener) { this.base = base; this.opener = opener; }

    private HttpURLConnection open(String path, int timeoutMs) throws IOException {
        HttpURLConnection c = (HttpURLConnection) opener.open(new URL(base + path));
        c.setConnectTimeout(5000); c.setReadTimeout(timeoutMs); c.setUseCaches(false); return c;
    }
    String get(String path) throws IOException {
        HttpURLConnection c = open(path, 8000);
        try {
            int code = c.getResponseCode(); if (code != 200) throw new IOException("GoPro answered " + code);
            try (InputStream in = c.getInputStream()) { ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[16384]; int n; while ((n = in.read(b)) > 0) o.write(b, 0, n); return new String(o.toByteArray(), StandardCharsets.UTF_8); }
        } finally { c.disconnect(); }
    }
    private void tryGet(String path) { try { get(path); } catch (IOException ignored) { /* not every model has every setting */ } }

    void refresh() throws IOException {
        try {
            JSONObject s = new JSONObject(get("/gopro/camera/state")).getJSONObject("status");
            busy = s.optInt("8", 0) != 0 || s.optInt("10", 0) != 0; battery = s.optInt("70", -1); freeKb = s.optLong("54", -1);
        } catch (org.json.JSONException e) { throw new IOException("Unexpected answer from the GoPro"); }
    }
    void keepAlive() throws IOException { get("/gopro/camera/keep_alive"); }
    String model() { try { JSONObject o = new JSONObject(get("/gopro/camera/info")); return (o.has("info") ? o.getJSONObject("info") : o).optString("model_name", "GoPro"); } catch (Exception e) { return "GoPro"; } }

    /** Video mode, 1080p, 60 fps, standard bit rate, 8-bit color, and stay awake. */
    void setUp() throws IOException, InterruptedException {
        waitIdle(20000);
        tryGet("/gopro/camera/analytics/set_client_info");
        tryGet("/gopro/camera/setting?setting=175&option=1"); waitIdle(8000);   // Pro controls: HERO11 "Easy" mode can lock the settings below
        tryGet("/gopro/camera/presets/set_group?id=1000"); waitIdle(8000);
        for (String s : new String[]{"59&option=0", "2&option=9", "3&option=5", "182&option=0", "183&option=0"}) { tryGet("/gopro/camera/setting?setting=" + s); waitIdle(8000); }
    }
    void waitIdle(long ms) throws IOException, InterruptedException {
        long end = System.currentTimeMillis() + ms; IOException last = null;
        do { try { refresh(); last = null; if (!busy) return; } catch (IOException e) { last = e; } Thread.sleep(200); } while (System.currentTimeMillis() < end);
        throw last != null ? last : new IOException("The GoPro is still busy");
    }

    private static class Media { final Set<String> names = new HashSet<>(); String newest; long time = Long.MIN_VALUE; }
    private Media media(Set<String> before) throws IOException {
        Media m = new Media();
        try {
            JSONArray dirs = new JSONObject(get("/gopro/media/list")).getJSONArray("media");
            for (int i = 0; i < dirs.length(); i++) {
                String d = dirs.getJSONObject(i).getString("d"); JSONArray fs = dirs.getJSONObject(i).getJSONArray("fs");
                for (int j = 0; j < fs.length(); j++) {
                    JSONObject f = fs.getJSONObject(j); String n = d + "/" + f.getString("n"); if (!n.toUpperCase(java.util.Locale.ROOT).endsWith(".MP4")) continue;
                    m.names.add(n); long t = f.optLong("cre", 0);
                    if (before != null && !before.contains(n) && t >= m.time) { m.time = t; m.newest = n; }
                }
            }
        } catch (org.json.JSONException e) { throw new IOException("Could not read the GoPro's video list"); }
        return m;
    }

    /** Films for the given time, then copies the new clip off the camera. */
    void film(long ms, File out, Runnable started, Runnable stopped, Progress progress) throws IOException, InterruptedException {
        waitIdle(10000);
        if (freeKb >= 0 && freeKb < 200_000) throw new IOException(freeKb == 0 ? "The GoPro has no memory card, or it is full" : "The GoPro's memory card is almost full");
        Set<String> before = media(null).names;
        get("/gopro/camera/shutter/start");
        try { started.run(); Thread.sleep(ms); } finally { stop(); }
        stopped.run(); waitIdle(20000);
        String clip = null;
        for (int i = 0; i < 15 && clip == null; i++) { clip = media(before).newest; if (clip == null) Thread.sleep(300); }
        if (clip == null) throw new IOException("The GoPro did not save a video. Check its memory card");
        for (int i = 0; ; i++) { try { download("/videos/DCIM/" + clip, out, progress); return; } catch (IOException e) { if (i == 2) throw e; Thread.sleep(700); } }
    }
    private void stop() throws IOException { for (int i = 0; ; i++) try { get("/gopro/camera/shutter/stop"); return; } catch (IOException e) { if (i == 3) throw e; } }

    private void download(String path, File out, Progress progress) throws IOException {
        HttpURLConnection c = open(path, 15000);
        try {
            if (c.getResponseCode() != 200) throw new IOException("The video could not be copied from the GoPro");
            long size = c.getContentLengthLong(), got = 0; int shown = -1;
            try (InputStream in = c.getInputStream(); OutputStream o = new FileOutputStream(out)) { byte[] b = new byte[1 << 17]; int n; while ((n = in.read(b)) > 0) { o.write(b, 0, n); got += n; int p = size > 0 ? (int) (got * 100 / size) : 50; if (p / 4 != shown) { shown = p / 4; progress.at(p); } } }
            if (size > 0 && got != size) throw new IOException("The copy from the GoPro was cut short");
        } finally { c.disconnect(); }
    }
}
