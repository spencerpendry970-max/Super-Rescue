package com.magnusflow.booth;

import java.io.*;
import java.net.*;

/** A tiny web server for the pretend GoPro. */
class MiniServer {
    interface Handler { void handle(Reply r) throws IOException; }
    static class Reply {
        final String path; private final OutputStream o; Reply(String p, OutputStream o) { path = p; this.o = o; }
        void send(int code, byte[] b, int howMuch) throws IOException { o.write(("HTTP/1.1 " + code + " X\r\nContent-Length: " + b.length + "\r\nConnection: close\r\n\r\n").getBytes()); o.write(b, 0, howMuch); o.flush(); }
    }
    final ServerSocket s = new ServerSocket(0, 50, InetAddress.getByName("127.0.0.1"));
    MiniServer(Handler h) throws IOException {
        Thread t = new Thread(() -> { while (!s.isClosed()) try (Socket c = s.accept()) {
            BufferedReader r = new BufferedReader(new InputStreamReader(c.getInputStream())); String first = r.readLine(), l; if (first == null) continue; while ((l = r.readLine()) != null && !l.isEmpty()) { }
            h.handle(new Reply(first.split(" ")[1], c.getOutputStream()));
        } catch (IOException ignored) { } }); t.setDaemon(true); t.start();
    }
}
