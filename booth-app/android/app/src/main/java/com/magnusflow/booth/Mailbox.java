package com.magnusflow.booth;

import java.io.IOException;
import java.util.*;

/** Holds the camera's Bluetooth answers until someone asks for them. They can arrive in any order, so nothing is thrown away early. */
class Mailbox {
    private final Map<String, ArrayDeque<Object[]>> box = new HashMap<>(); private boolean lost;
    synchronized void add(String kind, int status, byte[] value) { box.computeIfAbsent(kind, k -> new ArrayDeque<>()).add(new Object[]{status, value == null ? null : value.clone()}); notifyAll(); }
    synchronized void lost() { lost = true; notifyAll(); }
    synchronized void reset() { box.clear(); lost = false; }
    synchronized void clear(String kind) { box.remove(kind); }
    /** Returns {status, value}, or null if nothing came in time. */
    synchronized Object[] poll(String kind, long ms, String ifLost) throws IOException, InterruptedException {
        long end = System.nanoTime() + ms * 1_000_000L;
        while (true) {
            ArrayDeque<Object[]> q = box.get(kind); if (q != null && !q.isEmpty()) return q.remove();
            if (lost) throw new IOException(ifLost);
            long left = (end - System.nanoTime()) / 1_000_000L; if (left <= 0) return null; wait(left);
        }
    }
}
