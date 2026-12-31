# Magnus Flow 360

An operator app for an Android tablet. The GoPro films, the tablet makes a branded 5-second reel, and the guest scans a QR code to get it on their phone.

## What you need
- An Android 10 or newer tablet or phone with internet. Mobile data is best, because the GoPro may take over the tablet's Wi-Fi.
- A GoPro HERO9 Black or newer with a memory card, mounted upright on the arm.
- The `site/magnus-booth` add-on on the WordPress site that hosts the reels (esjayent.com). It stores the reels and shows each guest their page.

## Install
1. Open the APK on the tablet and allow installs from that app when Android asks.
2. Open **Magnus Flow 360**, tap **Booth settings**, then **Practice without a GoPro**. Scan the code with your phone.
3. Turn on Bluetooth and Wi-Fi. On the GoPro choose Connections, then Connect Device (or Quik App). Close the Quik app on your other devices.
4. Tap **Connect GoPro** and accept Android's Pair and Connect prompts.

## Each guest
Start filming > 3-second countdown > GoPro films 5.4 seconds > the QR code appears > guest scans > Next guest.
The code works before the reel is finished: the guest's page waits, then plays it. With no internet, reels wait on the tablet and upload by themselves later, at the same link.
**Film again** keeps the same link, so the new reel replaces the old one.
Copies also go to the tablet's gallery in Movies/Magnus Flow. **Recent reels** can show any code again.

## Privacy
Each link has a random 12-character code and search engines are told not to list it. Anyone with the link can watch. Reels stay online in `wp-content/uploads/magnus-reels` until someone deletes them there.

## Change things
- Video style and timing: `web/timeline.js`. Effects: `web/reel.js`. Music: `tools/make_beat.py` (original, no licensing needed). Logo overlays: `tools/make_overlays.cjs`. Full borders: `web/img/frame*.png`; any 9:16 PNG with a see-through middle works.
- Guest page: `site/magnus-booth/page.php`.
- Site address: `-Psite=https://...` when building.
- Upload key: `android/booth.key` (random text, never committed). Put its SHA-256 in `site/magnus-booth/magnus-booth.php`. A new key needs both a new app build and an updated add-on.

## Build and test
    cd android && gradle testDebugUnitTest assembleDebug lintDebug   # needs ANDROID_HOME
    node tests/ui.cjs                                               # walks every screen with a pretend GoPro and scans the codes
    node tests/page.cjs https://the-site reel.mp4                   # a guest's phone against a real or test site
