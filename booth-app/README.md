# Magnus Flow 360

An operator app for an Android tablet. The GoPro films, the tablet makes a branded 5-second reel, and the tablet texts it to the guest.

## What you need
- An Android 10 or newer tablet or phone. To text by itself it needs an active SIM with texting and mobile data.
- A GoPro HERO9 Black or newer with a memory card, mounted upright on the arm.

## Install
1. Open `app-debug.apk` on the tablet and allow installs from that app when Android asks.
2. Open **Magnus Flow 360**, tap **Booth settings**, then **Practice without a GoPro**. This checks that the tablet can make reels.
3. Turn on Bluetooth and Wi-Fi. On the GoPro choose Connections, then Connect Device (or Quik App). Close the Quik app on your other devices.
4. Tap **Connect GoPro** and accept Android's Pair and Connect prompts.
5. Under Texting, tap **Allow texting**. If Android blocks it: Android Settings > Apps > Magnus Flow 360 > menu > Allow restricted settings, then try again.
6. Film a reel and text it to yourself.

## Each guest
Start filming > 3-second countdown > GoPro films 5.4 seconds > type the guest's number while the reel is made > Text the reel.
Full-quality copies go to the gallery in Movies/Magnus Flow. The texted copy is smaller, to fit the phone carrier's limit.
If Android offers no SIM to the app, **Text the reel** opens the Messages app with the video instead, and you press send there.
Failed texts stay under Booth settings > Recent reels with **Text again**, **Open in Messages** and **Share**. Once a text is sent, only the last four digits are kept.

## Change things
- Video style and timing: `web/timeline.js`. Effects: `web/reel.js`. Music: `tools/make_beat.py` (original, no licensing needed). Frames: `web/img/frame*.png`; any 9:16 PNG with a see-through middle works.
- Numbers are treated as US/Canada (+1).

## Build and test
    cd android && gradle testDebugUnitTest assembleDebug lintDebug   # needs ANDROID_HOME
    node tests/ui.cjs                                               # walks every screen with a pretend GoPro
