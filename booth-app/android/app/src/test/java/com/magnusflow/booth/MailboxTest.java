package com.magnusflow.booth;

import static org.junit.Assert.*;
import java.io.IOException;
import org.junit.Test;

public class MailboxTest {
    @Test public void keepsAReplyThatBeatsTheWriteConfirmation() throws Exception {      // what a real HERO11 did
        Mailbox m = new Mailbox(); byte[] r = {2, 0x17, 0}; m.add("reply", 0, r); r[1] = 9; m.add("write", 0, null);
        assertNotNull(m.poll("write", 50, "x")); assertArrayEquals(new byte[]{2, 0x17, 0}, (byte[]) m.poll("reply", 50, "x")[1]);
    }
    @Test public void waitsForALateAnswerAndTimesOutQuietly() throws Exception {
        Mailbox m = new Mailbox(); assertNull(m.poll("reply", 30, "x")); new Thread(() -> { try { Thread.sleep(60); } catch (InterruptedException ignored) { } m.add("reply", 5, null); }).start(); assertEquals(5, m.poll("reply", 2000, "x")[0]);
    }
    @Test public void saysWhenTheCameraDropsOff() throws Exception { Mailbox m = new Mailbox(); m.lost(); try { m.poll("link", 1000, "gone"); fail(); } catch (IOException e) { assertEquals("gone", e.getMessage()); } m.reset(); assertNull(m.poll("link", 10, "gone")); }
}
