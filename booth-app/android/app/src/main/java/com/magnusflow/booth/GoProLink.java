package com.magnusflow.booth;

import android.annotation.SuppressLint;
import android.bluetooth.*;
import android.bluetooth.le.*;
import android.content.*;
import android.net.*;
import android.net.wifi.WifiManager;
import android.net.wifi.WifiNetworkSpecifier;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.os.ParcelUuid;
import androidx.core.content.ContextCompat;
import java.io.File;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;

/** Finds the GoPro over Bluetooth, asks it for its Wi-Fi name and password, then joins that Wi-Fi just for this app (texts keep using cellular). */
@SuppressLint("MissingPermission")
class GoProLink {
    interface Listener { void state(String state, String msg, int battery, String warn); }
    private static UUID gp(String n) { return UUID.fromString("b5f9" + n + "-aa8d-11e3-9046-0002a5d5c51b"); }
    private static final ParcelUuid SERVICE = ParcelUuid.fromString("0000fea6-0000-1000-8000-00805f9b34fb");
    private static final UUID SSID = gp("0002"), PASS = gp("0003"), CMD = gp("0072"), CMD_RSP = gp("0073"), NET = gp("0091"), CCC = UUID.fromString("00002902-0000-1000-8000-00805f9b34fb");

    private final Context c; private final Listener out; private final ConnectivityManager cm;
    private final ExecutorService work = Executors.newSingleThreadExecutor(); private final Handler ui = new Handler(Looper.getMainLooper());
    private volatile int session; private volatile BluetoothGatt gatt; private volatile GoProHttp http; private ConnectivityManager.NetworkCallback wifi; private volatile String model = "GoPro"; private volatile boolean filming;

    GoProLink(Context c, Listener out) { this.c = c; this.out = out; cm = c.getSystemService(ConnectivityManager.class); }
    private void say(String s, String m) { out.state(s, m, http == null ? -1 : http.battery, ""); }
    private void check(int s) throws IOException { if (s != session) throw new CancellationException(); }

    void connect() { start(null, null); }
    /** Let go of the camera, which lets the tablet go back to its normal Wi-Fi. */
    void leave() { session++; drop(); say("off", "GoPro disconnected. Tap Connect when you are ready to film"); }
    void join(String ssid, String pass) { start(ssid, pass); }
    private void start(String ssid, String pass) {
        int s = ++session; drop();
        work.execute(() -> {
            try {
                String[] w = ssid != null ? new String[]{ssid, pass} : bluetooth(s);
                check(s); say("wifi", "Joining the GoPro's Wi-Fi. Tap Connect if Android asks"); wifi(s, w[0], w[1]);
            } catch (CancellationException ignored) { } catch (Exception e) { if (s == session) { closeGatt(); say("error", e.getMessage() == null ? "Could not connect to the GoPro" : e.getMessage()); } }
        });
    }

    // ---- Bluetooth: each step waits for the camera's answer
    private final Mailbox mail = new Mailbox();
    private Object[] await(String what, long ms, String problem) throws IOException, InterruptedException { Object[] a = mail.poll(what, ms, problem); if (a == null) throw new IOException(problem); return a; }
    private final BluetoothGattCallback cb = new BluetoothGattCallback() {
        @Override public void onConnectionStateChange(BluetoothGatt g, int st, int now) { if (gatt != null && g != gatt) return; if (now == BluetoothProfile.STATE_CONNECTED) mail.add("link", st, null); else if (now == BluetoothProfile.STATE_DISCONNECTED) mail.lost(); }
        @Override public void onServicesDiscovered(BluetoothGatt g, int st) { mail.add("services", st, null); }
        @Override public void onCharacteristicRead(BluetoothGatt g, BluetoothGattCharacteristic ch, int st) { mail.add("read", st, ch.getValue()); }
        @Override public void onCharacteristicWrite(BluetoothGatt g, BluetoothGattCharacteristic ch, int st) { mail.add("write", st, null); }
        @Override public void onDescriptorWrite(BluetoothGatt g, BluetoothGattDescriptor d, int st) { mail.add("notify", st, null); }
        @Override public void onCharacteristicChanged(BluetoothGatt g, BluetoothGattCharacteristic ch) { if (CMD_RSP.equals(ch.getUuid())) mail.add("reply", 0, ch.getValue()); }
    };
    private static BluetoothGattCharacteristic find(BluetoothGatt g, UUID u) throws IOException { for (BluetoothGattService s : g.getServices()) { BluetoothGattCharacteristic x = s.getCharacteristic(u); if (x != null) return x; } throw new IOException("This GoPro is not supported. The booth needs a HERO9 Black or newer"); }

    private String[] bluetooth(int s) throws Exception {
        BluetoothManager bm = c.getSystemService(BluetoothManager.class); BluetoothAdapter ad = bm == null ? null : bm.getAdapter();
        if (ad == null || !ad.isEnabled()) throw new IOException("Turn on Bluetooth, then tap Connect");
        if (!c.getSystemService(WifiManager.class).isWifiEnabled()) throw new IOException("Turn on Wi-Fi, then tap Connect");
        say("searching", "Looking for your GoPro. Keep it on and close by"); mail.reset();
        BluetoothLeScanner sc = ad.getBluetoothLeScanner(); LinkedBlockingQueue<BluetoothDevice> found = new LinkedBlockingQueue<>();
        ScanCallback scan = new ScanCallback() { @Override public void onScanResult(int t, ScanResult r) { found.offer(r.getDevice()); } };
        sc.startScan(Collections.singletonList(new ScanFilter.Builder().setServiceUuid(SERVICE).build()), new ScanSettings.Builder().setScanMode(ScanSettings.SCAN_MODE_LOW_LATENCY).build(), scan);
        BluetoothDevice d; try { d = found.poll(20, TimeUnit.SECONDS); } finally { try { sc.stopScan(scan); } catch (Exception ignored) { } }
        check(s); if (d == null) throw new IOException("No GoPro found. Turn it on. The first time, also choose Connections, then Connect Device (or Quik App) on the camera");
        say("pairing", "Found " + (d.getName() == null ? "your GoPro" : d.getName()) + ". Tap Pair if Android asks");
        String lost = "The GoPro dropped the connection. On the camera choose Connections, then Connect Device (or Quik App), and tap Connect again";
        for (int i = 0; ; i++) { gatt = d.connectGatt(c, false, cb, BluetoothDevice.TRANSPORT_LE); try { await("link", 12000, lost); break; } catch (IOException e) { closeGatt(); check(s); if (i == 2) throw e; Thread.sleep(600); mail.reset(); } }
        BluetoothGatt g = gatt; if (g == null) throw new CancellationException();
        if (d.getBondState() != BluetoothDevice.BOND_BONDED) { d.createBond(); long end = System.currentTimeMillis() + 30000; while (d.getBondState() != BluetoothDevice.BOND_BONDED) { check(s); if (System.currentTimeMillis() > end) throw new IOException(lost); Thread.sleep(200); } Thread.sleep(500); }
        g.discoverServices(); await("services", 12000, lost);
        String ssid = read(g, SSID, lost), pass = read(g, PASS, lost);
        BluetoothGattCharacteristic rsp = find(g, CMD_RSP); g.setCharacteristicNotification(rsp, true); BluetoothGattDescriptor dd = rsp.getDescriptor(CCC);
        for (int i = 0; dd != null && i < 3; i++) { mail.clear("notify"); dd.setValue(BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE); if (g.writeDescriptor(dd)) { Object[] a = mail.poll("notify", 5000, lost); if (a != null && (int) a[0] == 0) break; } Thread.sleep(500); }
        try { byte[] n = "Magnus Flow".getBytes(StandardCharsets.UTF_8), m = new byte[7 + n.length]; m[0] = (byte) (6 + n.length); m[1] = 3; m[2] = 1; m[3] = 8; m[4] = 1; m[5] = 0x12; m[6] = (byte) n.length; System.arraycopy(n, 0, m, 7, n.length); write(g, NET, m, lost); } catch (IOException ignored) { /* only closes the camera's pairing screen */ }
        say("pairing", "Turning on the GoPro's Wi-Fi"); boolean on = false;
        for (int i = 0; i < 3 && !on; i++) {
            check(s); mail.clear("reply"); write(g, CMD, new byte[]{3, 0x17, 1, 1}, lost); Object[] a;
            while (!on && (a = mail.poll("reply", 4000, lost)) != null) { byte[] r = (byte[]) a[1]; if (r != null && r.length > 2 && r[1] == 0x17) { if (r[2] == 0) on = true; else break; } }
        }
        // Even without an answer the Wi-Fi is often on, so carry on: joining it is the real test.
        Thread.sleep(1500); return new String[]{ssid, pass};
    }
    private String read(BluetoothGatt g, UUID u, String lost) throws Exception {
        for (int i = 0; i < 5; i++) { mail.clear("read"); if (g.readCharacteristic(find(g, u))) { Object[] a = mail.poll("read", 6000, lost); if (a != null && (int) a[0] == 0 && a[1] != null) return new String((byte[]) a[1], StandardCharsets.UTF_8).replace("\0", "").trim(); } Thread.sleep(700); }
        throw new IOException(lost);
    }
    private void write(BluetoothGatt g, UUID u, byte[] v, String lost) throws Exception {
        BluetoothGattCharacteristic x = find(g, u); x.setWriteType(BluetoothGattCharacteristic.WRITE_TYPE_DEFAULT); x.setValue(v);
        for (int i = 0; i < 4; i++) { mail.clear("write"); if (g.writeCharacteristic(x)) { Object[] a = mail.poll("write", 5000, lost); if (a != null && (int) a[0] == 0) return; } Thread.sleep(400); }
        throw new IOException("The GoPro did not accept a command. Turn it off and on, then tap Connect");
    }
    private void closeGatt() { BluetoothGatt g = gatt; gatt = null; if (g != null) { g.disconnect(); g.close(); } }

    // ---- Wi-Fi
    private void wifi(int s, String ssid, String pass) {
        NetworkRequest q = new NetworkRequest.Builder().addTransportType(NetworkCapabilities.TRANSPORT_WIFI).removeCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
            .setNetworkSpecifier(new WifiNetworkSpecifier.Builder().setSsid(ssid).setWpa2Passphrase(pass).build()).build();
        ConnectivityManager.NetworkCallback n = new ConnectivityManager.NetworkCallback() {
            @Override public void onAvailable(Network net) { if (s == session) work.execute(() -> ready(s, net)); }
            @Override public void onLost(Network net) { if (s == session) { http = null; say("error", "The GoPro's Wi-Fi dropped. Check the camera is on, then tap Connect"); ui.post(() -> { if (s == session) { session++; drop(); } }); } }
            @Override public void onUnavailable() { if (s == session) { closeGatt(); say("error", "Could not join the GoPro's Wi-Fi. Tap Connect to try again"); } }
        };
        wifi = n; cm.requestNetwork(q, n, 60000);
    }
    private void ready(int s, Network net) {
        try {
            say("wifi", "Getting the GoPro ready"); GoProHttp h = new GoProHttp(GoProHttp.CAMERA, net::openConnection); IOException last = null;
            for (int i = 0; i < 10; i++) try { h.refresh(); last = null; break; } catch (IOException e) { last = e; Thread.sleep(500); }
            if (last != null) throw last; h.setUp(); model = h.model(); check(s); http = h; tell(h); ui.postDelayed(() -> beat(s, 0), 3000);
        } catch (CancellationException | InterruptedException ignored) { } catch (Exception e) { if (s == session) say("error", "The GoPro is not answering: " + e.getMessage()); }
    }
    private void tell(GoProHttp h) { out.state("ready", model + " connected", h.battery, h.freeKb >= 0 && h.freeKb < 1_000_000 ? "memory card nearly full" : ""); }
    private void beat(int s, int misses) {                                                        // the camera falls asleep without this
        GoProHttp h = http; if (s != session || h == null) return; if (filming) { ui.postDelayed(() -> beat(s, 0), 3000); return; }
        work.execute(() -> {
            int m = misses; try { h.keepAlive(); h.refresh(); if (s == session) tell(h); m = 0; } catch (IOException e) { m++; }
            if (s != session) return; int mm = m;
            if (m > 3) { http = null; say("error", "The GoPro stopped answering. Check it is on, then tap Connect"); } else ui.postDelayed(() -> beat(s, mm), 3000);
        });
    }

    void film(long ms, File out, Runnable started, Runnable stopped, GoProHttp.Progress p, Runnable ok, java.util.function.Consumer<String> bad) {
        filming = true;
        work.execute(() -> { try { GoProHttp h = http; if (h == null) throw new IOException("The GoPro is not connected"); h.film(ms, out, started, stopped, p); ok.run(); } catch (Exception e) { bad.accept(e.getMessage() == null ? "Filming failed" : e.getMessage()); } finally { filming = false; } });
    }
    private void drop() { http = null; ConnectivityManager.NetworkCallback n = wifi; wifi = null; if (n != null) try { cm.unregisterNetworkCallback(n); } catch (IllegalArgumentException ignored) { } closeGatt(); }
    void close() { session++; drop(); work.shutdownNow(); }
}
