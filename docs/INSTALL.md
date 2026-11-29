# Install LineageOS 24.0 on the SM-T380

**A first installation erases internal storage.** Build **1795815178** supports the 16 GB SM-T380 Wi-Fi, board revision 05, with Samsung CUD3 firmware. All ten installer steps passed from Samsung Android 9 on one previously unlocked US (XAR) tablet using a standard Windows 11 account. This release also reached the tablet by update. Stop if a screen differs from this guide. [Release test results](https://github.com/CitizenEldon/lineageos-sm-t380/releases/tag/24.0-20261127)

If **OEM unlocking** is missing or Download Mode shows **KG STATE: Prenormal**, stay on Samsung software. Complete Samsung setup, join Wi-Fi with automatic date and time on, and check Developer options and Download Mode again. On the test tablet, Samsung’s KnoxGuard service changed from Prenormal to Checking ten seconds after Wi-Fi connected. **OEM unlocking** then showed “Bootloader already unlocked”, Download Mode no longer showed KG STATE, and the bootloader accepted LineageOS Recovery. That tablet had been unlocked before, had no SIM, and had never been on a carrier or payment plan. Other tablets may need the reported wait of up to seven days of uninterrupted uptime: leave Samsung Android powered on with Wi-Fi connected and avoid repeated resets. Turning the switch on for a first unlock remains untested.

Read the backup, Knox and app compatibility notes before you start. [Release notes](RELEASE-NOTES.md#before-installing)

## What the screen lock protects

Set a lock-screen PIN or passphrase during setup. On a development build, the following locks worked on the same tablet. Samsung’s secure hardware held app encryption and signing keys and checked the PIN. After a restart, a wrong PIN left private files and a PIN-protected app key locked. The right PIN opened both. A pattern and a password also unlocked the tablet.

Some system data is available before unlock. Samsung’s key and PIN services can write to secure storage (RPMB). Even a backup cannot undo those writes.

The bootloader stays unlocked. Recovery verifies the ZIP during installation, but Android Verified Boot is off. The tablet does not authenticate the installed system at each boot. Someone with physical access could replace Android and capture your PIN at your next unlock.

Apps that request proof of hardware key protection receive a software certificate. Some banking and work apps may refuse it. Tests did not cover tampering, PIN capture, hardware enforcement of PIN delays, irreversible secure-storage writes, or individual apps’ acceptance.

## Windows agent setup

Open PowerShell from Start in your regular Windows account. Windows can open an Administrator terminal without prompting. Check each installer terminal with this command. Continue only if it prints `False`.

```powershell
([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
```

If it prints `True` or the title says **Administrator**, close the terminal. In Windows Terminal settings, open the PowerShell profile and turn off **Run this profile as Administrator**. Close the elevated window, launch PowerShell from Start, and repeat the check. [Windows Terminal profile settings](https://learn.microsoft.com/en-us/windows/terminal/customize-settings/profile-general#automatically-run-as-administrator)

Keep two terminals open in the checkout, one for the agent and one for you. The Windows agent uses Heimdall to write Recovery. The manual Recovery install below also supports Odin.

1. Have the agent list missing packages, ask before installing each one, and repeat the checks in step 4. Install Git for Windows and native Python 3.8 or newer with the Windows `py` launcher. Install OpenCode for Windows if that is your agent. [Agent setup](AGENT-INSTALL.md#missing-tools) · [Git](https://git-scm.com/downloads/win) · [Python](https://www.python.org/downloads/windows/) · [OpenCode](https://opencode.ai/docs/)
2. On an x64 PC, install MSYS2. In the UCRT64 terminal, run `pacman -Syu`. If the update asks you to close the terminal, reopen UCRT64 and run the update again. Install the native tools with `pacman -S mingw-w64-ucrt-x86_64-heimdall mingw-w64-ucrt-x86_64-libusb mingw-w64-ucrt-x86_64-openssl`. Add the installation’s `ucrt64\bin` directory (normally `C:\msys64\ucrt64\bin`) to your Windows **user Path**. [MSYS2](https://www.msys2.org/) · [Heimdall package](https://packages.msys2.org/package/mingw-w64-ucrt-x86_64-heimdall) · [OpenSSL package](https://packages.msys2.org/package/mingw-w64-ucrt-x86_64-openssl)
3. For a real install, extract Google’s Windows Platform-Tools and add its `platform-tools` directory to your user Path. Install Samsung’s Android USB driver for stock Android. Download Zadig from its publisher for Heimdall’s Download Mode driver. [Platform-Tools](https://developer.android.com/tools/releases/platform-tools) · [Samsung driver](https://developer.samsung.com/android-usb-driver) · [Zadig](https://zadig.akeo.ie/)
4. After installing a tool or changing your Path, close and reopen PowerShell. If Windows still cannot find the tool, sign out of Windows, sign back in and open PowerShell again. Check `py -3 --version`, `git --version` and `openssl version`. For a real install also check `curl.exe --version`, `heimdall version` and `Get-Command adb.exe`. For a rehearsal, disconnect the tablet and start OpenCode in the fresh checkout. For a real install, start OpenCode in the parent directory of the new checkout.
5. If Download Mode uses Samsung’s driver, the installer asks you to open Zadig and replace that driver with WinUSB for Heimdall. If Download Mode uses WinUSB, the installer skips this step. Follow the instructions in your own terminal. Change only the physical device with USB ID `04E8:685D` and no interface number. To see it in Zadig, enable **Options → List All Devices** and clear **Ignore Hubs or Composite Parents**. Keep Android’s adb driver.

   Before an **Odin** restore, return to Download Mode, open Device Manager and check the same hardware ID. Use **Driver → Roll Back Driver**, or **Update driver → Browse my computer → Let me pick** and select the installed Samsung USB composite driver. For a manual Recovery transfer, require a coloured ID:COM box in Odin. [Heimdall Windows driver procedure](https://github.com/Benjamin-Dobell/Heimdall/blob/master/Win32/README.txt)

### Check adb on Windows

Samsung’s driver covers stock Android. On the tested development build, the adb-only Android interface (`18D1:4EE7`) and LineageOS Recovery (`18D1:D001`) use Google’s USB vendor ID. That Android interface advertises Microsoft OS descriptors, so Windows 11 should select its built-in WinUSB driver. In Android, turn on Developer options and **USB debugging**. Leave **Rooted debugging** off if present. Unlock the screen and approve this PC. Run `adb devices` and require one tablet marked `device`.

To prepare Recovery, extract the Google USB Driver download. Open a separate PowerShell terminal **as Administrator** in the folder containing `android_winusb.inf`. Run `pnputil /add-driver android_winusb.inf /install`. Choose **Install** when Windows asks about **Google LLC**. Close the Administrator terminal. With this driver installed, one Windows 11 PC recognised Recovery on connection. [Google USB Driver](https://developer.android.com/studio/run/win-usb)

Recovery does not request automatic WinUSB binding. A fresh Windows installation may need the Google USB Driver. In **Apply update → Apply from ADB**, run `adb devices`. Require one tablet marked `sideload` before sending the ZIP.

If either Google interface is missing, extract Google’s USB Driver. In **Device Manager → Properties → Details → Hardware Ids**, find the USB ID for the current mode. Select that device, then **Update driver → Browse my computer for drivers**. Select the extracted Google USB Driver folder containing `android_winusb.inf`, check **Include subfolders** and click **Next**. Look for Google’s signed **Android Composite ADB Interface** for either hardware ID. Leave the composite parent and unrelated devices alone. Reconnect and run `adb devices` again. Stop unless the expected state appears.

First-time Windows setup, the Zadig window, this fallback, Samsung driver rollback, and manual Odin Recovery transfer lack a hardware test. [Google USB Driver](https://developer.android.com/studio/run/win-usb) · [Windows driver installation](https://developer.android.com/studio/run/oem-usb)

## Release files for 24.0-20261127

Build **1795815178** uses kernel source commit `267b841d277ae5d4869cc198aefec2abc630592c`. Check each download’s byte count and SHA-256 against this table.

| Release file | Bytes | SHA-256 |
| --- | ---: | --- |
| `lineage-24.0-20261127-UNOFFICIAL-gta2swifi.zip` | 1,047,707,932 | `c548d85b95cb8e347512f70856f78f8f478d4b19077f38a5df4190975c3d6549` |
| `recovery.img` | 31,029,264 | `d550ba8e6e948ec7968c8db67aede30d39af14d7b00994124551ceb3787aa153` |
| `recovery.img.sig` | 256 | `3c0cf3b83603d0b296b820b67471072acb33871a895aa05479b223793f254133` |
| `releasekey.x509.pem` | 1,265 | `cc3f579199ec05a9937656832c4a975c5dfbfb55012b606232ec9a188e1d44d9` |
| `SHA256SUMS` | 361 | `e7a636c2e271cbb5f7afd01feb1aa81290486b2e1d3e67ea986b734e5ca21e00` |

## Prepare

1. In **Settings → About tablet**, check for **SM-T380** and 16 GB storage. Proceed only with the 2017 Wi-Fi model, board revision 05, on Samsung Android 9. Record your original Samsung sales region (CSC) from **Software information → Service provider software version** if shown. Keep the complete matching Samsung firmware and access to a Windows PC with Odin, the Samsung flashing tool, for recovery. The only restore with a hardware result used Heimdall 2.1.0 on Debian 13 (see **Return to Samsung stock**). Use Samsung Software Update or obtain the matching regional package from Samsung’s firmware service with Bifrost. Verify the exact model, region and bootloader version. Obtain Odin through a trusted Samsung service channel, or use the linked Heimdall release for the Recovery step. Avoid repackaged flashing tools. [Samsung version record](https://doc.samsungmobile.com/SM-T380/000175171229/eng.html) · [Bifrost](https://github.com/zacharee/Bifrost/releases)
2. Copy photos, downloads, documents, app backups and account recovery codes to another device. Open the copies there. Check that you can sign in to the tablet’s Google and Samsung accounts. In Samsung Settings, open **Accounts and backup → Accounts**, select each account and choose **Remove account**. Charge the battery.
3. From the GitHub release page, download the system ZIP, `recovery.img`, `recovery.img.sig`, `releasekey.x509.pem` and `SHA256SUMS` for **24.0-20261127**. Stop if the page or any file is unavailable. In the installer checkout, compare `git rev-parse HEAD` with the full commit on the release page. Run `openssl x509 -in releasekey.x509.pem -noout -fingerprint -sha256` and compare all 64 hexadecimal digits with its certificate fingerprint (ignore colons and letter case). Stop on a mismatch.

   Run `sha256sum -c SHA256SUMS` on Linux, `shasum -a 256 -c SHA256SUMS` on macOS, or compare each file’s PowerShell `Get-FileHash -Algorithm SHA256` result with the page.

   Run `openssl x509 -in releasekey.x509.pem -pubkey -noout -out recovery.pub`, then `openssl dgst -sha256 -verify recovery.pub -signature recovery.img.sig recovery.img`. Continue only after **Verified OK**. Recovery verifies the ZIP during installation. Rename the verified ZIP to `rom.zip`. Keep it zipped. [GitHub release and verification values](https://github.com/CitizenEldon/lineageos-sm-t380/releases/tag/24.0-20261127)
4. On the computer, extract [Android Platform-Tools](https://developer.android.com/tools/releases/platform-tools). Put the verified `rom.zip` and `recovery.img` in that folder. Open a terminal there. On Windows, use Command Prompt there. On Linux or macOS, replace `adb` with `./adb` to run the local executable. Connect only this tablet, using a USB **data** cable.
5. On Samsung Android, open **Settings → About tablet → Software information**. Tap **Build number** seven times. Open **Settings → Developer options**. Turn on **OEM unlocking** if it is off. On a previously unlocked tablet it may say “Bootloader already unlocked”. If the switch is missing or blocked, stop in Samsung Android and follow the Wi-Fi check at the top of this guide. Continue only once the switch is on or shows “Bootloader already unlocked”. Enable **USB debugging** and approve your computer on the tablet.
6. Run each command in order. Expect one tablet labelled `device`, then `5` for revision 05 and `T380DXS4CUD3` for the bootloader. Stop on a missing or different value. If the bootloader differs, check **Settings → Software update** in Samsung Android. Proceed only when the verified regional firmware reports CUD3 and revision 05. A region already on a higher bootloader revision may have no supported path to CUD3.

   ```sh
   adb devices
   adb -d shell getprop ro.boot.revision
   adb -d shell getprop ro.bootloader
   ```

On Windows 11, all ten installer steps passed from Samsung Android 9. The installer read the model, board revision, bootloader, Android version, battery level, and data size through Samsung’s USB driver. Not confirmed on this route: the region and account menus, turning **OEM unlocking** on, partition sizes other than data, and automatic Recovery replacement by Samsung Android. Native Linux and macOS installs remain untested. [Test record](RELEASE-NOTES.md)

## Put LineageOS Recovery on the tablet

Recovery installs the system ZIP. **Flashing a custom image permanently trips the Samsung Knox warranty bit.** This hardware flag records custom software and can disable Samsung security services. The test tablet’s flag was already tripped and stayed tripped after the XAR restore. The first trip and the effects on individual Samsung services remain untested.

1. Power off. Hold **Volume Down + Home + Power**. At the warning screen press **Volume Up**. Require **Product Name: SM-T380** in Download Mode. Read the small status text. Stop on **FRP LOCK: ON**, **OEM LOCK: ON**, or **KG STATE** or **RMM STATE** showing **Prenormal** or **Locked**. These are Samsung account or custom-image locks. To leave Download Mode, hold **Power + Volume Down** until restart. For **KG STATE: Prenormal**, return to Samsung Android, join Wi-Fi with automatic date and time on, and recheck Developer options and the Download Mode status before flashing.
2. Choose one method and keep the tablet connected until the transfer finishes.

   - **Windows (Odin).** Install the [Samsung USB driver](https://developer.samsung.com/android-usb-driver). Package the verified image with `tar --format=ustar -cf recovery.tar recovery.img` on a computer with tar. Open Odin, wait for a coloured **ID:COM** box, and select **AP → recovery.tar**. Leave the other slots empty. Under **Options**, clear **Auto Reboot** and **Re-Partition**. Click **Start** and wait for **PASS!**. With Auto Reboot off, the tablet stays on the download screen.
   - **Linux or macOS (Heimdall).** Install [Heimdall](https://git.sr.ht/~grimler/Heimdall). Run `heimdall detect`. Once Heimdall detects the tablet, run `heimdall flash --RECOVERY recovery.img --no-reboot`. Wait for the transfer and session to finish.

3. In Download Mode, hold **Power + Home + Volume Down** for about seven seconds. When the screen goes black, keep **Power and Home** held and switch immediately from **Volume Down** to **Volume Up**. Release all three buttons the moment **LineageOS Recovery** appears (about ten seconds). In the test, holding them too long started Samsung Android.

   If the Download Mode warning appears, press **Volume Up** once to enter Download Mode. Nothing is written there during this step. Repeat the whole button sequence. Do not press **Volume Down** at the warning. It restarts the installed system.

   Check both Recovery title lines. They must read `Version 24.0 (20261127)` and `Product name - gta2swifi`. Stop if either differs. If Samsung Android or LineageOS starts, it writes its own Recovery back. At the installer’s Recovery checkpoint, answer `SAMSUNG` for one retry. The installer checks Download Mode and writes Recovery again. For a manual install, repeat from step 1. In Recovery, use **Volume** to move and **Power** to select. The retry after a missed button transition worked on Windows. The retry from the Download Mode warning screen has simulation coverage only.

## Install the system

1. **First installation or move from a software-key build.** Select **Factory reset → Format data/factory reset**. Confirm you have an external backup, then select **Format data**. Wait for the successful format message and return to the main menu. Stop on a mount or format error.
2. Select **Apply update → Apply from ADB**. When Recovery asks for a package, run the commands below. Require one device labelled `sideload` before sending the ZIP. If it is missing on Windows, follow [Check adb on Windows](#check-adb-on-windows) and repeat the first command.

   ```sh
   adb devices
   adb -d sideload rom.zip
   ```

3. Wait for Recovery to finish. Computer progress can stop near 47%. The adb source allows `adb sideload` to exit with code 0 even if Recovery rejects the install. A transfer error can give a nonzero exit code. On the **tablet**, require `Install from ADB complete` with status `0`. On a signature error or nonzero status, stay in Recovery. If asked **Install anyway?**, choose **No**.
4. Select **Reboot system now**. Allow up to 15 minutes for the LineageOS animation and setup screen. Select your local time zone on the Date & time screen if needed. Complete setup and open **Settings → About tablet** to check the LineageOS version. This guide installs the base system without Google apps. [Release notes](RELEASE-NOTES.md)

## Updating an existing installation

**Moving to this release from Samsung software, a development build, or another ROM requires a clean install.** Back up, use the matching public Recovery and follow **Install the system**, including **Format data**. Create a new PIN. Apps must recreate keys they cannot export. Streaming apps may need a new Widevine licence.

To keep your data across an update, check that the new release notes list your installed public build as compatible. Check **Settings → About tablet**. If you cannot identify the build, authorize your computer and run `adb -d shell getprop ro.build.version.incremental`. Follow the update instructions for that release.

In **Updater → menu → Preferences**, leave **Update recovery** on to keep Recovery matched to Android. Enabling it checks Recovery immediately and replaces a different image. Android also checks on first boot after an update. Turn it off only to keep a different Recovery. A complete update between public releases remains untested with either setting.

## If a step fails

An interrupted Recovery write, partial transfer, lost cable, failed format, rejected ZIP, and sideload retry lack a hardware test.

| What you see | What to do |
| --- | --- |
| No device or `unauthorized` in Android | Unlock the tablet and accept the USB debugging prompt. Reconnect with a known data cable. On Windows, use the Samsung driver for stock Android or the [adb driver instructions](#check-adb-on-windows) for LineageOS. Run `adb devices` again. |
| **Custom binary blocked by FRP lock** or **Only official released binaries are allowed** | Stop. Restart Samsung Android, check that OEM unlocking is on and that you removed all Google and Samsung accounts, and recheck Download Mode before retrying. |
| No ID:COM box or Heimdall handshake error | Check that the tablet shows Download Mode. Re-enter it and retry with a data cable. If Heimdall still fails, use the Windows procedure. |
| Android starts after flashing, or Samsung Recovery opens | If Android started, answer `SAMSUNG` at the installer’s Recovery checkpoint. For a manual install or Samsung Recovery, repeat the Recovery flash and button sequence above. |
| Power + Volume Down returns to Recovery | This occurs only if Android started Recovery, for example through **Restart → Recovery**. Select **Reboot system now** in Recovery to start Android. |
| No `sideload` device, or ZIP cannot be opened | Select **Apply from ADB** again. Follow [Check adb on Windows](#check-adb-on-windows) if applicable. Check the data cable and the folder containing `rom.zip`. |
| Signature failure, wrong model or failed wipe | Record the exact message and both build names. Recheck the model, release files and verification results. Stop if the ZIP fails verification. |
| Repeated restarts or no setup screen | Return to Recovery with **Power + Home + Volume Up**. Release all buttons as soon as Recovery appears. Record the error, bootloader and build. Preserve data when diagnosing an update. After a first installation with an external backup, repeat the format and sideload once. If it still fails, use the stock restore procedure. |

## Return to Samsung stock

**This restore erases the tablet.** You need an intact CUD3 bootloader, matching firmware for the original sales region, a verified external backup, and access to the accounts used on the tablet.

Heimdall 2.1.0 on Debian 13 restored all six XAR images in 4 min 44 s. The 8,192-byte live PIT passed the comparison with the 7,148-byte factory PIT. The restore used `adb reboot bootloader` from LineageOS instead of the buttons, and nobody checked the Download Mode screen at entry. On this release, `adb reboot bootloader` reached Download Mode in about 12 seconds. `adb reboot download` restarted LineageOS.

The buttons reached Samsung Recovery on the first attempt. Samsung Android 9 (`PPR1.180610.011.T380DXS4CUD3`) completed setup with region XAR/USA and a full-size data partition (about 11.1 GB). Wi-Fi and USB debugging worked, and Knox stayed tripped. Odin restore, Heimdall restore on Windows or macOS, other regions, account recovery, and restores with a Samsung or Google account remain untested. [Release test record](https://github.com/CitizenEldon/lineageos-sm-t380/releases/tag/24.0-20261127)

1. Charge to at least 50%, remove removable storage, and connect only this tablet with a direct data cable. Check the model, board, bootloader and original region as in **Prepare**. For XAR, the system and bootloader are `T380DXS4CUD3` and the regional component is `T380XAR4CUA2`. Stop if the firmware, region or partition layout differs.
2. Unzip the firmware. Open the matching `AP_…tar.md5` and regular `CSC_…tar.md5` as tar archives, for example with 7-Zip. Extract only the six listed images into an empty folder. From the regular CSC, also extract the partition information table (PIT) to compare with the tablet. The XAR table is `GTA2SWIFI_SEA_OPEN.pit`. Leave BL, HOME_CSC, AP/persist, radio firmware and update metadata alone.

   | Source | Images to extract |
   | --- | --- |
   | AP | `recovery.img.lz4`, `system.img.ext4.lz4`, `userdata.img.ext4.lz4`, `boot.img.lz4` |
   | Regular CSC | `hidden.img.ext4.lz4`, `cache.img.ext4.lz4` |

3. Enter Download Mode and check **PRODUCT NAME: SM-T380**. Use Heimdall to read the live table before either transfer. On Windows Heimdall needs WinUSB on the **Download Mode device** (`04E8:685D`). In Zadig select **Options → List All Devices**, clear **Ignore Hubs or Composite Parents**, verify the USB ID and select the physical device with no interface number. Install WinUSB for that device only. Run `heimdall download-pit --output live.pit --no-reboot`.

   Check the 7,148-byte XAR factory PIT against its SHA-256. The live PIT must match the complete factory file except for any trailing zeros added by Heimdall. For XAR, run this command in the folder containing both PIT files. Outside Windows, use `python3` in place of `py -3`. Stop on any mismatch or uncertain identity.

   ```text
   py -3 -c "import hashlib, pathlib, sys; f=pathlib.Path('GTA2SWIFI_SEA_OPEN.pit').read_bytes(); live=pathlib.Path('live.pit').read_bytes(); sys.exit(0 if hashlib.sha256(f).hexdigest()=='d9b076d2482894de7413192ad05bbc483a4d87de8c02a3781954c8277bdaf38d' and live.startswith(f) and not any(live[len(f):]) else 'PIT mismatch: stop')"
   ```

4. Choose **one** transfer method. Keep the backup and log. Leave the cable connected until the transfer ends.

   **Windows with Odin.** Create two restricted tar files in the folder containing the six compressed images. Check each tar with `tar -tf`. Its contents must match the corresponding command below. The original AP contains additional partitions, and the regular CSC contains a PIT. Never load those whole archives for this six-partition restore.

   ```powershell
   tar --format=ustar -cf restore-AP.tar recovery.img.lz4 system.img.ext4.lz4 userdata.img.ext4.lz4 boot.img.lz4
   tar --format=ustar -cf restore-CSC.tar hidden.img.ext4.lz4 cache.img.ext4.lz4
   ```

   After the PIT read, start a fresh Download Mode session. In Device Manager, check the hardware ID `04E8:685D`. Open **Properties → Driver → Roll Back Driver**, or **Update driver → Browse my computer → Let me pick**, and select the Samsung USB composite driver.

   Open an Odin version with Samsung LZ4 support and wait for a coloured **ID:COM** box. Put `restore-AP.tar` in **AP** and `restore-CSC.tar` in **CSC**. Leave **BL**, **CP**, **USERDATA** and **PIT** empty. Clear **Auto Reboot**, **Re-Partition** and **NAND Erase**. Click **Start** once and wait for **PASS!**. Stop on any other result.

   **Heimdall.** Stay in the Download Mode session used for the PIT read. On Windows, keep WinUSB. Decode each of the six LZ4 members with the LZ4 command-line tool, for example `lz4 -d recovery.img.lz4 recovery.img`. Repeat for each filename in the table, dropping only the final `.lz4` for the output. Keep the four ext4 files in Samsung’s sparse format. Run the transfer as one command.

   ```text
   heimdall flash --resume --no-reboot --pit live.pit --RECOVERY recovery.img --SYSTEM system.img.ext4 --HIDDEN hidden.img.ext4 --CACHE cache.img.ext4 --USERDATA userdata.img.ext4 --BOOT boot.img
   ```

   Wait for six successful uploads and a successful session close. The PIT identifies the partitions for Heimdall. Leave repartitioning off. If either transfer fails, keep the log and Download Mode screen. Stop before booting a partially written system.

5. After success, hold **Power + Home + Volume Down** until the display goes black, then switch **Down** to **Up** while holding Power and Home. Release all buttons as soon as Samsung Recovery appears. Let Samsung Recovery apply the regional configuration and resize storage. Stop on any mount, verification or resize error. After both steps succeed, choose **Reboot system now** if needed. In Samsung setup verify Android 9, bootloader CUD3, region, 16 GB capacity, Wi-Fi and USB before restoring personal files.
