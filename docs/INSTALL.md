# Install LineageOS 24.0 on the Samsung SM-T380

Use this guide to replace Samsung Android 9 with LineageOS 24.0 (Android 17), release **24.0-20261208**, on the Galaxy Tab A 8.0 (2017) Wi-Fi.

If the tablet already runs LineageOS 24.0-20261127, skip to [Update LineageOS](#update-lineageos).

> A first install erases everything and permanently marks the tablet as modified. If it stops halfway, you may need to finish the install or restore Samsung software before the tablet will start. Follow the parts in order. If a screen or result differs from this guide, stop and see [If a step fails](#if-a-step-fails).

## How the install works

An AI agent, such as OpenCode, Claude Code or Codex, runs commands on your computer. It sets up the tools and starts the installer. The installer downloads LineageOS, checks the files and the tablet, then installs LineageOS over USB. You press the buttons, read the screen and confirm each stage.

A complete first install of this release is [untested](RELEASE-NOTES.md#not-tested). If you cannot use the installer, see [Install by hand](#install-by-hand).

You need a working agent and must type commands exactly as shown. If the install fails after the erase, getting the tablet working again takes more commands. Help from an agent at that point is untested. If you cannot accept that risk, do not start.

## Part 1. Check that your tablet is supported

Do these checks on the tablet while it still runs Samsung Android.

1. Open **Settings → About tablet**. Continue only if the model number is **SM-T380**. Stop for **SM-T385** (LTE).
2. Open **Settings → About tablet → Software information**. **Android version** must be **9**. If it shows an earlier version, update it first with **Settings → Software update**. A Samsung update is irreversible and may replace the bootloader (the program that starts the tablet) with an unsupported version.
3. Use the 16 GB model. If you are unsure, the installer checks the size at its second confirmation (checkpoint 2) and stops on a mismatch.

At checkpoint 2 the installer also checks the board revision (**05**) and bootloader (**T380DXS4CUD3**) before it writes anything. Settings does not show these values. The installer stops if either differs. If Samsung supplies a newer bootloader for your region, there may be no supported way to install this release.

Only the US sales region (XAR) has been tested, on one tablet.

## Part 2. Know what you give up

- A first install erases your apps, photos, files, accounts and settings.
- A first install sets the **Knox flag**, Samsung’s permanent record of modified software. Restoring Samsung software cannot clear it or bring back erased data. Samsung services that depend on Knox can stop working.
- After the install, the bootloader stays unlocked and stops checking the software at startup. Someone holding the tablet could replace Android and capture your PIN.
- Banking, work and streaming apps that require certification may refuse to run.
- This release does not include Google apps or the Play Store.
- [Returning to Samsung software](RETURN-TO-STOCK.md) is tested only on Linux.

The [release notes](RELEASE-NOTES.md) list what works, what does not and what was never tested.

## Part 3. Gather what you need

- A Windows 11 computer where you can install programs. For Linux or macOS, see Part 5.
- A USB-C **data** cable. Plug it straight into the computer. Avoid hubs and charge-only cables. Use the same port throughout or the installer stops.
- Internet access for a download of about 1.1 GB.
- An agent, installed and signed in. Part 5 checks that it can run commands.
- A second device or drive for your backup.
- The passwords for the tablet’s Google and Samsung accounts.
- The complete Samsung software (**firmware**) for your model and sales region. Get it in Part 4, with your agent’s help if needed. Without it, a failed install after the erase may leave the tablet unusable. The installer asks you to confirm access to Windows with Odin, Samsung’s [restore tool](RETURN-TO-STOCK.md). You do not need to set up or run Odin for this install.
- Time for computer setup. Once you reach the erase, finish the transfer and first start in one sitting (Part 7).

## Part 4. Back up and prepare the tablet

1. Copy your photos, downloads, documents, app backups and account recovery codes to the second device. Move apps that produce sign-in codes, such as authenticator apps, to another device first. Open a few of the copies there to check that they are readable.
2. Sign in to your Google and Samsung accounts on another device to check the passwords. You remove both accounts from the tablet at checkpoint 4.
3. Under **Settings → About tablet → Software information**, write down **Service provider software version**. This menu path is unverified. If the entry is not there, search Settings for it. If Settings has no such entry, record the region as unknown. Use the [firmware guide](RETURN-TO-STOCK.md#1-get-the-firmware-and-tools) to identify your sales region and download the matching firmware now.
4. Remove the microSD card if present.
5. Charge the battery to at least 50%. The installer stops below that.
6. Connect the tablet to Wi-Fi and leave automatic date and time on.
7. In **Settings → About tablet → Software information**, tap **Build number** seven times. **Developer options** now appears in Settings.
8. In **Settings → Developer options**, find **OEM unlocking**, the setting that allows non-Samsung software. Leave it as it is for now.

   | You see | What to do |
   | --- | --- |
   | A switch, on or off | Continue. You turn it on at checkpoint 4. |
   | The note “Bootloader already unlocked” | Continue. |
   | No **OEM unlocking** entry, or a switch you cannot move | Stop. Follow [Missing OEM unlocking](#missing-oem-unlocking). |

## Part 5. Set up the computer

<a id="windows-agent-setup"></a>

### Windows 11

Use PowerShell to type commands on Windows. A driver lets Windows communicate with the tablet. Install the Samsung and Google drivers below. Download Zadig for later, when you may need to change a USB driver. Setup on a computer with none of the tools is untested.

Use a normal PowerShell window except when installing the Google driver.

- *Normal window:* click **Start**, type `PowerShell` and press Enter. It opens in your user folder, for example `C:\Users\Ana`.
- *Administrator window:* click **Start**, type `PowerShell`, right-click **Windows PowerShell** and choose **Run as administrator**. Its title begins with **Administrator**.

To paste into PowerShell, right-click in the window. A command runs when you press Enter.

1. **Check the normal window.** Open one, paste this command and press Enter:

   ```powershell
   ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
   ```

   It must print `False`. The installer refuses administrator windows. If it prints `True`, close the window. From Start open **Terminal**. Use the arrow next to its tabs to open **Settings**, select **Windows PowerShell**, turn off [**Run this profile as Administrator**](https://learn.microsoft.com/en-us/windows/terminal/customize-settings/profile-general#automatically-run-as-administrator) and save. Repeat the check. You can restore the setting after the install.
2. **Check the agent.**
   1. Follow your agent’s instructions to install it and sign in. [OpenCode](https://opencode.ai/docs/) is one option. You need an account, and some agents charge for use. A whole install with an agent guiding the owner is untested.
   2. In the normal window, start the agent the way its documentation says and ask it: `Run the command "git --version" and show me the output.`
   3. Check that the agent runs the command and shows its output. A message that Git is missing is fine at this point. Quit the agent.
   4. Stop if the agent cannot run the command. You need it for Part 7.
3. **Install the Samsung driver** for Samsung Android. Download the [Samsung Android USB driver](https://developer.samsung.com/android-usb-driver) and run its setup program.
4. **Install the Google driver** for Recovery, the tablet menu used to erase data and install Android.
   1. Download the [Google USB Driver](https://developer.android.com/studio/run/win-usb) ZIP file. In File Explorer, right-click it and choose **Extract All**.
   2. Open the extracted folder until you see the file `android_winusb.inf`. Click the address bar of File Explorer and copy the folder’s path.
   3. Open an administrator window. Type `cd`, a space, paste the path inside double quotes, and press Enter. For example: `cd "C:\Users\Ana\Downloads\usb_driver_r13-windows\usb_driver"`.
   4. Run `pnputil /add-driver android_winusb.inf /install`. When Windows asks about software from **Google LLC**, choose **Install**. pnputil then reports that the driver package was added.
   5. Close the administrator window.
5. **Download Zadig.** Save [Zadig](https://zadig.akeo.ie/) and do not open it now. The installer tells you if you need it.

In Part 7 the agent checks for Git (to download the project), Python, OpenSSL, curl, Android Platform-Tools (including adb, the USB command tool) and Heimdall (to write Recovery). It lists missing tools and asks before installing each. After installing a tool, [restart PowerShell and your agent](#after-installing-a-windows-tool). For the package names and user Path steps, the agent can use the [Windows package list](#windows-packages-for-the-agent).

Expect the agent to ask permission for these commands and changes.

- checking a tool’s version, for example `git --version` or `heimdall version`
- installing a missing tool with either package installer, `winget` on Windows or `pacman` inside the MSYS2 toolset
- adding a tool’s folder to your user Path, the list of folders in which Windows looks for programs
- downloading this project with `git clone` and selecting the exact version (commit) on the release page
- running `tools/install.ps1` with `--real` or `--status`

Accept a Windows permission prompt when one of the listed tools starts its setup program.

Refuse and ask why if the agent wants to run `tools/install.ps1` with `--human` or `--reset`, open PowerShell as administrator, or change or delete files outside the project folder (`sm-t380`).

### Linux or macOS

Run the installer as your normal user, without `sudo`. With your approval the agent installs [the packages](AGENT-INSTALL.md#missing-tools) from your Linux distribution or Homebrew on macOS. Neither needs drivers. A complete first install on either is untested.

## Part 6. Optional: rehearse without the tablet

A rehearsal shows the installer’s questions using simulated files and no tablet.

1. Unplug the tablet. Open a normal PowerShell window and run `git clone https://github.com/CitizenEldon/lineageos-sm-t380.git sm-t380-rehearsal`. If PowerShell does not recognize `git`, run `winget install --exact --id Git.Git`, close and reopen PowerShell, then repeat the first command.
2. Run `cd sm-t380-rehearsal`, start your agent and tell it: `Read docs/AGENT-INSTALL.md and rehearse the good scenario.` In this scenario every check passes.
3. In a second normal window run `cd sm-t380-rehearsal`. Answer as in Part 7, starting at checkpoint 2. Every rehearsal message contains **Simulation**. Only type the confirmation word and code. Leave the tablet and Zadig alone.
4. The rehearsal has passed when the agent reports a line that starts with `STEP 10 OK` and ends with `Rehearsal complete. No tablet was used.`

Part 7 creates a separate folder, `sm-t380`. The installer refuses to mix a rehearsal and a real install in one folder.

## Part 7. Install

Start with the tablet on, its screen unlocked, and beside the computer. At checkpoint 2, plug it in. Leave it connected until checkpoint 10 (`STATUS-0`) succeeds.

Before checkpoint 5, you turn on USB debugging and OEM unlocking and remove your accounts. The installer has written nothing yet. **Confirming `DOWNLOAD` at checkpoint 5 authorizes the Recovery write.** The installer writes Recovery after checkpoint 5, or on Windows after checkpoint 6 if it asks for a driver change there. The write permanently sets Knox, and the installer asks for no separate Knox confirmation. After the write, Samsung Android and your data are still on the tablet.

Do checkpoints 8–11 in one sitting. Checkpoint 8 erases your data. Until checkpoint 10 succeeds, the tablet has no working Android. Allow about three minutes for the transfer and up to 15 minutes for the first start.

### Start the installer

1. Open the [release page](https://github.com/CitizenEldon/lineageos-sm-t380/releases/tag/24.0-20261208) and leave it open. Stop if it is missing. Under **Verify before installing**, find the **installer commit** (40 characters identifying the exact installer) and **signing certificate fingerprint** (64 characters identifying the signer).
2. Open a normal PowerShell window and start your agent in it.
3. Copy the instruction below, replace both occurrences of `COMMIT` with the installer commit from the release page, and give it to the agent.

   ```text
   For an experimental first install, check git --version first. If Git is missing, ask before installing Git for this system, then verify it in a fresh terminal. Clone https://github.com/CitizenEldon/lineageos-sm-t380.git into a new, empty sm-t380 directory. Check out COMMIT detached and verify git rev-parse HEAD equals COMMIT. Stop if the approved commit is missing or differs. Read docs/AGENT-INSTALL.md at that commit and use its installer for this computer.
   ```

4. The agent downloads the project into a new `sm-t380` folder in your user folder and checks the tools. Approve each missing tool you accept. Declining one stops the install. After installing a tool on Windows, [restart PowerShell and your agent](#after-installing-a-windows-tool).
5. When the agent says that it has downloaded the project, open a second normal PowerShell window and run `cd sm-t380`. This window is **your terminal**. Only you type in it.

### Answer the checkpoints

At each checkpoint the agent waits for you. In its message, “this checkout” means the project folder (`sm-t380` for Part 7).

```text
NEED HUMAN: REAL INSTALL: this changes your tablet. Checkpoint stock. In your own terminal in this checkout, run `powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File tools/install.ps1 --human` and tell me when it finishes.
```

In your own terminal, follow these steps each time.

1. In **your terminal** on Windows, paste the command from `powershell.exe` through `--human` in the agent’s message. On Linux or macOS, paste `bash tools/install.sh --human`. Press Enter.
2. Read the instruction it prints and follow it on the tablet.
3. Only when the screen matches, type the confirmation word and the six-character code from the last line (for example `STOCK eb833e`). Press Enter. Use the new code each time.
4. Wait for the command to end. A download or transfer can take minutes. Tell the agent: `It finished.`

If you want to end the install or see an unexpected screen, type `STOP`. This ends the attempt. See [If the installer stops](#if-the-installer-stops) to start again. If you need time, leave the prompt open. It does not expire.

Only you may run `--human` and type the answer.

Each numbered item gives the word to type **after** you do the action and check the screen. The last line of each item tells you what to expect on the computer. The installer reports ten steps as `STEP n OK` across up to eleven checkpoints.

1. **`VERIFY`** Compare the fingerprint at the end of the line in your terminal with the release page. Type `STOP` if any of the 64 characters differs.

   Four files download, then `STEP 1 OK`. The installer does not need `SHA256SUMS`.

2. **`STOCK`** In **Settings → Developer options**, turn on **USB debugging** to let the computer talk to the tablet. Unplug every other phone and tablet. Connect this tablet and approve its USB debugging prompt.

   `STEP 2 OK: Identified one supported stock tablet.` The installer checks the model, board revision, bootloader, Android version, battery and storage.

3. **`ERASE-SM-T380-TRIP-KNOX`** Confirm only if you accept the erase and the permanent Knox flag. Check your backups, account access, sales region, matching Samsung firmware and access to Windows with Odin. Leave the tablet as it is. You need do nothing with Odin here. See [Return to Samsung software](RETURN-TO-STOCK.md#odin-windows-untested).

   `STEP 3 OK`

4. **`READY`** In **Settings → Accounts and backup → Accounts**, choose **Remove account** for each Google and Samsung account. If the path differs, search Settings (path unverified). Removal affects only this tablet. Enter your Samsung account password when asked.

   In **Settings → Developer options**, turn on **OEM unlocking** unless it says “Bootloader already unlocked”. If the switch is missing or blocked, type `STOP` and see [Missing OEM unlocking](#missing-oem-unlocking).

   A first unlock is untested. This is the only unlocking step. Read any unfamiliar prompt before agreeing. If you do not understand it, cancel and type `STOP`. The installer has written nothing yet.

   The next checkpoint appears. No `STEP` line is printed.

5. **`DOWNLOAD`** [Enter Download Mode](#enter-download-mode) and read its screen before confirming. Your answer authorizes the Recovery write that sets Knox.

   `STEP 4 OK`

6. **`DRIVER`** Windows only, and only if the installer asks for it. [Change the driver with Zadig](#change-the-driver-with-zadig).

   The installer continues to the storage check.

After `DOWNLOAD` (and `DRIVER` if requested), there is nothing to type. The installer checks the storage layout. If it differs, the installer stops. If it matches, the installer writes Recovery. `STEP 5 OK: Recovery transfer finished with automatic reboot off.` The tablet stays in Download Mode.

7. **`RECOVERY`** [Start LineageOS Recovery](#start-lineageos-recovery) with the buttons and compare its title.

   `STEP 6 OK`

8. **`FORMATTED`** **This erases the tablet.** Check your external backup first. In Recovery, press **Volume Up** or **Volume Down** to move and **Power** to select. Select **Factory reset → Format data/factory reset → Format data**. Wait for the message that the format succeeded, then go back to the main menu. If Recovery shows a mount or format error, type `STOP`.

   `STEP 7 OK`

9. **`SIDELOAD`** Select **Apply update → Apply from ADB**. When the tablet asks for a package from the computer, type the confirmation word in your terminal.

   The computer sends LineageOS to Recovery over USB (a **sideload**). It is normal for progress on the computer to stop near 47%. Wait for `STEP 8 OK`.

10. **`STATUS-0`** Read the tablet. It must show `Install from ADB complete` with status `0`. Stop on a signature or install error. If Recovery asks **Install anyway?**, choose **No** and type `STOP`. If the computer lost the connection and Recovery shows no result, select **Apply from ADB** again and type `RETRY` and the code. The installer allows one retry.

    `STEP 9 OK`

11. **`ABOUT-24`** In Recovery select **Reboot system now**. The tablet shows the LineageOS animation. The first start can take up to 15 minutes. Complete the setup screens, set a PIN, and open **Settings → About tablet**. Type the confirmation word when it shows LineageOS 24.0. If the tablet restarts repeatedly or setup has not appeared after 15 minutes, stop and see [If a step fails](#if-a-step-fails).

    `STEP 10 OK … Installation complete.`

### Enter Download Mode

Download Mode is the screen that lets the computer write software to the tablet.

1. Leave only this tablet connected, in the same USB port.
2. Power the tablet off: hold **Power**, then choose **Power off**.
3. Hold **Volume Down + Home + Power** together until a warning screen appears, then let go. **Home** is the button below the screen.
4. Press **Volume Up** once. The Download Mode screen appears.
5. Read the small text at the top. Confirm only if **Product Name** is **SM-T380** and none of the lock lines below shows a bad value.

| Line on the screen | Bad value | What it means | What to do |
| --- | --- | --- | --- |
| **FRP LOCK** | ON | A Google account is still on the tablet. | Remove every account (checkpoint 4). |
| **OEM LOCK** | ON | **OEM unlocking** is off. | Turn it on in Developer options. |
| **KG STATE** or **RMM STATE** | Prenormal | Samsung’s temporary lock against other software. | Follow [Missing OEM unlocking](#missing-oem-unlocking). |
| **KG STATE** or **RMM STATE** | Locked | A Samsung lock for which this guide has no remedy. | Do not continue. |

A missing **KG STATE** line is acceptable.

If a value is bad or the text is unreadable, do not confirm. At an installer checkpoint, type `STOP`. Before the first Recovery write, the installer has written nothing. Follow [If the installer stops](#if-the-installer-stops) for your tablet’s state. Correct the problem before starting a new attempt.

### Change the driver with Zadig

For installation, change the driver only if the installer asks. Heimdall needs WinUSB, a Windows USB driver, in Download Mode. This checkpoint is untested on a tablet.

**Change only the device named in step 3.** A wrong choice in Zadig can disable a keyboard, mouse or other USB device until you restore its driver in Device Manager.

1. Open Zadig.
2. Choose **Options → List All Devices**.
3. In the device list, pick the device whose USB ID is **04E8 685D**. If you cannot find it, clear **Options → Ignore Hubs or Composite Parents** and look again. Choose the entry without an interface number. Skip entries marked “Interface 0”, “MI_00” or any other interface number. If no entry or more than one entry matches, type `STOP`.
4. Select **WinUSB** as the driver and click **Install Driver** or **Replace Driver**. Approve the Windows prompt and wait for the success message.
5. Close Zadig. Leave the tablet in Download Mode on the same port.

### Start LineageOS Recovery

Begin with the tablet in Download Mode, where the Recovery write leaves it. Keep the cable connected. Read all five steps before pressing the buttons.

1. Hold **Power + Home + Volume Down** for about seven seconds, until the screen goes black.
2. The moment it goes black, keep **Power** and **Home** held and move your finger from **Volume Down** to **Volume Up**.
3. Let go of all three buttons the moment **LineageOS Recovery** appears (about ten seconds). Watch the screen, not the clock.
4. Read the two title lines. They must say exactly:

   ```text
   Version 24.0 (20261208)
   Product name - gta2swifi
   ```

5. Type `RECOVERY` and the code only if both lines match.

Other outcomes:

| What appears | What to do |
| --- | --- |
| Samsung Android starts, or Samsung’s own Recovery opens | Type `SAMSUNG` and the code. The installer returns to checkpoint 5 to write Recovery again. To enter Download Mode for checkpoint 5, first power the tablet off, either from Samsung Android or with the power-off entry in Samsung’s Recovery. You have one retry per attempt. If it happens again, type `STOP` and begin a new attempt. |
| The Download Mode warning screen | Press **Volume Up** once to enter Download Mode, then repeat the button sequence from step 1. Do not press Volume Down at the warning: that starts Samsung Android. Nothing is written during this step. |
| A LineageOS Recovery with other title lines | Type `STOP`. It is not the Recovery of this release. Select **Reboot system now** to start Samsung Android. |

## Part 8. After the install

- **Set a PIN, pattern or password** if you skipped it during setup. It protects your files after a restart.
- **USB debugging** is off after a new install. Leave it off unless you need it.
- For Google app options, see the [release notes](RELEASE-NOTES.md#what-works).
- To set a charging limit, see [Charging control](RELEASE-NOTES.md#charging-control).
- See [Known issues](RELEASE-NOTES.md#known-issues) for problems with this release.

## If a step fails

Keep the cable connected during a transfer. Recovery, Download Mode and the installer wait for you.

After fixing the cause, start the agent in a normal PowerShell window and tell it: `Go into the sm-t380 folder, run the installer with --status and show me its last line.` At `NEED HUMAN`, continue at the named checkpoint. At `STOP`, follow [If the installer stops](#if-the-installer-stops). For an uncertain write, check the [last completed action](#if-the-installer-stops) before doing anything on the tablet.

Resuming after a lost cable, an interrupted transfer, a failed format or a rejected file is untested on a tablet.

| What you see | What to do |
| --- | --- |
| The installer stops with a value it did not expect, such as a different model, revision or bootloader | Your tablet is not supported by this release. Nothing was changed. Do not continue. |
| The installer cannot find the tablet, or adb shows it as `unauthorized` | Unlock the tablet and approve USB debugging. Try another data cable in the same port. On Windows, check that the Samsung USB driver is installed. |
| **Custom binary blocked by FRP lock** or **Only official released binaries are allowed** on the tablet | Stop. Restart Samsung Android, check that **OEM unlocking** is on and that every Google and Samsung account is removed, then read the Download Mode screen again. |
| Heimdall reports a handshake error, or (by hand) Odin shows no **ID:COM** box | Check that the tablet shows Download Mode. Leave it with **Power + Volume Down**, enter it again and retry with a data cable. |
| Samsung Android starts after Recovery was written, or Samsung’s own Recovery opens | See the table under [Start LineageOS Recovery](#start-lineageos-recovery). By hand, write Recovery again and repeat the button sequence. |
| **Power + Volume Down** restarts into Recovery again | This happens only when Android itself started Recovery, for example through **Restart → Recovery**. Select **Reboot system now** in Recovery. |
| The tablet is in Recovery but the computer does not list it as `sideload` | Stay in Recovery and select **Apply update → Apply from ADB** again. Keep only this tablet connected, in the same USB port. On Windows, follow [Check adb on Windows](#check-adb-on-windows). Do not continue until the tablet is listed once as `sideload`. |
| Recovery reports a signature failure, a wrong model or a failed erase | Write down the exact message. Do not choose **Install anyway**. Check the model and download the files again. Stop if the file fails its check a second time. |
| Repeated restarts or no setup screen | Hold **Power + Home + Volume Up** until Recovery appears, then let go. Write down the error, the bootloader version and the build. After a first install, for which you have a backup, repeat **Format data** and the sideload once. After an update that was meant to keep your data, do not format. If the tablet still does not reach setup, [return to Samsung software](RETURN-TO-STOCK.md). |

### After installing a Windows tool

After installing a tool, close every PowerShell window, including the agent’s. Open a new normal window and restart the agent. If there is no `sm-t380` folder, repeat the instruction in Part 7. If the folder exists, replace `COMMIT` as in Part 7 and tell the agent: `Continue the first install in the existing sm-t380 folder. The approved commit is COMMIT. Read docs/AGENT-INSTALL.md there and carry on from the tool checks.` If Windows still cannot find the tool, sign out and sign back in.

### If the installer stops

Read the reason on the `STOP` line.

- **Checkpoint still open.** Examples include a missing tablet or tool, a changed USB port, battery below 50% or a mistyped code. Fix the cause and [resume the checkpoint](#if-a-step-fails).
- **Attempt ended.** You typed `STOP`, or the installer found a different tablet, a file that failed its check or a different storage layout. Every later run repeats the same `STOP` line.

For an ended attempt, use the last action you can confirm. If you are unsure, follow [Unknown write result](#unknown-write-result).

#### Before the Recovery write

Use this branch for any of these stops:

- Up to checkpoint 5.
- At checkpoint 6 (`DRIVER`).
- After checkpoint 5 if the line says no write was requested or a file failed its check.

If the installer reported an uncertain write earlier in this attempt, use [Uncertain Recovery write](#uncertain-recovery-write) instead.

The installer has made no changes. Your accounts are removed after checkpoint 4. If the tablet is in Download Mode, hold **Power + Volume Down** until the screen goes black. Samsung Android starts. [Begin a new attempt](#begin-a-new-attempt) or sign in again and keep using the tablet.

#### Uncertain Recovery write

If you typed `STOP` after the installer reported an uncertain write, **stay in Download Mode. Do not start Samsung Android.** Recovery may be partly written and Knox may be set. This guide has no tested next step. Follow [Return to Samsung software](RETURN-TO-STOCK.md), skipping tablet preparation (step 2) and initial entry into Download Mode (step 4.1). Check the product name and storage layout before writing all six parts. This erases the tablet.

If the write is uncertain and you **have not** typed `STOP`, the checkpoint is open. Follow [Extra checkpoints after an interruption](#extra-checkpoints-after-an-interruption).

#### After `STEP 5 OK`, before the erase

If you have not selected **Format data**, Samsung Android and your data are intact. Knox is set. Samsung Android is expected to replace LineageOS Recovery at startup (unconfirmed). Start Samsung Android, then [begin a new attempt](#begin-a-new-attempt) or keep using the tablet.

#### After selecting Format data

Your data is erased. Samsung Android may not start. Recovery and Download Mode are still available. Do not start a new attempt or run `--reset`. If installation failed, stay in Recovery. [Finish the install by hand](#finish-after-an-erase).

#### Unknown write result

If you cannot tell where it stopped (a closed window, Ctrl+C or lost cable during a write), treat the Recovery write as uncertain. Do not start Samsung Android. First ask the agent for `--status` as in [If a step fails](#if-a-step-fails), then follow the installer’s instruction.

#### Begin a new attempt

Use these steps only when the applicable branch above directs you to begin a new attempt.

1. In your terminal, run the checkpoint command with `--reset` in place of `--human`. On Windows that is `powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File tools/install.ps1 --reset`. Confirm with `RESET` and the code. This files the ended attempt away, including the downloaded files.
2. Tell the agent: `In the sm-t380 folder, start the real install again with the same commit.`

The new attempt starts at checkpoint 1. Checkpoint 2 requires Samsung Android 9. Restarting an attempt this way is untested on a tablet.

#### Finish after an erase

1. First try to [install the system](#install-the-system) by hand. If LineageOS Recovery is not on screen, hold **Power + Home + Volume Up** until it appears, then let go. Use the installer’s checked `rom.zip`. Before running the commands, open a normal PowerShell window and run `cd "$HOME\.local\state\gta2swifi-install"`. On Linux or macOS use `~/.local/state/gta2swifi-install`.
2. If that does not work, [return to Samsung software](RETURN-TO-STOCK.md).

An agent can help with the computer steps for either route (untested). For example: `Read the section "Install the system" in docs/INSTALL.md and guide me through it one step at a time. Ask before each command.`

### Extra checkpoints after an interruption

After an interruption, read the installer’s new instruction and answer for the screen you see.

| The installer says | Answer | When |
| --- | --- | --- |
| The Recovery transfer is uncertain | `RECOVERY` | LineageOS Recovery opens and its title lines match. Do not start Samsung Android to find out. |
| | `RETRY` | If Recovery does not open with matching titles, enter Download Mode afresh. Recheck the product name and lock lines before answering. The installer repeats checkpoint 5 (and 6 if needed), then writes Recovery. `RETRY` and `SAMSUNG` share one Recovery retry per attempt. |
| A format instruction was already shown | `FORMATTED` | Do not repeat the format. Confirm only if Recovery showed that it succeeded for this installation. If you do not know, type `STOP` and finish from [Install the system](#install-the-system). |
| The transfer was interrupted | `STATUS-0` | The tablet shows `Install from ADB complete` with status `0`. |
| | `RETRY` | The computer or the cable failed and Recovery shows no result. Select **Apply from ADB** again first. The installer returns to checkpoint 9. It allows this once. If Recovery asks **Install anyway?**, choose **No** and type `STOP` instead. |

Interrupted transfers and sideload retries are untested on a tablet.

### Missing OEM unlocking

If **OEM unlocking** is missing or blocked, stop. Leave the tablet powered on in Samsung Android with Wi-Fi connected and automatic date and time on. Check the switch again. In Download Mode the same temporary lock appears as **KG STATE: Prenormal**. Other owners report waiting up to seven days of uninterrupted power. That wait is unverified. Do not reset the tablet repeatedly. A never-unlocked tablet is untested.

<a id="check-adb-on-windows"></a>

### Check adb on Windows

Use the driver for the mode shown on the tablet.

| Tablet mode | USB ID | Driver |
| --- | --- | --- |
| Samsung Android | — | Samsung Android USB driver |
| Download Mode | `04E8:685D` | WinUSB for Heimdall, Samsung’s driver for Odin |
| LineageOS Recovery | `18D1:D001` | Google USB Driver |
| LineageOS with USB debugging | `18D1:4EE7` | The driver built into Windows 11 (expected, not confirmed) |

To see what adb sees, run `adb devices` in PowerShell. One line must show the tablet, marked `device` in Android or `sideload` in Recovery after you select **Apply from ADB**.

If the tablet is missing in Recovery:

1. Open **Device Manager** from Start, right-click the unknown device and open **Properties → Details → Hardware Ids**. Confirm that the ID contains `18D1` and `D001`.
2. Choose **Update driver → Browse my computer for drivers**, select the extracted Google USB Driver folder, tick **Include subfolders** and click **Next**.
3. Windows should install **Android Composite ADB Interface**. Leave other devices alone.
4. Unplug the tablet, plug it into the same USB port again and run `adb devices`. Do not continue unless the tablet is listed in the expected state.

The Device Manager procedure is untested on a tablet.

### Windows packages for the agent

Use these package names and checks on Windows 11 x64.

| Tool | Where it comes from | Check |
| --- | --- | --- |
| Git | `winget install --exact --id Git.Git` or [git-scm.com](https://git-scm.com/downloads/win) | `git --version` |
| Python 3.8 or later, with the `py` launcher | `winget install --exact --id Python.Python.3.13` or [python.org](https://www.python.org/downloads/windows/) | `py -3 --version` |
| adb | `winget install --exact --id Google.PlatformTools`, or extract [Platform-Tools](https://developer.android.com/tools/releases/platform-tools) and add its `platform-tools` folder to the user Path | `Get-Command adb.exe` |
| MSYS2 | `winget install --exact --id MSYS2.MSYS2` or [msys2.org](https://www.msys2.org/) | — |
| Heimdall and OpenSSL | In the MSYS2 UCRT64 terminal, run `pacman -Syu`. If it asks you to close the terminal, reopen UCRT64 and run it again. Then run `pacman -S mingw-w64-ucrt-x86_64-heimdall mingw-w64-ucrt-x86_64-libusb mingw-w64-ucrt-x86_64-openssl`. Add `ucrt64\bin` of the MSYS2 installation (normally `C:\msys64\ucrt64\bin`) to the user Path. | `heimdall version`, `openssl version` |
| curl | Part of Windows | `curl.exe --version` |

For a missing tablet, see [Check adb on Windows](#check-adb-on-windows). For Download Mode, see [Change the driver with Zadig](#change-the-driver-with-zadig). To use Odin, [restore the Samsung driver](RETURN-TO-STOCK.md#odin-windows-untested).

## Install by hand

Use this untested route only if you cannot use the installer and can work in a terminal. You must check the tablet yourself. There is no automatic check of its storage layout.

Do Parts 1 to 4 first. You need [Android Platform-Tools](https://developer.android.com/tools/releases/platform-tools), OpenSSL and either Odin (Windows) or [Heimdall](https://git.sr.ht/~grimler/Heimdall) (Linux or macOS). On Windows, also install the two USB drivers from Part 5. Get Odin from a Samsung service source you trust, and avoid repackaged copies.

### Check the tablet

1. On the tablet, turn on **USB debugging** in **Settings → Developer options**, connect it and approve the computer.
2. Open a terminal in the extracted Platform-Tools folder and run the three commands below. On Windows use Command Prompt; in PowerShell type `.\adb` instead of `adb`. On Linux or macOS type `./adb`.

   ```sh
   adb devices
   adb -d shell getprop ro.boot.revision
   adb -d shell getprop ro.bootloader
   ```

   You must see one tablet marked `device`, then `5`, then `T380DXS4CUD3`. Stop if any value differs.
3. Remove every Google and Samsung account in **Settings → Accounts and backup → Accounts**, then turn **OEM unlocking** on unless it says “Bootloader already unlocked”.

### Download and check the files

1. From the [release page](https://github.com/CitizenEldon/lineageos-sm-t380/releases/tag/24.0-20261208), download all five files into the Platform-Tools folder: the system ZIP, `recovery.img`, `recovery.img.sig`, `releasekey.x509.pem` and `SHA256SUMS`.
2. Compare the **checksums**, values that identify the contents of the downloaded files. On Linux run `sha256sum -c SHA256SUMS`. On macOS run `shasum -a 256 -c SHA256SUMS`. Every line must end in `OK`. On Windows run `Get-FileHash -Algorithm SHA256` on each file and compare with the release page.
3. Check who signed them. Run `openssl x509 -in releasekey.x509.pem -noout -fingerprint -sha256` and compare all 64 characters with the fingerprint on the release page, ignoring colons and capital letters. Stop if they differ.
4. Check Recovery against that certificate. Run these two commands. The second must print `Verified OK`.

   ```sh
   openssl x509 -in releasekey.x509.pem -pubkey -noout -out recovery.pub
   openssl dgst -sha256 -verify recovery.pub -signature recovery.img.sig recovery.img
   ```

5. Rename the system ZIP to `rom.zip` and leave it packed. Recovery checks its signature during installation.

### Write Recovery

1. [Enter Download Mode](#enter-download-mode) and make the same checks of its screen.
2. Write `recovery.img` with one of these tools. Keep the cable connected until it finishes.
   - **Heimdall.** Run `heimdall detect`. When it finds the tablet, run `heimdall flash --RECOVERY recovery.img --no-reboot` and wait until the transfer and the session end.
   - **Odin.** Pack the image with `tar --format=ustar -cf recovery.tar recovery.img`. Open Odin and wait for a coloured **ID:COM** box. Select **AP → recovery.tar** and leave the other slots empty. Under **Options**, clear **Auto Reboot** and **Re-Partition**. Click **Start** and wait for **PASS!**.
3. [Start LineageOS Recovery](#start-lineageos-recovery) with the buttons and compare its two title lines. If Samsung software starts instead, assume that it has replaced Recovery, and repeat from step 1.

### Install the system

1. If Recovery already showed that formatting succeeded for this install, go to step 2. Otherwise, **this step erases the tablet.** In Recovery select **Factory reset → Format data/factory reset → Format data**. Wait for the message that the format succeeded and go back to the main menu. Stop on a mount or format error.
2. Select **Apply update → Apply from ADB**. On the computer run:

   ```sh
   adb devices
   adb -d sideload rom.zip
   ```

   The first command must show one tablet marked `sideload` before you run the second.
3. Wait for Recovery to finish and read the tablet. The computer can stop near 47% or report success even if Recovery rejects the file. The tablet must show `Install from ADB complete` with status `0`. At **Install anyway?**, choose **No**. On a signature error or any other status, stay in Recovery and do not restart.
4. Only after status `0`, select **Reboot system now**. The first start can take up to 15 minutes. Complete setup and check that **Settings → About tablet** shows LineageOS 24.0.

<a id="update-later"></a>

## Update LineageOS

**From 24.0-20261127.** Use a local update to install without erasing the tablet. Before downloading, have at least 3.5 GB free. Keep the tablet plugged in during the update. Minimum battery charge is 20% when charging or 30% otherwise.

1. On the tablet, open the [December release page](https://github.com/CitizenEldon/lineageos-sm-t380/releases/tag/24.0-20261208). Under **Assets**, download `lineage-24.0-20261208-UNOFFICIAL-gta2swifi.zip` (1.05 GB) to **Downloads**. Leave it unopened.
2. Open **Settings → System → System updates**. You may see **No updates available** or **The update check failed. Try again later.** Open **System update preferences** and turn on **Update recovery** if it is off. Go back and tap **Install local update**. Tap **Downloads** on the left (tap **≡** first if hidden), then tap the ZIP.
3. While **Importing local update…** is on screen, keep the screen awake and stay in **System updates**. At **Update imported**, tap **OK**. Tap the **Dec 8** card marked **LineageOS Local update • Download completed**, then **Install**.
4. At **Apply update**, tap **OK**. Wait through **Preliminary update preparation**, which can stay at 0% for a short time, and the **Android system update** (**Preparing to update…**) dialog. The tablet restarts in Recovery and returns to Android automatically. Allow several minutes.
5. Unlock the tablet. Under **Settings → About tablet**, check that **LineageOS version** reads `24.0-20261208-UNOFFICIAL-gta2swifi`. You can now delete the ZIP from **Downloads** to reclaim about 1 GB.

A local update directly from 24.0-20261127 and retention of apps you installed are [untested](RELEASE-NOTES.md#not-tested).

**From 24.0-20261208 onward.** In **Settings → System → System updates**, tap **Check for updates**. If a newer compatible build appears, download it and tap **Install**. Updates offered and downloaded this way are untested.

**From Samsung Android, a development build or another ROM.** Back up first. All three require a clean install with **Format data** and a new PIN afterwards. Parts 1–4 assume Samsung Android. The Part 7 installer requires Samsung Android 9. From a development build or another ROM, follow these manual steps in order:

1. Do step 2 of [Check the tablet](#check-the-tablet) to verify the board revision and bootloader.
2. [Download and check the files](#download-and-check-the-files).
3. [Write Recovery](#write-recovery).
4. [Install the system](#install-the-system).

<a id="return-to-samsung-stock"></a>

## Return to Samsung software

See [Return to Samsung software](RETURN-TO-STOCK.md). It erases the tablet again and does not clear the Knox flag.
