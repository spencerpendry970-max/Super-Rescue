package com.magnusflow.booth;

import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;

/** Puts finished reels online, one at a time. A small note is kept beside each waiting reel, so nothing is lost if the signal drops or the app closes. */
class Uploader {
    interface Listener { void state(String id, String state, String msg); }
    private final File dir; private final String site, key; private final long[] waits; private final Listener out;
    private Thread worker; private boolean closed, kicked;
    Uploader(File dir, String site, String key, long[] waits, Listener out) { this.dir = dir; this.site = site; this.key = key; this.waits = waits; this.out = out; }

    private File note(String id) { return new File(dir, id + ".up"); }
    private File video(String id) { return new File(dir, id + "-full.mp4"); }
    synchronized void add(String id, String code) throws IOException {
        if (!code.matches("[A-Za-z0-9]{12}")) throw new IOException("Bad code");
        File t = new File(dir, id + ".tmp"); Files.write(t.toPath(), code.getBytes(StandardCharsets.US_ASCII)); Files.move(t.toPath(), note(id).toPath(), StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE); kick();
    }
    synchronized void remove(String id) { note(id).delete(); }
    /** Try again right now. Also starts the queue when the app opens. */
    synchronized void kick() { kicked = true; if (worker == null && !closed) { worker = new Thread(this::run, "uploads"); worker.start(); } notifyAll(); }
    synchronized void close() { closed = true; notifyAll(); }

    private List<File> waiting() { File[] f = dir.listFiles((d, n) -> n.endsWith(".up")); if (f == null) return new ArrayList<>(); Arrays.sort(f); return Arrays.asList(f); }
    private void run() {
        int fails = 0;
        while (true) {
            synchronized (this) { if (closed) return; kicked = false; }
            boolean ok = true;
            for (File n : waiting()) {
                String id = n.getName().replace(".up", "");
                try {
                    String code = new String(Files.readAllBytes(n.toPath()), StandardCharsets.US_ASCII); if (!video(id).exists()) { n.delete(); continue; }
                    out.state(id, "sending", ""); send(video(id), code); n.delete(); out.state(id, "online", ""); fails = 0;
                } catch (NoSuchFileException | FileNotFoundException gone) { n.delete();
                } catch (Refused e) { ok = false; out.state(id, "waiting", e.getMessage()); if (!e.justThisOne) break;
                } catch (Exception e) { ok = false; out.state(id, "waiting", "No internet right now"); break; }
                synchronized (this) { if (closed) return; }
            }
            synchronized (this) {
                if (closed) return; if (kicked) continue;
                if (ok) { if (waiting().isEmpty()) { worker = null; return; } continue; }
                try { wait(waits[Math.min(fails++, waits.length - 1)]); } catch (InterruptedException e) { return; }
            }
        }
    }
    private static class Refused extends IOException { final boolean justThisOne; Refused(String m, boolean one) { super(m); justThisOne = one; } }
    private void send(File f, String code) throws Exception {
        byte[] b = Files.readAllBytes(f.toPath()); StringBuilder sha = new StringBuilder(); for (byte x : MessageDigest.getInstance("SHA-256").digest(b)) sha.append(String.format(Locale.ROOT, "%02x", x));
        HttpURLConnection c = (HttpURLConnection) new URL(site + "/wp-json/magnus-booth/v1/reel/" + code).openConnection();
        try {
            c.setConnectTimeout(15000); c.setReadTimeout(60000); c.setInstanceFollowRedirects(false); c.setRequestMethod("POST"); c.setDoOutput(true); c.setFixedLengthStreamingMode(b.length);
            c.setRequestProperty("Content-Type", "video/mp4"); c.setRequestProperty("X-Booth-Key", key); c.setRequestProperty("X-Reel-Sha256", sha.toString());
            try (OutputStream o = c.getOutputStream()) { for (int i = 0; i < b.length; i += 65536) o.write(b, i, Math.min(65536, b.length - i)); }
            int r = c.getResponseCode(); if (r == 200) { try (InputStream in = c.getInputStream()) { ByteArrayOutputStream s = new ByteArrayOutputStream(); byte[] q = new byte[1024]; int n; while ((n = in.read(q)) > 0 && s.size() < 4096) s.write(q, 0, n); if (s.toString("UTF-8").contains("\"ok\":true")) return; } throw new Refused("The Wi-Fi may need you to sign in", false); }
            throw new Refused("The website did not accept it (code " + r + ")", r == 413 || r == 422);
        } finally { c.disconnect(); }
    }
}
