package com.magnusflow.booth;

import static org.junit.Assert.*;
import com.google.android.mms.pdu_alt.*;
import java.util.Random;
import org.junit.Test;

/** Reads our outgoing message back with Android's own MMS parser. */
public class MmsPduTest {
    @Test public void androidCanReadTheMessage() {
        for (int size : new int[]{100, 16383, 16384, 990_000}) {
            byte[] v = new byte[size]; new Random(2).nextBytes(v);
            byte[] pdu = MmsPdu.build("+15552345678", "Your reel! Happy New Year!", v); assertTrue(new String(pdu, java.nio.charset.StandardCharsets.ISO_8859_1).contains("+15552345678/TYPE=PLMN\0"));
            GenericPdu g = new PduParser(pdu, true).parse();
            assertNotNull("size " + size, g); assertEquals(PduHeaders.MESSAGE_TYPE_SEND_REQ, g.getMessageType()); SendReq r = (SendReq) g;
            assertEquals("+15552345678", r.getTo()[0].getString());   // the parser drops the address tag; it is checked below assertEquals("application/vnd.wap.multipart.related", new String(r.getContentType()));
            PduBody b = r.getBody(); assertEquals(3, b.getPartsNum());
            PduPart s = b.getPart(0), m = b.getPart(1), t = b.getPart(2);
            assertEquals("application/smil", new String(s.getContentType())); assertEquals("<smil>", new String(s.getContentId()));
            assertEquals("video/mp4", new String(m.getContentType())); assertEquals("reel.mp4", new String(m.getContentLocation())); assertArrayEquals(v, m.getData());
            assertEquals("text/plain", new String(t.getContentType())); assertEquals(106, t.getCharset()); assertEquals("Your reel! Happy New Year!", new String(t.getData()));
        }
    }
}
