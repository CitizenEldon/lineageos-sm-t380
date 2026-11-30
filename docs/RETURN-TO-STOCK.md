# Return to Samsung software

This guide puts Samsung Android 9 back on an SM-T380 that runs LineageOS from this project. Terms such as Download Mode and Heimdall are explained in the [install guide](INSTALL.md#how-the-install-works).

> **Warning.** This erases everything on the tablet. It does not clear the Knox flag. It writes six parts of the tablet’s storage. If a transfer fails halfway, the tablet may not start, and this guide has no tested next step. Stop whenever a file name, a check or a screen differs from what this guide says.

**What was tested.** One restore, on the test tablet (sales region XAR, United States), with Heimdall 2.1.0 on a computer running Debian 13 Linux. It took 4 min 44 s, and Samsung Android 9 then completed its setup with Wi-Fi and USB debugging working. Not tested: Odin; Heimdall on Windows or macOS; other sales regions; account recovery; and a tablet that had a Samsung or Google account on it. This guide assumes you can work in a terminal.

## 1. Get the firmware and tools

Do this step before you install LineageOS, so that you have the firmware before you need it.

1. Find your sales region, a three-letter code such as XAR. On Samsung Android it is part of **Settings → About tablet → Software information → Service provider software version**. The install guide asks you to write that entry down. If you never saw it, find out where the tablet was sold; this guide has no tested way to read it from LineageOS.
2. Download the complete Samsung firmware for model **SM-T380**, your region, and bootloader version **T380DXS4CUD3**.
   - [Bifrost](https://github.com/zacharee/Bifrost/releases) is a program that downloads firmware from Samsung’s own firmware service. Install it from its releases page, enter the model and the region, and check the version it offers before you download.
   - For region XAR, the system and bootloader version is `T380DXS4CUD3` and the regional part is `T380XAR4CUA2`. [Samsung’s version record](https://doc.samsungmobile.com/SM-T380/000175171229/eng.html) lists the versions. Only region XAR has been tested.
3. Keep the firmware ZIP on the computer. It contains files whose names start with `AP_`, `BL_`, `CSC_` and `HOME_CSC_`.
4. Install the tools:
   - **Heimdall.** On Windows, the agent installed it during the LineageOS install; check with `heimdall version` in PowerShell. On Debian or Ubuntu it is the package `heimdall-flash`. On macOS, build it from the [Heimdall source](https://git.sr.ht/~grimler/Heimdall).
   - The **[LZ4](https://github.com/lz4/lz4/releases)** command-line tool, which unpacks Samsung’s `.lz4` files, and **Python 3**.
   - A program that opens tar archives. On Windows, [7-Zip](https://www.7-zip.org/) opens a `.tar.md5` file through **right-click → 7-Zip → Open archive**.
   - Android Platform-Tools (for adb), if you want to enter Download Mode without the buttons.

On Windows you can transfer with Odin instead of Heimdall, but you still need Heimdall once, to read the tablet’s partition table in step 4. Use an Odin version that supports Samsung’s LZ4 files, from a Samsung service source you trust.

## 2. Prepare the tablet

1. Back up anything you want to keep to another device and open the copies there.
2. Make sure you know the passwords of the accounts you will use on the tablet afterwards.
3. Charge the battery to at least 50%.
4. Take out the microSD card.
5. Connect only this tablet to the computer, with a data cable plugged straight into the computer.

## 3. Extract the six images

1. Unzip the firmware.
2. Open the `AP_….tar.md5` file as a tar archive and extract these four files into a new, empty folder:
   `recovery.img.lz4`, `system.img.ext4.lz4`, `userdata.img.ext4.lz4`, `boot.img.lz4`
3. Open the `CSC_….tar.md5` file, the one **without** `HOME_` in its name, and extract these two files into the same folder:
   `hidden.img.ext4.lz4`, `cache.img.ext4.lz4`
4. From the same `CSC_` file, also extract the partition table, a file ending in `.pit`. For region XAR it is `GTA2SWIFI_SEA_OPEN.pit`.

Take nothing else. Leave the `BL_` and `HOME_CSC_` files, and every other file inside `AP_` and `CSC_`, untouched. This procedure never writes the bootloader.

## 4. Enter Download Mode and compare the partition table

The partition table (PIT) describes how the tablet’s storage is divided. Comparing the tablet’s table with the one from the firmware shows that the firmware’s table matches the tablet’s before anything is written.

1. Enter Download Mode in one of two ways:
   - **Buttons.** Power the tablet off. Hold **Volume Down + Home + Power** until the warning screen appears, then press **Volume Up**.
   - **adb, from LineageOS with USB debugging on.** Run `adb reboot bootloader`. Download Mode appears after about 12 seconds. (`adb reboot download` does not work on this release; it only restarts LineageOS.)
2. Check that the screen shows **PRODUCT NAME: SM-T380**.
3. **Windows only.** Heimdall needs the WinUSB driver for the tablet in Download Mode. Follow [Change the driver with Zadig](INSTALL.md#change-the-driver-with-zadig) in the install guide.
4. In a terminal in the folder with the six images, read the tablet’s table:

   ```sh
   heimdall download-pit --output live.pit --no-reboot
   ```

5. Compare it with the firmware’s table. For region XAR, run this command in the same folder. On Linux or macOS type `python3` instead of `py -3`.

   ```text
   py -3 -c "import hashlib, pathlib, sys; f=pathlib.Path('GTA2SWIFI_SEA_OPEN.pit').read_bytes(); live=pathlib.Path('live.pit').read_bytes(); sys.exit(0 if hashlib.sha256(f).hexdigest()=='d9b076d2482894de7413192ad05bbc483a4d87de8c02a3781954c8277bdaf38d' and live.startswith(f) and not any(live[len(f):]) else 'PIT mismatch: stop')"
   ```

   The command prints nothing when the tables match. If it prints `PIT mismatch: stop`, stop: do not write anything. Hold **Power + Volume Down** to leave Download Mode.

For another region there is no tested comparison. The tablet’s table must equal the firmware’s `.pit` file byte for byte, apart from zeros that Heimdall adds at the end. If you cannot prove that, stop.

## 5. Write the six images

Choose one method. Keep the cable connected until the transfer ends, and keep the terminal output.

### Heimdall (tested on Linux)

Stay in the Download Mode session from step 4. On Windows, keep the WinUSB driver.

1. Unpack each of the six files with LZ4. The output name is the input name without `.lz4`:

   ```sh
   lz4 -d recovery.img.lz4 recovery.img
   lz4 -d boot.img.lz4 boot.img
   lz4 -d system.img.ext4.lz4 system.img.ext4
   lz4 -d userdata.img.ext4.lz4 userdata.img.ext4
   lz4 -d hidden.img.ext4.lz4 hidden.img.ext4
   lz4 -d cache.img.ext4.lz4 cache.img.ext4
   ```

   Do not convert the four `.ext4` files any further.
2. Write all six in one command:

   ```text
   heimdall flash --resume --no-reboot --pit live.pit --RECOVERY recovery.img --SYSTEM system.img.ext4 --HIDDEN hidden.img.ext4 --CACHE cache.img.ext4 --USERDATA userdata.img.ext4 --BOOT boot.img
   ```

3. Wait for six successful uploads and the message that the session ended. In the test this took under five minutes.

### Odin (Windows, untested)

1. In the folder with the six `.lz4` files, pack them into two archives:

   ```powershell
   tar --format=ustar -cf restore-AP.tar recovery.img.lz4 system.img.ext4.lz4 userdata.img.ext4.lz4 boot.img.lz4
   tar --format=ustar -cf restore-CSC.tar hidden.img.ext4.lz4 cache.img.ext4.lz4
   ```

2. Run `tar -tf restore-AP.tar` and `tar -tf restore-CSC.tar`. Each must list exactly the files named in its command above. Never load the original `AP_` or `CSC_` files into Odin for this procedure: they contain more than the six images.
3. Leave Download Mode with **Power + Volume Down** and enter it again, so that Odin gets a fresh session.
4. Give the tablet back its Samsung driver. In **Device Manager**, find the device with hardware ID `04E8:685D`, open **Properties → Driver** and choose **Roll Back Driver**. If that is greyed out, choose **Update driver → Browse my computer → Let me pick** and select the Samsung USB composite driver.
5. Open Odin and wait for a coloured **ID:COM** box.
6. Put `restore-AP.tar` in **AP** and `restore-CSC.tar` in **CSC**. Leave **BL**, **CP**, **USERDATA** and **PIT** empty.
7. Under **Options**, clear **Auto Reboot**, **Re-Partition** and **NAND Erase**.
8. Click **Start** once and wait for **PASS!**.

If either method reports a failure, keep the output and leave the tablet on the Download Mode screen. Stop there, and do not start a partly written system. This guide has no tested next step after a failed transfer.

## 6. Start Samsung Recovery and finish

1. On the Download Mode screen, hold **Power + Home + Volume Down** until the screen goes black. Keep **Power** and **Home** held and move from **Volume Down** to **Volume Up**. Let go of all buttons as soon as Samsung’s Recovery appears.
2. Samsung’s Recovery applies the regional settings and resizes the storage by itself. In the test it showed “Installing system update”, and Samsung setup followed. Stop if it reports a mount, verification or resize error. If it returns to its menu instead, select **Reboot system now**.
3. Go through Samsung setup. Before you copy your files back, check in **Settings → About tablet** that the tablet reports Android 9, bootloader version T380DXS4CUD3, your region and 16 GB, and that Wi-Fi and USB work.

After a restore, **OEM unlocking** (the Samsung setting that allows other software) can be missing from Developer options until the tablet has been online. The [install guide](INSTALL.md#part-4-back-up-and-prepare-the-tablet) explains what to do if you want to install LineageOS again.
