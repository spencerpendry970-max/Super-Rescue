package com.magnusflow.booth;

import static org.junit.Assert.*;
import java.io.*;
import java.net.*;
import java.nio.file.Files;
import java.util.*;
import org.junit.*;

/** Runs the real camera code against a pretend GoPro that behaves like the official docs describe. */
public class GoProHttpTest {
    MiniServer srv; GoProHttp cam; File out; final List<String> log = Collections.synchronizedList(new ArrayList<>());
    volatile boolean encoding, saves = true; volatile long busyUntil; volatile int cutShort; volatile long free = 9_000_000; volatile int clips = 1;
    final byte[] video = new byte[3_000_000];

    @Before public void up() throws Exception {
        new Random(1).nextBytes(video); out = File.createTempFile("clip", ".mp4");
        srv = new MiniServer(this::serve);
        cam = new GoProHttp("http://127.0.0.1:" + srv.s.getLocalPort(), u -> u.openConnection(Proxy.NO_PROXY));
    }
    @After public void down() throws IOException { srv.s.close(); out.delete(); }

    void serve(MiniServer.Reply x) throws IOException {
        String p = x.path; if (!p.endsWith("state") && !p.endsWith("list")) log.add(p);
        boolean busy = encoding || System.currentTimeMillis() < busyUntil; int code = 200; byte[] b = "{}".getBytes();
        if (p.equals("/gopro/camera/state")) b = ("{\"status\":{\"8\":" + (busy ? 1 : 0) + ",\"10\":" + (encoding ? 1 : 0) + ",\"70\":77,\"54\":" + free + "},\"settings\":{}}").getBytes();
        else if (p.equals("/gopro/camera/info")) b = "{\"model_name\":\"HERO12 Black\"}".getBytes();
        else if (p.equals("/gopro/camera/shutter/start")) encoding = true;
        else if (p.equals("/gopro/camera/shutter/stop")) { encoding = false; busyUntil = System.currentTimeMillis() + 400; if (saves) clips++; }
        else if (p.contains("setting=59")) code = 403;                                    // some models refuse some settings
        else if (busy) code = 503;
        else if (p.equals("/gopro/media/list")) { StringBuilder f = new StringBuilder("{\"n\":\"GOPR0001.JPG\",\"cre\":\"99999\"}"); for (int i = 1; i <= clips; i++) f.append(",{\"n\":\"GX01000").append(i).append(".MP4\",\"cre\":\"").append(1000 + i).append("\"}"); b = ("{\"id\":\"1\",\"media\":[{\"d\":\"100GOPRO\",\"fs\":[" + f + "]}]}").getBytes(); }
        else if (p.startsWith("/videos/")) { b = video; if (cutShort-- > 0) { x.send(200, b, 1000); return; } }
        x.send(code, b, b.length);
    }
    final List<String> steps = new ArrayList<>();
    void film() throws Exception { cam.film(300, out, () -> steps.add("started"), () -> steps.add("stopped"), p -> { if (!steps.contains("copy")) steps.add("copy"); }); }

    @Test public void setsUpVideoModeAndCarriesOnWhenASettingIsRefused() throws Exception {
        cam.setUp(); assertTrue(log.indexOf("/gopro/camera/setting?setting=175&option=1") >= 0 && log.indexOf("/gopro/camera/setting?setting=175&option=1") < log.indexOf("/gopro/camera/setting?setting=2&option=9")); assertTrue(log.contains("/gopro/camera/setting?setting=183&option=0")); assertTrue(log.contains("/gopro/camera/presets/set_group?id=1000")); assertTrue(log.contains("/gopro/camera/setting?setting=2&option=9")); assertTrue(log.contains("/gopro/camera/setting?setting=3&option=5"));
        assertEquals("HERO12 Black", cam.model()); assertEquals(77, cam.battery);
    }
    @Test public void filmsAndCopiesTheNewClipOnly() throws Exception { clips = 3; film(); assertArrayEquals(video, Files.readAllBytes(out.toPath())); assertTrue(log.contains("/videos/DCIM/100GOPRO/GX010004.MP4")); assertEquals(Arrays.asList("started", "stopped", "copy"), steps); }
    @Test public void retriesACopyThatIsCutOff() throws Exception { cutShort = 1; film(); assertArrayEquals(video, Files.readAllBytes(out.toPath())); }
    @Test public void neverHandsOverAnOldClip() throws Exception { saves = false; try { film(); fail(); } catch (IOException e) { assertTrue(e.getMessage().contains("did not save")); } }
    @Test public void refusesAFullCardBeforeFilming() throws Exception { free = 0; try { film(); fail(); } catch (IOException e) { assertTrue(e.getMessage().contains("memory card")); } assertFalse(log.contains("/gopro/camera/shutter/start")); }
}
