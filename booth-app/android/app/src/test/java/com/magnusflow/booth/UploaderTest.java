package com.magnusflow.booth;

import static org.junit.Assert.*;
import java.io.File;
import java.nio.file.Files;
import java.util.*;
import java.util.concurrent.*;
import org.junit.*;
import org.junit.rules.TemporaryFolder;

public class UploaderTest {
    @Rule public TemporaryFolder tmp = new TemporaryFolder();
    final BlockingQueue<String> events = new LinkedBlockingQueue<>(); final Map<String, byte[]> online = new ConcurrentHashMap<>(); final Queue<Integer> answers = new ConcurrentLinkedQueue<>();
    MiniServer web() throws Exception { return new MiniServer(r -> { Integer a = answers.poll(); if (a != null && a == 0) return; if (a == null || a == 200) { assertEquals("k", r.head.get("x-booth-key")); assertEquals(64, r.head.get("x-reel-sha256").length()); online.put(r.path, r.body); r.send(200, "{\"ok\":true}".getBytes(), 11); } else if (a == 299) r.send(200, "<html>sign in".getBytes(), 13); else r.send(a, new byte[0], 0); }); }
    Uploader up(MiniServer s, long... waits) { return new Uploader(tmp.getRoot(), "http://127.0.0.1:" + s.s.getLocalPort(), "k", waits, (i, st, m) -> events.add(i + " " + st)); }
    byte[] reel(String id, int n) throws Exception { byte[] b = new byte[n]; new Random(n).nextBytes(b); Files.write(new File(tmp.getRoot(), id + "-full.mp4").toPath(), b); return b; }
    void until(String want) throws Exception { String e; while ((e = events.poll(8, TimeUnit.SECONDS)) != null) if (e.equals(want)) return; fail("never saw " + want); }
    static final String P = "/wp-json/magnus-booth/v1/reel/";

    @Test public void retriesAfterADropAndAWifiSignInPage() throws Exception { answers.addAll(Arrays.asList(0, 503, 299)); byte[] b = reel("mf1", 300000); Uploader u = up(web(), 20); u.add("mf1", "abcdefABCDEF"); until("mf1 waiting"); until("mf1 online"); assertArrayEquals(b, online.get(P + "abcdefABCDEF")); assertFalse(new File(tmp.getRoot(), "mf1.up").exists()); }
    @Test public void picksUpWaitingReelsWhenTheAppReopens() throws Exception {
        MiniServer dead = new MiniServer(r -> { }); byte[] a = reel("mf1", 1000), b = reel("mf2", 2000); Uploader u = up(dead, 60000); u.add("mf1", "aaaaaaaaaaaa"); u.add("mf2", "bbbbbbbbbbbb"); until("mf1 waiting"); u.close(); events.clear();
        up(web(), 20).kick(); until("mf2 online"); assertArrayEquals(a, online.get(P + "aaaaaaaaaaaa")); assertArrayEquals(b, online.get(P + "bbbbbbbbbbbb"));
    }
    @Test public void oneBadReelDoesNotHoldUpTheRest() throws Exception { answers.add(422); reel("mf1", 10); reel("mf2", 20); Files.write(new File(tmp.getRoot(), "mf1.up").toPath(), "aaaaaaaaaaaa".getBytes()); Files.write(new File(tmp.getRoot(), "mf2.up").toPath(), "bbbbbbbbbbbb".getBytes()); Uploader u = up(web(), 60000); u.kick(); until("mf2 online"); u.close(); }
    @Test public void refilmedReelReplacesTheOldOneAtTheSameLink() throws Exception { Uploader u = up(web(), 20); reel("mf1", 10); u.add("mf1", "aaaaaaaaaaaa"); until("mf1 online"); byte[] b = reel("mf2", 20); u.add("mf2", "aaaaaaaaaaaa"); until("mf2 online"); assertArrayEquals(b, online.get(P + "aaaaaaaaaaaa")); }
    @Test public void retryNowDoesNotWait() throws Exception { answers.add(503); reel("mf1", 10); Uploader u = up(web(), 600000); u.add("mf1", "aaaaaaaaaaaa"); until("mf1 waiting"); Thread.sleep(100); u.kick(); until("mf1 online"); }
}
