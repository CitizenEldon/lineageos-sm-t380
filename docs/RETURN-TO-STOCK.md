# Return to Samsung software

Use this guide to restore Samsung Android 9 on an SM-T380 running this project’s LineageOS. You need a computer and must be able to type commands in a terminal (PowerShell on Windows).

> **Warning.** Restoring erases everything and leaves the Knox flag (Samsung’s permanent record of modified software) set. If a transfer fails halfway, the tablet may not start. This guide has no tested next step for that failure. Stop if any file name, check or screen differs from this guide.

One restore was tested on one US (XAR) tablet with Heimdall 2.1.0 on Debian 13 Linux. Odin (Samsung’s Windows restore tool), Heimdall on Windows or macOS, other sales regions, account recovery and restores with a Google or Samsung account on the tablet are untested.

## 1. Get the firmware and tools

Get the firmware (Samsung’s software for your tablet). If you have not installed LineageOS yet, get it first.

1. Find the three-letter code for the region where the tablet was sold. On Samsung Android, check **Settings → About tablet → Software information → Service provider software version**, or use the entry you wrote down before installation. If you do not have it, find out where the tablet was sold. Reading the region from LineageOS is untested.
2. Get firmware for **SM-T380**, your region and bootloader **T380DXS4CUD3** (the version of the software that starts the tablet).
   - Install [Bifrost](https://github.com/zacharee/Bifrost/releases) from its releases page. Enter the model and region, check that the version offered includes `T380DXS4CUD3`, then download the firmware from Samsung.
   - For XAR, match system and bootloader `T380DXS4CUD3` and regional version `T380XAR4CUA2`. [Samsung’s version record](https://doc.samsungmobile.com/SM-T380/000175171229/eng.html)
3. Keep the firmware ZIP on the computer. It contains files whose names start with `AP_`, `BL_`, `CSC_` and `HOME_CSC_`.
4. Install the tools:
   - **Heimdall** transfers the software to the tablet. On Windows check the copy the agent installed for the LineageOS installation with `heimdall version` in PowerShell. On Debian or Ubuntu install `heimdall-flash`. On macOS build it from the [Heimdall source](https://git.sr.ht/~grimler/Heimdall).
   - **[LZ4](https://github.com/lz4/lz4/releases)** to unpack `.lz4` files, and **Python 3** to check the storage layout.
   - A program that opens tar archives (bundles of files, like ZIPs). On Windows, [7-Zip](https://www.7-zip.org/) opens a `.tar.md5` file through **right-click → 7-Zip → Open archive**.
   - Android Platform-Tools if you want to use its USB command, adb, instead of the tablet buttons in section 4.

If you use Odin, you still need Heimdall for the storage check in section 4. Get Odin from a Samsung service source you trust. It must support Samsung’s LZ4 files.

## 2. Prepare the tablet

1. Back up anything you want to keep to another device and open the copies there.
2. Make sure you know the passwords of the accounts you will use on the tablet afterwards.
3. Charge the battery to at least 50%.
4. Take out the microSD card.
5. Connect only this tablet to the computer, with a data cable plugged straight into the computer.

## 3. Extract the six images

Each image is a file for one part of the tablet’s storage.

1. Unzip the firmware.
2. Open `AP_….tar.md5` as a tar archive and extract only the four files below into a new, empty folder. On Linux or macOS, open a terminal in that folder and enter `tar -xf` followed by the full archive path in quotes and the listed file names, separated by spaces:
   `recovery.img.lz4`, `system.img.ext4.lz4`, `userdata.img.ext4.lz4`, `boot.img.lz4`
3. Open `CSC_….tar.md5` (the file **without** `HOME_`). Extract these two files into the same folder:
   `hidden.img.ext4.lz4`, `cache.img.ext4.lz4`
4. From that same `CSC_` archive, extract the storage layout file (`.pit`). For XAR its name is `GTA2SWIFI_SEA_OPEN.pit`.

Leave `BL_`, `HOME_CSC_` and all other files in `AP_` and `CSC_` untouched. Do not write the bootloader.

## 4. Enter Download Mode and compare the partition table

In Download Mode the tablet accepts software over USB. Before writing anything, compare the tablet’s storage layout (partition table or PIT) with the one in the firmware.

1. Enter Download Mode in one of two ways:
   - **Buttons.** Power the tablet off. Hold **Volume Down + Home + Power** until the warning screen appears, then press **Volume Up**.
   - **adb, from LineageOS with USB debugging on.** Run `adb reboot bootloader`. Allow about 12 seconds for Download Mode. Using `adb reboot download` can restart LineageOS instead.
2. Check that the screen shows **PRODUCT NAME: SM-T380**.
3. **Windows only.** For Heimdall to read the table, Windows must use WinUSB, the driver that connects it to the tablet in Download Mode. Follow [Change the driver with Zadig](INSTALL.md#change-the-driver-with-zadig).
4. Open a terminal in the folder with the six images (on Windows, type `powershell` in File Explorer’s address bar and press Enter). Read the tablet’s table:

   ```sh
   heimdall download-pit --output live.pit --no-reboot
   ```

5. For XAR, compare the tables with this command in the same folder. On Linux or macOS use `python3` in place of `py -3`.

   ```text
   py -3 -c "import hashlib, pathlib, sys; f=pathlib.Path('GTA2SWIFI_SEA_OPEN.pit').read_bytes(); live=pathlib.Path('live.pit').read_bytes(); sys.exit(0 if hashlib.sha256(f).hexdigest()=='d9b076d2482894de7413192ad05bbc483a4d87de8c02a3781954c8277bdaf38d' and live.startswith(f) and not any(live[len(f):]) else 'PIT mismatch: stop')"
   ```

   A match prints nothing. If the command prints `PIT mismatch: stop`, stop without writing and hold **Power + Volume Down** to leave Download Mode.

Other regions have no tested comparison. The two tables must match byte for byte except for zeros Heimdall adds at the end of the tablet’s table. If you cannot confirm that, stop before writing and [ask for help in an issue](https://github.com/CitizenEldon/lineageos-sm-t380/issues). Include your sales region.

## 5. Write the six images

Choose one method. Keep the terminal output and leave the cable connected until the transfer ends. If the transfer fails with either method, stop and leave the tablet in Download Mode. Do not start a partly written system. There is no tested next step.

### Heimdall (tested on Linux)

Stay in the Download Mode session from step 4. Heimdall restores on Windows and macOS are untested. On Windows keep the WinUSB driver.

1. Unpack the six files with LZ4:

   ```sh
   lz4 -d recovery.img.lz4 recovery.img
   lz4 -d boot.img.lz4 boot.img
   lz4 -d system.img.ext4.lz4 system.img.ext4
   lz4 -d userdata.img.ext4.lz4 userdata.img.ext4
   lz4 -d hidden.img.ext4.lz4 hidden.img.ext4
   lz4 -d cache.img.ext4.lz4 cache.img.ext4
   ```

   Use the four unpacked `.ext4` files as they are, without converting them.
2. Write all six in one command:

   ```text
   heimdall flash --resume --no-reboot --pit live.pit --RECOVERY recovery.img --SYSTEM system.img.ext4 --HIDDEN hidden.img.ext4 --CACHE cache.img.ext4 --USERDATA userdata.img.ext4 --BOOT boot.img
   ```

3. Wait for six successful uploads and the message that the session ended.

### Odin (Windows, untested)

1. In the folder with the six `.lz4` files, pack them into two archives:

   ```powershell
   tar --format=ustar -cf restore-AP.tar recovery.img.lz4 system.img.ext4.lz4 userdata.img.ext4.lz4 boot.img.lz4
   tar --format=ustar -cf restore-CSC.tar hidden.img.ext4.lz4 cache.img.ext4.lz4
   ```

2. Run `tar -tf restore-AP.tar` and `tar -tf restore-CSC.tar`. Each list must match its command above exactly. Never load the original `AP_` or `CSC_` files into Odin.
3. Hold **Power + Volume Down** to leave Download Mode, then enter it again for a fresh Odin session.
4. Give the tablet back its Samsung driver. In **Device Manager**, right-click the tablet and open **Properties → Details → Hardware Ids**. Check for `VID_04E8` and `PID_685D` (`04E8:685D`). Only on that device, open the **Driver** tab and choose **Roll Back Driver**. If that is greyed out, choose **Update driver → Browse my computer → Let me pick** and select the Samsung USB composite driver installed during setup.
5. Open Odin and wait for a coloured **ID:COM** box.
6. Put `restore-AP.tar` in **AP** and `restore-CSC.tar` in **CSC**. Leave **BL**, **CP**, **USERDATA** and **PIT** empty.
7. Under **Options**, clear **Auto Reboot**, **Re-Partition** and **NAND Erase**.
8. Click **Start** once and wait for **PASS!**.

## 6. Start Samsung Recovery and finish

Samsung Recovery is the tablet menu that finishes the restore.

1. On the Download Mode screen, hold **Power + Home + Volume Down** until the screen goes black. Keep **Power** and **Home** held and move from **Volume Down** to **Volume Up**. Let go of all buttons as soon as Samsung’s Recovery appears.
2. Let Samsung Recovery apply the regional settings and resize storage. Look for “Installing system update”, then Samsung setup. Stop on a mount, verification or resize error. If Recovery returns to its menu, select **Reboot system now**.
3. Complete Samsung setup. Before copying files back, open **Settings → About tablet** and check Android 9, bootloader T380DXS4CUD3, your region and 16 GB. Check that Wi-Fi and USB work.

To install LineageOS again, the tablet may need time online before **OEM unlocking** appears in Developer options. Follow [Back up and prepare the tablet](INSTALL.md#part-4-back-up-and-prepare-the-tablet) for that setting.
