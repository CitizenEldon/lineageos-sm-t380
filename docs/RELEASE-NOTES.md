# Release notes: LineageOS 24.0 for the SM-T380

Release **24.0-20261208**, build **1796736965**: Android 17 with the 1 December 2026 security patch. This is an unofficial build, tested on one tablet.

- To install or update, follow the [install guide](INSTALL.md).
- The files and their checksums are on the [release page](https://github.com/CitizenEldon/lineageos-sm-t380/releases/tag/24.0-20261208).

## New in this release

- Android has the 1 December 2026 security patch, and WebView is version 158.0.8127.92.
- A fresh Home screen shows five centered dock icons: Calendar, Gallery, Music, Browser and Camera. An update keeps your own layout.
- Setup for a new user or guest no longer shows on-screen navigation buttons after **Skip**.
- Browser stays open while you type an address.
- **System updates** reads this project’s update list. To update from 24.0-20261127, use **Install local update**; it needs no factory reset. This route from 24.0-20261127 is untested (see [Not tested](#not-tested)). [Update instructions](INSTALL.md#update-lineageos)

## Supported tablet

Galaxy Tab A 8.0 (2017) Wi-Fi, model **SM-T380**, 16 GB, board revision **05**, with Samsung bootloader **T380DXS4CUD3** and Samsung Android 9. The test tablet was sold in the United States (region XAR). Other board revisions, storage sizes, regions and bootloader versions are unverified. Do not install on the LTE model SM-T385.

## What you give up

- **Your data.** A first install erases the tablet.
- **The Knox flag.** A first install permanently sets Samsung’s Knox warranty flag. A return to Samsung software does not clear it.
- **Start-up checking.** After the install, the bootloader stays unlocked and Android Verified Boot is off, so the tablet does not check its software at each start. Someone holding the tablet could replace Android and capture your PIN.
- **Certification.** Banking, work and streaming apps may refuse to run, because the tablet cannot prove that its keys are protected by hardware.

A screen lock still protects your files. After a restart they stay locked until you enter your PIN, pattern or password. Samsung’s secure hardware holds app keys and checks the PIN. Whether that hardware also enforces the delay after a wrong PIN is unverified.

## What works

| Feature | Works | Limits |
| --- | --- | --- |
| Screen and controls | Touch, rotation, the navigation and side buttons; 800 × 1280 at 60 Hz. | — |
| Sound | Speaker, wired headphones and the built-in microphone. | Recorder’s **Good quality** setting records at 8 kHz; choose high-quality PCM for clearer speech. A wired headset’s microphone and buttons are untested. |
| Wi-Fi | Connects, transfers files and shares a connection as a hotspot. | — |
| Bluetooth | Keyboards and headset playback. | Calls, the headset microphone and headset buttons are untested. |
| GPS | Finds a position outdoors in about 5 seconds with assisted GPS on. | — |
| Cameras | Both cameras take photos. On development builds, both record 1080p video with mono sound. | Auto flash fires readily indoors. |
| Video playback | H.264, 8-bit HEVC, VP9 and AV1; Widevine L3. | Gallery shows a black screen for 10-bit HDR10 HEVC video. Commercial streaming services are untested. Apps need a 64-bit ARM version. |
| Storage | microSD cards. | File access on a physical USB drive is untested. The tablet could not open the one HFS+ drive tested. |
| Backups | Seedvault backs up and restores app data. | A full-device restore is untested. |
| Sleep and battery | Deep sleep with Wi-Fi on. Screen-off drain on Wi-Fi is about 0.44% an hour. | A USB data connection keeps the tablet awake. |
| Other | Screen recording with sound, PDF printing, several users and guests. | — |
| Google apps | None are included. | MindTheGapps completed offline setup on a development build. Other packages are untested. |

The [hardware reference](dev/HARDWARE.md) describes each part and its driver.

## Charging control

You can stop charging at a level you choose. Open **Settings → Battery → Charging control**, turn the switch on, choose **Limit charging** and select a percentage. Charging pauses when the battery reaches the limit.

- Charging does not pause while the battery is below 25%, and it resumes if the battery falls to 15% during a pause.
- If the charging service crashes, normal charging resumes and the battery charges past the limit. Restart the tablet to apply the limit again.
- Wall chargers and a nearly empty battery are untested.

## Known issues

- **PIN entry is slow to respond.** Wait until the keypad has fully appeared. For faster feedback, open **Settings → Security & privacy → Device unlock → Screen lock** and turn on **Enhanced PIN privacy**.
- **Animations feel slow.** To shorten them, tap **Settings → About tablet → Build number** seven times, open **Settings → System → Developer options** and set the three animation scales to **.5x**.
- **A forced restart from Recovery can return to Recovery.** Select **Reboot system now** to start Android.
- **Camera has a small landscape preview**, 636 × 477 pixels on the 1280 × 800 screen. In one test, Camera closed when reopened; opening it again worked.
- **On earlier builds, Browser sometimes shows a grey Play button on web pages that use the camera.** Install another browser for those pages.
- **Three settings are missing on purpose.** Battery has no **Battery light**. Display has no **Colors** and no **Auto-rotate screen**; use **Rotation settings**.
- **Display details.** The charging animation looks grainy, and thin curves can look stepped; the screen has about 189 pixels per inch.
- In portrait, the **Security update** label wraps across several lines in **Settings → System → System updates**.

## Not tested

- A tablet that has never been unlocked, including the first setting of the Knox flag.
- A complete first install of this release. The last complete install used 24.0-20261127 on Windows 11.
- A first install from Linux or macOS.
- A local update directly from 24.0-20261127. The tested update from that release was installed through Recovery; **Install local update** was tested only between December builds.
- An update offered and downloaded from the update list.
- Whether an update keeps apps you installed.
- Video recording on this release.

## Build details

- Kernel source commit: `267b841d277ae5d4869cc198aefec2abc630592c`
- Recovery title lines: `Version 24.0 (20261208)` and `Product name - gta2swifi`
- Changed LineageOS apps: Launcher3 and Jelly
- Source repositories: listed in the [local manifest](../local_manifests/gta2swifi.xml)
- Build guide: [docs/dev/BUILD.md](dev/BUILD.md)
