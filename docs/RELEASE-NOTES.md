# LineageOS 24.0 for the Galaxy Tab A 8.0 (2017) Wi-Fi

Build **1795815178** supports the **16 GB SM-T380 Wi-Fi, board revision 05**, with Samsung bootloader **T380DXS4CUD3**. Tests cover one tablet. Other revisions, capacities, regions, and bootloaders are unverified. Do not install on the LTE SM-T385. Kernel source commit: `267b841d277ae5d4869cc198aefec2abc630592c`. [Release files and owner install result](https://github.com/CitizenEldon/lineageos-sm-t380/releases/tag/24.0-20261127) · [Installation guide](INSTALL.md)

## Before installing

A first install erases internal storage. Open your backup on another device and keep your account recovery codes. Apps must replace keys they cannot export. Installing custom software permanently trips the Knox warranty flag. A stock restore cannot reset Knox. The tablet’s flag was already tripped, so neither the first trip nor persistence through restore has a direct test.

The bootloader stays unlocked and does not authenticate the installed system at startup. Apps receive software key attestation. Banking, work, and streaming apps can require a certified device or a new licence. Untested risks include app rejection, licence renewal, key replacement, loss of Samsung services, bootloader tampering, PIN capture, and irreversible changes to secure storage.

| Installation route | What the test covers |
| --- | --- |
| Windows 11 installer | All ten steps passed from unlocked LineageOS through first setup. The tested build shares the release kernel and differs only in the welcome screen, Settings tap effect, and three Settings rows. Windows detected Samsung’s Download Mode driver and bound the staged Google driver. The test used command-line WinUSB setup, local files, and the Recovery retry. **About tablet** showed `24.0-20261127-UNOFFICIAL-gta2swifi`. |
| Update to this release | The owner account, Wi-Fi connection, and USB debugging authorization survived. Development tests cover encrypted files and automatic Recovery replacement. Updates between published releases remain untested with replacement on or off. |
| Other routes | Simulation covers first installation from stock. Untested on hardware: native Linux and macOS installs, manual Odin Recovery transfer, and six-partition Odin or Heimdall stock restore. |

A fresh Windows install of this release, first-time tool and hosted-model setup, the Zadig window, Device Manager fallback, and Samsung driver rollback remain untested. The Recovery warning sequence has simulation coverage only. Button holds and the first-boot allowance are approximate. Interrupted writes, lost cables, failed formats, rejected ZIPs, and sideload retries lack hardware trials. Offline checks verified ZIP and Recovery signatures, contents, and source identity. Public downloads, resuming interrupted downloads, and installing from the published checkout remain untested.

## First setup

The English welcome title and both buttons fit in portrait and landscape at the tested font size. Other languages, large fonts, and button actions across languages are unverified. The Wi-Fi page is wider than the other pages, its advanced options sit against the card edge, and **Back** from **Set a PIN** returns to **LineageOS features**.

On the Windows install build, new users and guests could see navigation symbols at the bottom left after **Skip** on the restore page. They disappear at Home. First-owner setup lacks a comparison.

## Hardware on the test tablet

Four checks passed on this release: model and board identity, startup, SELinux enforcement, and 800 × 1280 display at 60 Hz. On development software, 29 checks passed, ten needed a person or equipment, and none failed. The table describes development tests unless it specifies the release.

| Feature | Result and limits |
| --- | --- |
| Home and controls | With the standard LineageOS Home app, a new user and guest each completed setup, kept Home visible for two minutes, and returned to the owner’s Home. A fresh Home screen showed a two-row clock. Touch, navigation and side buttons, rotation, and scrolling worked. |
| Microphone and sound | Recorder and Camera use the microphone on the top edge near the headphone jack. Both apps use moderate noise suppression, 10 dB gain, and a 4 dB treble lift. Recorded speech at arm’s length was 28.7 dB above background. Speaker and wired headphone playback worked. Wired headset microphone routing and buttons are untested. On this release, Recorder’s **Good quality** records at 8 kHz. Choose high-quality PCM for clearer speech. |
| Wi-Fi and Bluetooth | Wi-Fi reconnected and transferred files. A phone used the hotspot. On 5 GHz channel 36 the driver’s power limit was 12 dBm with a hand at the bottom and 17 dBm at the top. Radiated power is unmeasured. A Bluetooth keyboard and headset playback worked. Bluetooth headset call audio, microphone, and buttons are untested. |
| GPS | With assisted GPS on, the receiver accepted three orbit-data downloads. Three outdoor starts averaged 5.4 seconds to a first position. All 236 reports succeeded, with mean estimated accuracy of 4.8 m. Actual error, the cause of the fix times, and prediction status for individual satellites are unverified. Apps such as GPSTest cannot show that status. Automatic time zone by location is untested. |
| Cameras and video | Both cameras saved photos and 1080p video with mono sound. Auto flash can fire readily. A matched comparison with Samsung software is untested. H.264, 8-bit HEVC, VP9, AV1, and a Widevine L3 test clip played. Gallery showed a black screen for 10-bit HDR10 HEVC. Commercial streaming is untested. Apps need a 64-bit ARM version. |
| Storage | MicroSD worked. Physical exFAT file reads and writes passed with a different kernel, which also had connection failures. A development build with the release USB driver passed 25 software-controlled reconnects and raw reads on another drive. Physical exFAT file access with this driver is untested. FAT32 file access passed on a disk image. Android detected journaled Mac OS Extended (HFS+) but could not open its files. Adopted storage and non-storage USB accessories are untested. |
| Screen lock and backups | PIN, pattern, and password worked. Samsung secure hardware held app keys and checked the PIN. After restart, private files stayed locked with the wrong PIN and opened with the correct PIN. Hardware enforcement of the PIN delay is unverified. Seedvault restored one app’s data and backed up a picture. Full-device restore is untested. |
| Sleep and apps | The tablet entered deep sleep with Wi-Fi on and USB data disconnected. USB data kept it awake. Screen recording with sound, PDF printing, and unpinning an app with Back and Overview key events worked. Unpinning with the physical buttons, the cover sensor, sustained heavy load, and overnight drain are untested. |
| Optional Google apps | The release contains no Google apps. With MindTheGapps on a wiped development system, reopening an unresponsive Android Setup completed offline setup. Play Store opened and Play services ran. Google online setup and other add-ons are untested. |

## Charging control

Open **Settings → Battery → Charging control**. Turn the switch on (the default is off), choose **Limit charging**, and select a percentage. Charging pauses at the limit.

Hardware tests used development software on the 16 GB revision 05 tablet with CUD3 firmware. On one USB supply, the battery charged from 96% to the 97% limit and showed **Not charging**. Disabling the limit resumed charging. A restart reapplied the enabled limit.

Current readings suggest the cable supplies most power during a pause, but the battery can lose charge. A new pause needs at least 25%. At 15% or below, charging resumes. Once the battery reaches 25% again, request a new pause. Tests used simulated low readings on a nearly full battery. Physically low charge, weak or other supplies, reconnecting at the limit, thermal and fault cutoffs, charging while powered off, thermistor switching, sustained throttling, learned capacity, and runtime remain untested. First-boot defaults come from image and development checks.

**If the charging service crashes, normal charging resumes.** Settings keeps the limit, but the battery continues charging after the service restarts. Restart the tablet to apply the saved limit.

## Known issues and limits

- **Recovery.** If Android started Recovery, for example through **Restart → Recovery**, **Power + Volume Down** restarts into Recovery again. Select **Reboot system now** to start Android. This affects only Recovery started by Android. Starting after a full shutdown, kernel panic, and special boot targets lack release tests.
- **PIN entry.** Wait until the lock-screen keypad appears. Taps during its appearance can arrive late or go missing. For faster feedback, open **Settings → Security & privacy → Device unlock → Screen lock**, confirm your PIN, and turn on **Enhanced PIN privacy** under **Screen lock settings**. On the build used for the Windows install, the settled keypad responded in about 170 ms with the option on and 280 ms with it off. Secure rendering hides individual digit timings. The release Settings path comes from source.
- **Animation speed.** To shorten the standard animations, tap **Settings → About tablet → Build number** seven times. Open **Settings → System → Developer options** and set **Window animation scale**, **Transition animation scale**, and **Animator duration scale** to **.5x**. Loading time stays the same. The Settings source confirms that turning off Developer options restores standard speed.
- **Settings and display.** Tapping a Settings row shows a smooth wave in the tested light and dark themes. Battery omits **Battery light**. Display omits **Colors** and **Auto-rotate screen**. Use **Rotation settings**. The on-screen flash looks grainy when you connect a cable. Other tap targets and cable types are unverified. Thin curves such as the Settings search outline can look stepped. The 8-inch screen has about 189 pixels per inch from its nominal dimensions. The outline itself is unmeasured. [Settings resource sources](https://github.com/CitizenEldon/android_device_samsung_gta2swifi/blob/lineage-24.0/SOURCES.md#settings-resource-overlays)
- **Apps.** In development tests, the **Security update** label in Updater wrapped over four lines in portrait. Some browser camera pages needed a tap on Play. Reported issues include browser exits while typing, lost wallpaper choices on rotation, stale storage totals after deletion, a narrow landscape camera preview, and slow app launches. These observations are unverified on the release.
