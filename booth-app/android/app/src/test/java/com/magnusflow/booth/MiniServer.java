package com.magnusflow.booth;

import java.io.*;
import java.net.*;
import java.util.*;

/** A tiny web server for the pretend GoPro and the pretend website. */
class MiniServer {
    interface Handler { void handle(Reply r) throws IOException; }
    static class Reply {
        final String path; final Map<String, String> head; final byte[] body; private final OutputStream o; Reply(String p, Map<String, String> h, byte[] b, OutputStream o) { path = p; head = h; body = b; this.o = o; }
        void send(int code, byte[] b, int howMuch) throws IOException { o.write(("HTTP/1.1 " + code + " X\r\nContent-Length: " + b.length + "\r\nConnection: close\r\n\r\n").getBytes()); o.write(b, 0, howMuch); o.flush(); }
    }
    final ServerSocket s = new ServerSocket(0, 50, InetAddress.getByName("127.0.0.1"));
    private static String line(InputStream in) throws IOException { StringBuilder b = new StringBuilder(); int c; while ((c = in.read()) >= 0 && c != '\n') if (c != '\r') b.append((char) c); return c < 0 && b.length() == 0 ? null : b.toString(); }
    MiniServer(Handler h) throws IOException {
        Thread t = new Thread(() -> { while (!s.isClosed()) try (Socket c = s.accept()) {
            InputStream in = new BufferedInputStream(c.getInputStream()); String first = line(in), l; if (first == null) continue; Map<String, String> head = new HashMap<>(); while ((l = line(in)) != null && !l.isEmpty()) { int i = l.indexOf(':'); head.put(l.substring(0, i).toLowerCase(Locale.ROOT), l.substring(i + 1).trim()); }
            byte[] body = in.readNBytes(Integer.parseInt(head.getOrDefault("content-length", "0"))); h.handle(new Reply(first.split(" ")[1], head, body, c.getOutputStream()));
        } catch (IOException ignored) { } }); t.setDaemon(true); t.start();
    }
}
