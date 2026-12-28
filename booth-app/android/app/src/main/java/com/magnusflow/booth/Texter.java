package com.magnusflow.booth;

import android.Manifest;
import android.app.Activity;
import android.app.PendingIntent;
import android.content.*;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Bundle;
import android.provider.Telephony;
import android.telephony.SmsManager;
import android.telephony.SubscriptionManager;
import android.telephony.TelephonyManager;
import androidx.core.content.ContextCompat;
import androidx.core.content.FileProvider;
import org.json.JSONObject;
import java.io.File;
import java.io.FileOutputStream;
import java.nio.file.Files;

/** Sends the reel as a normal video text from this device's own phone number. */
class Texter {
    interface Done { void done(String id, boolean ok, String msg); }
    static final String SENT = "com.magnusflow.booth.SENT", FILES = "com.magnusflow.booth.files";
    final Activity a; final Done done;
    private final BroadcastReceiver sent = new BroadcastReceiver() {
        @Override public void onReceive(Context c, Intent i) {
            String id = i.getStringExtra("id"); if (id == null) return; new File(a.getCacheDir(), "mms/" + id + ".pdu").delete();
            int r = getResultCode(); done.done(id, r == Activity.RESULT_OK, r == Activity.RESULT_OK ? "" : why(r));
        }
    };
    Texter(Activity a, Done done) { this.a = a; this.done = done; ContextCompat.registerReceiver(a, sent, new IntentFilter(SENT), ContextCompat.RECEIVER_NOT_EXPORTED); }
    void close() { a.unregisterReceiver(sent); }

    private static String why(int r) {
        switch (r) {
            case SmsManager.MMS_ERROR_UNABLE_CONNECT_MMS: case SmsManager.MMS_ERROR_NO_DATA_NETWORK: case SmsManager.MMS_ERROR_RETRY: return "No cell signal, or mobile data is off";
            case SmsManager.MMS_ERROR_HTTP_FAILURE: return "Your phone carrier refused the message";
            case SmsManager.MMS_ERROR_INVALID_APN: case SmsManager.MMS_ERROR_CONFIGURATION_ERROR: return "This device's plan is not set up for picture messages";
            default: return "The message did not go through (code " + r + ")";
        }
    }
    private static String simName(int st) {
        switch (st) { case TelephonyManager.SIM_STATE_READY: return "ready"; case TelephonyManager.SIM_STATE_ABSENT: return "empty"; case TelephonyManager.SIM_STATE_PIN_REQUIRED: case TelephonyManager.SIM_STATE_PUK_REQUIRED: return "locked"; default: return "not active (" + st + ")"; }
    }
    private int slots(TelephonyManager t) { return Math.max(1, android.os.Build.VERSION.SDK_INT >= 30 ? t.getActiveModemCount() : t.getPhoneCount()); }
    /** The line to text from: Android's chosen texting SIM, or else the first working one. The SIM or eSIM can be in any slot. */
    private int line() {
        int sub = SubscriptionManager.getDefaultSmsSubscriptionId(); if (SubscriptionManager.isValidSubscriptionId(sub)) return sub;
        TelephonyManager t = a.getSystemService(TelephonyManager.class); SubscriptionManager sm = a.getSystemService(SubscriptionManager.class); if (t == null || sm == null) return SubscriptionManager.INVALID_SUBSCRIPTION_ID;
        for (int i = 0; i < slots(t); i++) { int[] ids = sm.getSubscriptionIds(i); if (ids != null && ids.length > 0 && SubscriptionManager.isValidSubscriptionId(ids[0])) return ids[0]; }
        return SubscriptionManager.INVALID_SUBSCRIPTION_ID;
    }
    private SmsManager sms() {
        int sub = line(); SmsManager m = android.os.Build.VERSION.SDK_INT >= 31 ? a.getSystemService(SmsManager.class) : SmsManager.getDefault();
        if (sub == SubscriptionManager.INVALID_SUBSCRIPTION_ID || m == null) return m;
        return android.os.Build.VERSION.SDK_INT >= 31 ? m.createForSubscriptionId(sub) : SmsManager.getSmsManagerForSubscriptionId(sub);
    }
    JSONObject state() throws Exception {
        TelephonyManager t = a.getSystemService(TelephonyManager.class); boolean sim = false; StringBuilder seen = new StringBuilder();
        try { sim = SubscriptionManager.isValidSubscriptionId(line()); } catch (RuntimeException ignored) { }
        if (t == null) seen.append("no phone service"); else for (int i = 0; i < slots(t); i++) { int st = t.getSimState(i); sim |= st == TelephonyManager.SIM_STATE_READY; seen.append(i > 0 ? ", " : "").append("SIM ").append(i + 1).append(' ').append(simName(st)); }
        boolean allowed = ContextCompat.checkSelfPermission(a, Manifest.permission.SEND_SMS) == PackageManager.PERMISSION_GRANTED; int max = 1_000_000;
        if (sim) try { Bundle b = sms().getCarrierConfigValues(); int v = b == null ? 0 : b.getInt(SmsManager.MMS_CONFIG_MAX_MESSAGE_SIZE); if (v > 200_000) max = Math.min(v, 2_500_000); } catch (Exception ignored) { }
        return new JSONObject().put("canSend", sim && allowed).put("needsPermission", sim && !allowed).put("handoff", !sim).put("maxBytes", max - 6000)
            .put("why", !sim ? "Text the reel will open your Messages app with the video. Press send there. (Android reports: " + seen + ")" : allowed ? "" : "Tap Allow texting, then Allow.");
    }
    void send(String id, String number, String text, File video) {
        try {
            File dir = new File(a.getCacheDir(), "mms"); dir.mkdirs(); File pdu = new File(dir, id + ".pdu");
            try (FileOutputStream o = new FileOutputStream(pdu)) { o.write(MmsPdu.build(number, text, Files.readAllBytes(video.toPath()))); }
            Uri uri = FileProvider.getUriForFile(a, FILES, pdu);
            int flags = PendingIntent.FLAG_UPDATE_CURRENT | (android.os.Build.VERSION.SDK_INT >= 31 ? PendingIntent.FLAG_MUTABLE : 0);
            PendingIntent pi = PendingIntent.getBroadcast(a, id.hashCode(), new Intent(SENT).setPackage(a.getPackageName()).putExtra("id", id), flags);
            sms().sendMultimediaMessage(a, uri, null, null, pi);
        } catch (Exception e) { done.done(id, false, "Texting failed: " + e.getMessage()); }
    }
    void openMessages(File video, String number, String text) {
        Intent i = share(video).putExtra("address", number).putExtra("sms_body", text).putExtra(Intent.EXTRA_TEXT, text); String app = Telephony.Sms.getDefaultSmsPackage(a); if (app != null) i.setPackage(app);
        try { a.startActivity(i); } catch (ActivityNotFoundException e) { a.startActivity(Intent.createChooser(share(video), "Share reel")); }
    }
    Intent share(File video) { Uri u = FileProvider.getUriForFile(a, FILES, video); Intent i = new Intent(Intent.ACTION_SEND).setType("video/mp4").putExtra(Intent.EXTRA_STREAM, u).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION); i.setClipData(ClipData.newRawUri("", u)); return i; }
}
