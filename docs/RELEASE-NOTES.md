# Release notes: LineageOS 24.0 for the SM-T380

Release **24.0-20261127**, build **1795815178**. This page says what works, what does not, and what was tested. To install, follow the [install guide](INSTALL.md). The files and their verification values are on the [release page](https://github.com/CitizenEldon/lineageos-sm-t380/releases/tag/24.0-20261127).

## Summary

- Everyday hardware works: screen, touch, buttons, Wi-Fi, Bluetooth, GPS, both cameras, speaker, headphones, microphone, microSD, charging and sleep.
- Known not to work: 10-bit HDR video in Gallery, and files on Mac-formatted USB drives. Several other things are limited or were never tested; the tables below name them.
- Google apps are not included.
- Every result comes from **one tablet**. The hardware results come from earlier builds of this project, called *development builds* below, except where the text says “on this release”.

## Supported tablet

Galaxy Tab A 8.0 (2017) Wi-Fi, model **SM-T380**, 16 GB, board revision **05**, with Samsung bootloader **T380DXS4CUD3** and Samsung Android 9. The test tablet was sold in the United States (region XAR). Other board revisions, storage sizes, regions and bootloader versions are unverified. Do not install on the LTE model SM-T385.

## What you give up

- **Your data.** A first install erases the tablet. Apps lose any keys that are stored only on the tablet and must create new ones.
- **The Knox flag.** Installing other software sets Samsung’s Knox warranty flag for good, and a return to Samsung software does not clear it. The test tablet’s flag was already set, so the first unlock and the first setting of the flag are untested, and so is the loss of Samsung services that depend on it.
- **Start-up checking.** The bootloader stays unlocked and Android Verified Boot is off. Recovery checks the signature of the file it installs, but the tablet does not check its software at each start. Someone holding the tablet could replace Android and capture your PIN at your next unlock.
- **Certification.** Apps that ask for proof of hardware key protection get a software certificate instead. Banking, work and streaming apps may refuse it or need a new licence. No individual app was tested.

### What the screen lock still protects

Set a PIN, pattern or password. On a development build, all three unlocked the tablet. Samsung’s secure hardware stored the encryption and signing keys of apps and checked the PIN. After a restart, private files and a PIN-protected app key stayed locked with a wrong PIN and opened with the right one.

Limits: some system data is readable before the first unlock. Android delays a retry after a wrong PIN, but whether the hardware enforces that delay is unverified. Samsung’s key and PIN services write to a protected storage area (RPMB) that no backup can restore. Tampering and PIN capture were not tested.

## What works

| Feature | Result | Limits and untested points |
| --- | --- | --- |
| Start-up and identity | On this release: the tablet starts, reports the right model and board, enforces SELinux, and shows 800 × 1280 at 60 Hz. | — |
| First setup | On this release, the English welcome title and both buttons fit in portrait and landscape. | Other languages and large fonts are unverified. The Wi-Fi page is wider than the others and its advanced options sit against the card edge. **Back** from **Set a PIN** returns to **LineageOS features**. On a development build with the same kernel as the release, new users and guests could see navigation symbols at the bottom left after **Skip** on the restore page; they disappear at Home. |
| Home and controls | Touch, the navigation and side buttons, rotation and scrolling work. A new user and a guest each completed setup and kept a working Home screen. | — |
| Microphone and sound | Recorder and Camera record through the microphone on the top edge near the headphone jack. Speech recorded at arm’s length was 28.7 dB above the background. Speaker and wired headphones play. | Recorder’s **Good quality** setting records at 8 kHz; choose high-quality PCM for clearer speech. A wired headset’s microphone and buttons are untested. |
| Wi-Fi | Reconnects, transfers files, and shares a connection as a hotspot. The grip sensor lowers Wi-Fi power when a hand is at the bottom edge: on 5 GHz channel 36 the limit was 12 dBm with a hand at the bottom and 17 dBm with it at the top. | Radiated power was not measured. |
| Bluetooth | A keyboard and headset playback worked. | Call audio, the headset microphone and headset buttons are untested. |
| GPS | With assisted GPS on, three outdoor starts took 5.4 seconds on average to a first position, with an estimated accuracy of 4.8 m. | True position error was not measured. Automatic time zone by location is untested. Apps such as GPSTest cannot show whether each satellite’s prediction data was used. |
| Cameras | Both cameras save photos and 1080p video with mono sound. | Auto flash can fire readily in indoor light. No side-by-side comparison with Samsung software was made. |
| Video playback | H.264, 8-bit HEVC, VP9 and AV1 play. A Widevine L3 test clip played. | Gallery shows a black screen for 10-bit HDR10 HEVC. Commercial streaming services are untested. Apps need a 64-bit ARM version. |
| Storage | microSD works. FAT32 file access passed on a disk image. | On a physical exFAT USB drive, file access passed only with a different kernel; with the release’s USB driver, reconnecting and raw reads passed on another drive, and file access is untested. Android detects a Mac-formatted (HFS+) drive but cannot open its files. Adopted storage and USB accessories other than drives are untested. |
| Backups | Seedvault restored one app’s data and backed up a picture. | A full-device restore is untested. |
| Sleep | The tablet reaches deep sleep with Wi-Fi on and USB data disconnected. | An active USB data connection keeps it awake. The cover sensor and sustained heavy load are untested. |
| Battery drain | On this release, unplugged on Wi-Fi, the battery lost 5 points in 11 h 15 min with the screen off, about 0.44% an hour, and slept for 90% of that time. Android estimated 7 days 19 hours of standby from full. | Wireless debugging was on during the measurement and woke the Wi-Fi chip about 850 times an hour, so this is a worst case. Drain with it off was not measured. |
| Other | Screen recording with sound and PDF printing work. | Unpinning a pinned app was tested with simulated key presses only, not with the physical buttons. |
| Google apps | None are included. On a wiped development build with MindTheGapps added, offline setup completed after Android Setup was reopened once, Play Store opened and Play services ran. | Google online setup and other add-on packages are untested. |

## Charging control

You can stop charging at a level you choose. Open **Settings → Battery → Charging control**, turn the switch on (it is off by default), choose **Limit charging** and select a percentage. Charging pauses when the battery reaches the limit.

What to expect:

- Readings suggest that the cable supplies most of the power while charging is paused, but the battery can still lose charge.
- A safety floor protects a low battery. Charging does not pause while the battery is below 25%. If the battery falls to 15% or below during a pause, charging starts again whatever the limit says. The limit is expected to apply again when the battery has charged back up to the level you chose; this was not observed on a battery that had actually fallen that far.
- **If the charging service crashes, normal charging resumes** and the battery charges past the limit. Settings still shows the limit. Restart the tablet to apply it again.

What was tested:

- On this release, with the limit at 80% and the tablet on a computer’s USB port, nine readings over 27 hours all showed 89% and **Not charging**, at 20.7 to 21.2 °C. The battery never fell to 80%, so charging **resuming** at the limit is untested on the release.
- On a development build, the battery charged from 96% to a 97% limit and then showed **Not charging**. Turning the limit off resumed charging, and a restart applied the limit again.
- The 25% and 15% thresholds were tested with simulated readings on a nearly full battery.
- Untested: a battery that is almost empty, wall chargers and weak supplies, reconnecting at the limit, heat and fault cut-offs, and charging while powered off.

## Known issues

- **PIN entry is slow to respond.** Wait until the lock-screen keypad has fully appeared; taps during its appearance can arrive late or be lost. For faster feedback, open **Settings → Security & privacy → Device unlock → Screen lock**, confirm your PIN, and turn on **Enhanced PIN privacy** under **Screen lock settings**. On a development build with the same kernel as the release, the keypad then responded in about 170 ms instead of 280 ms. The menu path comes from the source code and was not checked on the release.
- **Animations feel slow.** To shorten them, tap **Settings → About tablet → Build number** seven times, open **Settings → System → Developer options** and set **Window animation scale**, **Transition animation scale** and **Animator duration scale** to **.5x**. Loading times stay the same. Turning Developer options off restores the standard speed.
- **Recovery restarts into Recovery.** If Android itself started Recovery, for example through **Restart → Recovery**, then **Power + Volume Down** restarts into Recovery again. Select **Reboot system now** to start Android. Recovery’s behaviour after a full shutdown or a system crash was not tested on the release.
- **Three settings are missing on purpose.** Battery has no **Battery light**. Display has no **Colors** and no **Auto-rotate screen**; use **Rotation settings**. The [device repository](https://github.com/CitizenEldon/android_device_samsung_gta2swifi/blob/lineage-24.0/SOURCES.md#settings-resource-overlays) explains how they are removed.
- **Display details.** The flash on the screen when you connect a cable looks grainy. Thin curves, such as the outline of the Settings search box, can look stepped; the screen has about 189 pixels per inch.
- **Seen on development builds, not rechecked on the release:** the **Security update** label in Updater wraps over four lines in portrait; some browser camera pages need a tap on Play; the browser can close while you type; a wallpaper choice can be lost on rotation; storage totals can be stale after deleting files; the camera preview is narrow in landscape; apps can be slow to open.

## What was tested

All tests used the one tablet described above. Its bootloader had been unlocked before these tests and its Knox flag was already set.

The automatic hardware check ran in full on a development build: 29 checks passed, ten needed a person or equipment, and none failed. Four of them (identity, start-up, SELinux and display) were repeated on this release and passed.

| Route | Result |
| --- | --- |
| Windows 11 installer, from Samsung Android 9 | All ten steps passed on this release, in a standard Windows account, from a fresh copy of the project. The four files downloaded in about 40 seconds and passed every check. The first attempt to start Recovery was held too long and Samsung Android started; the installer’s `SAMSUNG` retry wrote Recovery again and the second attempt worked. The erase succeeded, the transfer took three minutes and Recovery reported status 0. After setup with a PIN, **About tablet** showed LineageOS 24.0. |
| Windows 11 installer, from LineageOS | All ten steps passed with an earlier installer (commit `34951921ff2af428c4d1a71c2100cce7c854fb0f`) and a build that has the same kernel as the release and differs in the welcome screen, the Settings tap effect and three Settings rows. It used files already on the computer and a command-line driver change, and it needed the Recovery retry. **About tablet** showed `24.0-20261127-UNOFFICIAL-gta2swifi`. |
| Download and checks on Linux | The release installer downloaded the files from GitHub and verified them. |
| Update to this release | The tablet received this release as an update and kept the owner account, the Wi-Fi connection and the USB debugging approval. Encrypted files and the automatic replacement of Recovery were checked on development builds. |
| Return to Samsung Android 9 | Heimdall 2.1.0 on Debian 13 restored all six images for region XAR in 4 min 44 s. Samsung’s Recovery opened on the first button attempt, and Samsung setup completed with about 11.1 GB of data space. Wi-Fi and USB debugging worked. The Knox flag stayed set. |

**Agents.** A rehearsal is a simulated install without a tablet. It has four scenarios: everything passes, the wrong tablet, a damaged download, and a person who declines. With the release installer, Claude Code with Claude Haiku 5.5 and Codex with GPT-6.2 Sol passed all four scenarios with both launchers (Bash and PowerShell, run on Linux); Haiku needed a second attempt in two runs. With an earlier version of the installer, OpenCode with DeepSeek V4.1 Flash passed all four. In the first Windows install on the tablet, OpenCode with DeepSeek V4.1 Flash started the installer and relayed its first stop correctly. In both Windows installs the checkpoint answers were then typed for the owner, so no test has had an agent guide a person who answers the checkpoints themself.

**How the Windows install from Samsung Android differed from the guide.** An agent typed the answers at the checkpoints while the owner handled the tablet and reported its screen. The accounts checkpoint was confirmed although **OEM unlocking** was missing at that moment. Download Mode then showed **KG STATE: Prenormal**, and nothing was written until the Wi-Fi wait described in the install guide had cleared it. The retry entered Download Mode with `adb reboot download` from Samsung Android, and its screen was not read again. The Recovery title lines were not read out.

On that computer, Download Mode already used the WinUSB driver and the Google USB Driver was already installed.

**How the restore differed from the guide.** Download Mode was entered with `adb reboot bootloader` instead of the buttons, and nobody read the Download Mode screen at that point.

**Samsung’s lock after the restore.** After Samsung setup without a network, **OEM unlocking** was absent and Download Mode showed **KG STATE: Prenormal**. Ten seconds after the tablet joined Wi-Fi with automatic date and time on, Samsung’s KnoxGuard service changed the state from Prenormal to Checking. **OEM unlocking** then showed “Bootloader already unlocked”, Download Mode showed no KG STATE line, and the bootloader accepted LineageOS Recovery. This tablet had been unlocked before, has no SIM and was never on a carrier or payment plan.

**Never tested:**

- A tablet that was never unlocked, including turning **OEM unlocking** on and the first setting of the Knox flag.
- An agent guiding a person who answers the checkpoints themself, on a tablet.
- Beginning a new installer attempt after one has ended.
- Setting up the tools on a computer that has none of them, and the Zadig driver change.
- An install from Linux or macOS, and an install by hand with Odin.
- The Device Manager driver procedures on Windows.
- The Samsung menu paths that the install guide gives for the sales region and for removing accounts.
- The retry from the Download Mode warning screen (run in simulation only).
- An interrupted transfer, a lost cable, a failed erase, a rejected file, a sideload retry, and resuming an interrupted download.
- Whether Samsung Android replaces LineageOS Recovery with its own when it starts.
- An update from one public release to another.
- A restore with Odin, a restore on Windows or macOS, other regions, account recovery, and a restore on a tablet that had a Samsung or Google account.

Button hold times and the 15-minute allowance for the first start are approximate.

## Build details

- Kernel source commit: `267b841d277ae5d4869cc198aefec2abc630592c`
- Recovery title lines: `Version 24.0 (20261127)` and `Product name - gta2swifi`
- Source repositories: listed in the [local manifest](../local_manifests/gta2swifi.xml)
- Hardware and driver reference: [docs/dev/HARDWARE.md](dev/HARDWARE.md)
