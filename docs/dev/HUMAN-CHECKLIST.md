# Test the SM-T380 by hand

Use an unlocked 16 GB SM-T380, board revision 05, with CUD3 firmware. Record the build, boot ID, starting settings, and test object. Describe what you saw or heard and mark each result pass, fail, or pending. Restore the settings and remove test files when finished.

Use the [hardware results](../RELEASE-NOTES.md#hardware-on-the-test-tablet) to compare observations. Record release installation results on the release page.

## Checks that need equipment or a person

- [ ] **Microphone and headset.** Keep the top-edge hole near the headphone jack clear. Listen to speech recorded at arm’s length. Check wired headset microphone routing and buttons, and Bluetooth call audio.
- [ ] **Camera flash.** Compare automatic flash with Samsung stock under the same indoor lighting if available.
- [ ] **Location and card options.** Check location-based time zone and adopted storage.
- [ ] **Overnight battery loss.** With Wireless debugging off, record the time and charge level. Unplug USB, leave saved Wi-Fi on, and turn the screen off. In the morning, record the time, charge level, and any restarts.
- [ ] **Charging.** Check whether charging resumes when the battery falls to the limit on the release. Observe charging on a 5 V wall adapter and the charging screen with the tablet powered off. Record battery runtime and learned capacity separately if measured.
- [ ] **Protected video.** Try playback with a commercial service if available. The Widevine L3 test clip covers only test content.
- [ ] **Install and stock restore.** The Windows 11 install from Samsung Android and the Debian Heimdall restore have hardware results on one previously unlocked XAR tablet. Back up the tablet and follow the [installation guide](../INSTALL.md). Record the starting software, host, Recovery title, format and sideload results, first boot, and any stop. For a supported same-key update, check data retention separately. For an authorized stock restore, check Samsung setup, build, Recovery, Wi-Fi, and USB.
- [ ] **USB drive.** The physical exFAT file test used a different USB kernel. Reconnect and raw-read checks used another drive. On release software, plug in a known exFAT drive, open a file, and eject the drive. Reconnect the computer and check charging, file transfer, and authorized adb. Android detects the tested HFS+ drive but cannot open its files.

## Checks to repeat for each build

- [ ] **Display and input.** Adjust brightness, drag into each corner, and scroll. Press Power, Home, Back, Recents, and both volume keys. Rotate and return to portrait. Look for the full Calculator answer and the two-row Home clock on a fresh layout. Check the Updater security label in portrait for wrapping.
- [ ] **Camera and playback.** With each lens, take a photo, wait for the thumbnail, open Gallery, and return to Camera. Repeat in landscape. Play a 1080p AVC clip and a 720p HEVC clip. Seek, pause, and press Home in a player that supports picture-in-picture.
- [ ] **USB file copy.** Select **File transfer**. From the desktop, copy a 1 MiB test file into **Download**, read it back, compare the bytes, and delete it. A host tool must use the folder handle from that session. Restore the previous USB mode and confirm authenticated debugging.
- [ ] **Sleep, Wi-Fi, and memory.** Record the boot ID and suspend success count. Leave saved Wi-Fi on, disconnect USB data, and turn the screen off. After 60 seconds, wake the tablet, reconnect, and compare the counters and boot ID. Open a web page, switch between apps, and record stalls.
- [ ] **Recovery and data.** During an authorized update, record the Recovery version, signature verification, and installation status. Require status 0. Reboot, unlock, and open an existing file. Record the Recovery update preference. With it on, check the replacement Recovery after Android’s first boot. For a same-provider update, unlock with the existing PIN and check the original files and protected app key.

## Run automatic checks

On Linux or macOS, use Python 3.8+ and Android Platform-Tools. From the hub root, run `python3 tools/hwcheck.py --list`. Select the development tablet and check group with `--serial SERIAL --only GROUP`. The checker targets development userdebug builds. The [release notes](../RELEASE-NOTES.md) distinguish development results from checks on the public build.

| Check | What you need |
| --- | --- |
| Wi-Fi | Join a network. Use `--ping ADDRESS` for a host that answers ICMP. |
| Audio and video | Stage matching `stagefright` and `slesTest_recBuffQueue` executables in the device path, native test directory, or `/data/local/tmp/`. Disconnect external audio routes before `audio.acoustic`. It uses a temporary microphone recording. Restore the original volume afterward. |
| Camera and motion | Install matching CTS Verifier, grant Camera permission, close it, light both scenes, and put the tablet on a still stand. Check that a new photo opens in Gallery. |
| Bluetooth and GPS | Use `--bt-name NAME` with a visible peer. Optional Linux pairing uses `--bluez-peer TABLET_MAC` and can create a persistent bond. Use `--bluez-source SOURCE` for incoming audio. For `--outdoors`, start a precise GPS request first. Check for a position fix. Satellite reports alone do not confirm one. |
| Card and sleep | Use `--sd-inserted` for a backed-up portable card. Use `--suspend` only with USB data disconnected, a working separate debug transport, and a free RTC wake alarm or prepared `--external-wake` fixture. Otherwise use the manual sleep check above. |
