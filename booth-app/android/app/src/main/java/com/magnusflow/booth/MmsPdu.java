package com.magnusflow.booth;

import java.io.ByteArrayOutputStream;
import java.nio.charset.StandardCharsets;

/** Builds one outgoing picture/video message (MMS M-Send.req) with a short text and an MP4. */
final class MmsPdu {
    private final ByteArrayOutputStream o = new ByteArrayOutputStream();
    private void b(int... v) { for (int x : v) o.write(x); }
    private void raw(byte[] v) { o.write(v, 0, v.length); }
    private void str(String s) { raw(s.getBytes(StandardCharsets.US_ASCII)); b(0); }
    private void uint(long v) { int n = 1; while (v >> (7 * n) != 0) n++; while (--n >= 0) b((int) (v >> (7 * n) & 0x7f) | (n > 0 ? 0x80 : 0)); }
    private void len(int v) { if (v < 31) b(v); else { b(31); uint(v); } }

    static byte[] build(String to, String text, byte[] video) {
        MmsPdu m = new MmsPdu();
        m.b(0x8C, 0x80, 0x98); m.str("T" + Long.toHexString(System.nanoTime()));  // send request, transaction id
        m.b(0x8D, 0x92, 0x89, 1, 0x81, 0x97); m.str(to + "/TYPE=PLMN");           // version 1.2, from = this phone, to
        m.b(0x8A, 0x80, 0x8F, 0x81, 0x86, 0x81, 0x90, 0x81, 0x84);                // personal, normal priority, no receipts
        MmsPdu t = new MmsPdu(); t.b(0xB3, 0x8A); t.str("<smil>"); t.b(0x89); t.str("application/smil");
        m.len(t.o.size()); m.raw(t.o.toByteArray());
        m.uint(3);
        String smil = "<smil><head><layout><root-layout/><region id=\"Image\" top=\"0\" left=\"0\" height=\"80%\" width=\"100%\" fit=\"meet\"/><region id=\"Text\" top=\"80%\" left=\"0\" height=\"20%\" width=\"100%\"/></layout></head><body><par dur=\"5000ms\"><video src=\"reel.mp4\" region=\"Image\"/><text src=\"text.txt\" region=\"Text\"/></par></body></smil>";
        m.part("application/smil", false, "smil", "smil.xml", smil.getBytes(StandardCharsets.UTF_8));
        m.part("video/mp4", false, "reel", "reel.mp4", video);
        m.part("text/plain", true, "text", "text.txt", text.getBytes(StandardCharsets.UTF_8));
        return m.o.toByteArray();
    }
    private void part(String type, boolean utf8, String id, String name, byte[] data) {
        MmsPdu c = new MmsPdu(); c.str(type); if (utf8) c.b(0x81, 0xEA); c.b(0x85); c.str(name);   // type; charset; name
        MmsPdu h = new MmsPdu(); h.len(c.o.size()); h.raw(c.o.toByteArray()); h.b(0xC0, '"'); h.str("<" + id + ">"); h.b(0x8E); h.str(name);
        uint(h.o.size()); uint(data.length); raw(h.o.toByteArray()); raw(data);
    }
}
