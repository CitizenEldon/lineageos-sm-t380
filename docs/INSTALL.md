# Install LineageOS 24.0 on the Samsung SM-T380

This guide replaces Samsung Android 9 on a Galaxy Tab A 8.0 (2017) Wi-Fi with LineageOS 24.0 (Android 17). It covers release **24.0-20261208** and assumes no experience.

Already running 24.0-20261127? Go straight to [Update LineageOS](#update-lineageos).

> **First install.** Installing erases everything on the tablet and permanently marks it as modified. If an install stops halfway, the tablet may not start until you repeat the install or put Samsung software back. Do the parts in order. If a screen or a result differs from what this guide says, stop and go to [If a step fails](#if-a-step-fails).

## How the install works

You connect the tablet to a computer with a USB cable. An installer program on the computer downloads LineageOS, checks the files and the tablet, and writes the software to the tablet. An AI agent on the computer sets up the tools and starts the installer. You press the tablet’s buttons, read its screen and confirm each stage yourself.

The complete install is tested on Windows 11 with release 24.0-20261127. You can also [install by hand](#install-by-hand); that route is untested.

**Who can follow this guide.** You need no experience, but you will type commands into a terminal exactly as shown, and you need a working agent. If the install fails after the tablet is erased, getting it running again takes terminal work from the last sections of this guide. Your agent can do the computer side of that work with you, but nobody has tested that. If this is more risk than you want, do not start.

| Term | Meaning in this guide |
| --- | --- |
| Agent | An AI program that runs commands on your computer when you ask it to, such as OpenCode, Claude Code or Codex. |
| PowerShell | The Windows program in which you type commands. Part 5 describes its two kinds of window, normal and administrator. In Part 7, **your terminal** is a normal window that only you type in. |
| Driver | A piece of Windows software that lets Windows talk to one kind of device. |
| Git | A program that downloads a project’s files and keeps track of their versions. |
| Commit | One exact version of this project’s files, named by 40 letters and digits. |
| Checkout | The folder on your computer that holds this project’s files. Here it is named `sm-t380`. |
| Fingerprint | 64 letters and digits that identify the certificate this release was signed with. If they match the release page, the files come from this project. |
| Bootloader | The first program the tablet runs when it powers on. It decides which software may start. |
| OEM unlocking | A Samsung setting that tells the bootloader to accept software that Samsung did not sign. |
| Download Mode | A bootloader screen in which the tablet accepts new software over USB. |
| Recovery | A small separate system on the tablet that erases data and installs Android. This release brings its own, called LineageOS Recovery. |
| Sideload | Sending the LineageOS file from the computer to Recovery over USB. |
| adb | A program from Google’s Android Platform-Tools that talks to the tablet over USB. |
| Heimdall | A program that writes to a Samsung tablet in Download Mode. Odin is Samsung’s own tool for the same job. |
| Knox flag | A permanent marker inside the tablet that records that non-Samsung software was installed. |
| Samsung firmware | The complete Samsung software for your tablet model and sales region, also called stock software. You need it to go back. |

## Part 1. Check that your tablet is supported

Do these checks on the tablet while it still runs Samsung Android.

1. Open **Settings → About tablet**. The model number must be **SM-T380**. If it says SM-T385, stop: that is the LTE model, and this release is not for it.
2. Open **Settings → About tablet → Software information**. **Android version** must be **9**. If it is lower, the tablet needs Samsung’s updates from **Settings → Software update** first. An update cannot be undone, and it may install a bootloader newer than this release supports (see below).
3. The tablet must be the 16 GB model. If you are not sure, continue: the installer measures the storage at its second confirmation step (checkpoint 2 in Part 7) and stops if it does not fit.

Two more requirements cannot be read from Settings: the board revision must be **05** and the bootloader version must be **T380DXS4CUD3**. The installer also reads these at checkpoint 2, before it changes anything, and stops if either differs. If Samsung’s current software for your sales region carries a newer bootloader version, there may be no supported way to install this release.

All tests used one tablet sold in the United States (region code XAR). Other regions are unverified.

## Part 2. Know what you give up

- **Everything on the tablet is erased:** apps, photos, files, accounts and settings.
- **The Knox flag is set for good.** Putting Samsung software back does not clear it. Samsung security services that depend on the flag can stop working.
- **The tablet is easier to tamper with.** The bootloader stays unlocked, so the tablet no longer checks at each start that its software is genuine. Someone who has the tablet in their hands could replace Android and capture your PIN the next time you unlock it.
- **Some apps may refuse to run.** Banking, work and streaming apps can require a certified device.
- **Google apps are not included.** No Play Store comes with this release.
- **The way back is only partly tested.** [Return to Samsung software](RETURN-TO-STOCK.md) worked once, from a Linux computer. It has not been tested from Windows or macOS. It does not bring back your data or clear the Knox flag.

The [release notes](RELEASE-NOTES.md) list what works, what does not and what was never tested.

## Part 3. Gather what you need

- **A computer running Windows 11** on which you may install programs. Linux and macOS have an installer command too (Part 5).
- **A USB data cable** with a USB-C plug for the tablet. A cable that only charges does not work. Plug it straight into the computer, not into a hub, and keep it in the same USB port from start to finish. The installer stops if the port changes.
- **An internet connection.** The download is about 1.1 GB.
- **An agent** that is installed, signed in and able to run commands. Part 5 says how to check this.
- **A second device or drive** for your backup.
- **The passwords** of the Google and Samsung accounts on the tablet.
- **The Samsung firmware for your tablet**, downloaded before Part 7. You need your sales region to choose it; Part 4 shows where to find the region. The firmware is your only way back if the install fails after the erase. Step 1 of [Return to Samsung software](RETURN-TO-STOCK.md#1-get-the-firmware-and-tools) says how to get it, and you can ask your agent to help with that step. The installer’s consent text also asks for access to a Windows computer with Odin, Samsung’s own tool. The install itself does not use Odin, and you need do nothing about it now; the same guide covers it as one way back. If you start without the firmware, you accept that a failed install may leave you with a tablet you cannot use.
- **Time.** In the test, the download took 40 seconds and the transfer to the tablet three minutes. The first start can take up to 15 minutes. Setting up the computer was not timed and may take longer than everything else together.

## Part 4. Back up and prepare the tablet

1. Copy your photos, downloads, documents, app backups and account recovery codes to the second device. Move apps that produce sign-in codes, such as authenticator apps, to another device first. Open a few of the copies there to check that they are readable.
2. Check that you can sign in to your Google and Samsung accounts from another device. You remove both from the tablet during the install.
3. Open **Settings → About tablet → Software information** and write down **Service provider software version**. It names your sales region, which you need to pick the right Samsung firmware. If the entry is missing, note that your region is unknown.
4. If a microSD card is inserted, take it out as a precaution.
5. Charge the battery to at least 50%. The installer stops below that.
6. Connect the tablet to Wi-Fi and leave automatic date and time on.
7. In **Settings → About tablet → Software information**, tap **Build number** seven times. **Developer options** now appears in Settings.
8. Open **Settings → Developer options** and find **OEM unlocking**. Do not change it yet. What you see decides what happens next:

   | You see | What to do |
   | --- | --- |
   | A switch, on or off | Continue. You turn it on at checkpoint 4. |
   | The note “Bootloader already unlocked” | Continue. |
   | No **OEM unlocking** entry, or a switch you cannot move | Stop here. Read the next paragraph. |

**If OEM unlocking is missing or blocked,** Samsung has locked the tablet against other software for now. The same lock shows in Download Mode as **KG STATE: Prenormal**. Leave the tablet powered on in Samsung Android, connected to Wi-Fi with automatic date and time on, and look again. On the test tablet, Samsung’s lock cleared ten seconds after Wi-Fi connected, and the entry then appeared. That tablet had been unlocked before, had no SIM and had never been on a carrier or payment plan.

Reports from other owners describe a wait of up to seven days with the tablet powered on without interruption; this project has not verified them and has no way to shorten the wait. Do not reset the tablet repeatedly. A tablet that has never been unlocked is untested.

## Part 5. Set up the computer

<a id="windows-agent-setup"></a>

### Windows 11

In this part you check PowerShell and your agent, install two drivers and download Zadig. The other tools come in Part 7. Setting up a computer that has none of these tools has not been tested from start to finish: the test computer already had them.

**Two kinds of PowerShell window.** This guide uses a normal window for almost everything and an administrator window once, for the Google driver.

- *Normal window:* click **Start**, type `PowerShell` and press Enter. It opens in your user folder, for example `C:\Users\Ana`.
- *Administrator window:* click **Start**, type `PowerShell`, right-click **Windows PowerShell** and choose **Run as administrator**. Its title begins with **Administrator**.

To paste into PowerShell, right-click in the window. A command runs when you press Enter.

1. **Check the normal window.** Open one, paste this command and press Enter:

   ```powershell
   ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
   ```

   It must print `False`. The installer refuses to run with administrator rights. If it prints `True`, your computer opens every PowerShell window as administrator. Close the window, then open the app **Terminal** from Start, open **Settings** from the arrow next to its tabs, select the **Windows PowerShell** profile, turn off [**Run this profile as Administrator**](https://learn.microsoft.com/en-us/windows/terminal/customize-settings/profile-general#automatically-run-as-administrator) and save. Then repeat this step. You can turn the setting back on after the install.
2. **Check the agent.**
   1. Install your agent and sign in to it by following its own documentation. If you have none, [OpenCode](https://opencode.ai/docs/) is one option. You will need an account, and some agents charge for use; this guide does not cover costs. No agent has yet guided a person through a whole install on a tablet.
   2. In the normal window, start the agent the way its documentation says and ask it: `Run the command "git --version" and show me the output.`
   3. The agent is ready when it runs a command and shows you what the command printed. If it says Git is missing, that is fine for now. Quit the agent.
   4. If you cannot get an agent this far, stop here. Do not start Part 7 without one.
3. **Install the Samsung driver.** Download the [Samsung Android USB driver](https://developer.samsung.com/android-usb-driver) and run its setup program. It lets Windows talk to the tablet while Samsung Android runs.
4. **Install the Google driver.** It lets Windows talk to the tablet while Recovery runs.
   1. Download the [Google USB Driver](https://developer.android.com/studio/run/win-usb) ZIP file. In File Explorer, right-click it and choose **Extract All**.
   2. Open the extracted folder until you see the file `android_winusb.inf`. Click the address bar of File Explorer and copy the folder’s path.
   3. Open an administrator window. Type `cd`, a space, paste the path inside double quotes, and press Enter. For example: `cd "C:\Users\Ana\Downloads\usb_driver_r13-windows\usb_driver"`.
   4. Run `pnputil /add-driver android_winusb.inf /install`. When Windows asks about software from **Google LLC**, choose **Install**. pnputil then reports that the driver package was added.
   5. Close the administrator window. You do not need it again.
5. **Download Zadig.** Save [Zadig](https://zadig.akeo.ie/) and do not open it now. The installer tells you if you need it.

The remaining tools are Git, Python, OpenSSL, curl, Android Platform-Tools (which contains adb) and Heimdall. Apart from Git, adb and Heimdall, which the table at the top explains, they are helper programs that the installer uses to download and check files. Your agent looks for all of them in Part 7, lists the ones that are missing and asks you before it installs each one.

Only PowerShell windows opened after an install can find the new tool. Close every PowerShell window, including the agent’s, open a new one and start the agent again. A restarted agent remembers nothing. If the `sm-t380` folder does not exist yet, give the agent the instruction from Part 7 again. If it exists, tell the agent this instead, with `COMMIT` replaced as in Part 7: `Continue the first install in the existing sm-t380 folder. The approved commit is COMMIT. Read docs/AGENT-INSTALL.md there and carry on from the tool checks.` If Windows still cannot find the tool, sign out of Windows and sign in again.

**What the agent will ask you to approve.** An agent asks before it runs a command. These requests are normal during this install:

- checking a tool’s version, for example `git --version` or `heimdall version`
- installing a missing tool with `winget`, or with `pacman` inside MSYS2
- adding a tool’s folder to your user Path, the list of folders in which Windows looks for programs
- downloading this project with `git clone` and selecting the commit
- running `tools/install.ps1` with `--real` or `--status`

Windows may show its own permission prompt when a tool’s setup program starts. That is expected for the tools named above; accept it.

Refuse, and ask the agent why, if it wants to run `tools/install.ps1` with `--human` or `--reset`, to open a PowerShell window as administrator, or to change or delete files outside the `sm-t380` folder.

**Reference for the agent: tools on Windows 11 x64.** The agent’s own instructions send it here for the package names.

| Tool | Where it comes from | Check |
| --- | --- | --- |
| Git | `winget install --exact --id Git.Git` or [git-scm.com](https://git-scm.com/downloads/win) | `git --version` |
| Python 3.8 or later, with the `py` launcher | `winget install --exact --id Python.Python.3.13` or [python.org](https://www.python.org/downloads/windows/) | `py -3 --version` |
| adb | `winget install --exact --id Google.PlatformTools`, or extract [Platform-Tools](https://developer.android.com/tools/releases/platform-tools) and add its `platform-tools` folder to the user Path | `Get-Command adb.exe` |
| MSYS2 | `winget install --exact --id MSYS2.MSYS2` or [msys2.org](https://www.msys2.org/) | — |
| Heimdall and OpenSSL | In the MSYS2 UCRT64 terminal, run `pacman -Syu`. If it asks you to close the terminal, reopen UCRT64 and run it again. Then run `pacman -S mingw-w64-ucrt-x86_64-heimdall mingw-w64-ucrt-x86_64-libusb mingw-w64-ucrt-x86_64-openssl`. Add `ucrt64\bin` of the MSYS2 installation (normally `C:\msys64\ucrt64\bin`) to the user Path. | `heimdall version`, `openssl version` |
| curl | Part of Windows | `curl.exe --version` |

If adb does not list the tablet, see [Check adb on Windows](#check-adb-on-windows). The driver change for Download Mode is under [Change the driver with Zadig](#change-the-driver-with-zadig). Giving the tablet back its Samsung driver for Odin is in [Return to Samsung software](RETURN-TO-STOCK.md#odin-windows-untested).

### Linux or macOS

Your agent installs the same tools with your approval, from your distribution’s packages on Linux or with Homebrew on macOS. [Its instructions](AGENT-INSTALL.md#missing-tools) name the packages. You need no drivers. Run the installer as your normal user, without `sudo`. A complete first install from Linux or macOS is untested.

## Part 6. Optional: rehearse without the tablet

A rehearsal runs the same installer with made-up files and no tablet. It shows every question in advance and cannot affect the tablet.

1. Unplug the tablet from the computer, open a normal PowerShell window and run `git clone https://github.com/CitizenEldon/lineageos-sm-t380.git sm-t380-rehearsal`. This downloads the project into a new folder. If PowerShell does not know `git`, run `winget install --exact --id Git.Git`, close PowerShell, open it again and repeat.
2. Run `cd sm-t380-rehearsal`, start your agent and tell it: `Read docs/AGENT-INSTALL.md and rehearse the good scenario.` The “good scenario” is a rehearsal in which every check passes.
3. Answer the checkpoints as described in Part 7, in a second normal window, after running `cd sm-t380-rehearsal` there too. Every message of a rehearsal contains the word **Simulation**. A rehearsal starts at checkpoint 2, because it has no real files to verify. Do not touch the tablet or Zadig; only type the confirmation word and the code.
4. The rehearsal has passed when the agent reports a line that starts with `STEP 10 OK` and ends with `Rehearsal complete. No tablet was used.`

The real install in Part 7 creates its own folder, `sm-t380`. The installer refuses to mix a rehearsal and a real install in one folder.

## Part 7. Install

Start with the tablet switched on and unlocked, next to the computer. Once you connect the cable at checkpoint 2, leave it connected until checkpoint 10 (`STATUS-0`) is done.

**What changes when.** Until you confirm checkpoint 5 (`DOWNLOAD`), the installer writes nothing to the tablet. You change two settings (USB debugging and OEM unlocking) and remove your accounts from it. **Confirming checkpoint 5 is the go-ahead to write Recovery.** The installer writes it straight away, without asking again; on Windows it may ask checkpoint 6 first. Writing Recovery sets the Knox flag, but Samsung Android and your data are still there.

Checkpoint 8 erases your data. From then until checkpoint 10 (`STATUS-0`) succeeds, the tablet has no working Android. Plan to do checkpoints 8 to 11 in one sitting: the erase, the three-minute transfer, and a first start of up to 15 minutes.

### Start the installer

1. Open the [release page](https://github.com/CitizenEldon/lineageos-sm-t380/releases/tag/24.0-20261208) in a browser and leave it open. Under **Verify before installing** it shows the **installer commit** (40 characters) and the **signing certificate fingerprint** (64 characters). If the page is missing, stop.
2. Open a normal PowerShell window and start your agent in it.
3. Copy the instruction below, replace both occurrences of `COMMIT` with the installer commit from the release page, and give it to the agent.

   ```text
   For an experimental first install, check git --version first. If Git is missing, ask before installing Git for this system, then verify it in a fresh terminal. Clone https://github.com/CitizenEldon/lineageos-sm-t380.git into a new, empty sm-t380 directory. Check out COMMIT detached and verify git rev-parse HEAD equals COMMIT. Stop if the approved commit is missing or differs. Read docs/AGENT-INSTALL.md at that commit and use its installer for this computer.
   ```

4. The agent downloads this project into a new folder named `sm-t380` inside your user folder, checks the tools and asks before it installs any that are missing. Approve each tool you accept; the install cannot continue if you decline one.
5. When the agent says that it has downloaded the project, open a second normal PowerShell window and run `cd sm-t380`. This window is **your terminal**. Only you type in it.

### Answer the checkpoints

At each checkpoint the agent shows a line like this and waits:

```text
NEED HUMAN: REAL INSTALL: this changes your tablet. Checkpoint stock. In your own terminal in this checkout, run `powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File tools/install.ps1 --human` and tell me when it finishes.
```

Each time, do this:

1. Copy the command between the two ` marks into **your terminal** and press Enter. On Linux or macOS the command is `bash tools/install.sh --human`.
2. Read the instruction it prints, and do what it says on the tablet.
3. When the tablet shows what the instruction describes, and not before, type the confirmation word and the six-character code from the last line (for example `STOCK eb833e`), then press Enter. The code changes every time.
4. Wait until the command ends. Some checkpoints download or copy software and take minutes. Then tell the agent: `It finished.`

Type `STOP` instead of the confirmation word if you want to end the install or if the tablet shows something this guide does not describe. `STOP` ends this attempt for good; [If the installer stops](#if-the-installer-stops) says how to begin a new one. If you only need more time, leave the prompt waiting: it does not expire.

Never let the agent run the `--human` command or type an answer for you: the checkpoints exist so that a person looks at the tablet.

The installer counts ten steps and reports each as `STEP n OK`. You answer up to eleven checkpoints, in this order.

| # | Word to type | What you do first | What you should see afterwards |
| --- | --- | --- | --- |
| 1 | `VERIFY` | Your terminal shows a line that ends with a 64-character fingerprint. Compare all 64 characters with the fingerprint on the release page. Type `STOP` if one character differs. | Four files download. (The fifth file on the release page, `SHA256SUMS`, is not needed: the installer already contains the expected values.) Then `STEP 1 OK`. |
| 2 | `STOCK` | In **Settings → Developer options**, turn on **USB debugging**. Unplug every other phone and tablet from the computer. Connect this tablet. The tablet asks whether to allow USB debugging from this computer: approve it. | `STEP 2 OK: Identified one supported stock tablet.` The installer has read the model, board revision, bootloader, Android version, battery level and storage size. |
| 3 | `ERASE-SM-T380-TRIP-KNOX` | Nothing on the tablet. This is your consent to the erase and the Knox flag. | `STEP 3 OK` |
| 4 | `READY` | In **Settings → Accounts and backup → Accounts**, select each Google and Samsung account and choose **Remove account**. This takes the account off the tablet; the account itself and what is stored in it online remain. Samsung asks for the account’s password. Then, in **Settings → Developer options**, turn **OEM unlocking** on unless it says “Bootloader already unlocked”. If the switch has gone missing, type `STOP` and see Part 4. | The next checkpoint. No `STEP` line appears here. |
| 5 | `DOWNLOAD` | [Enter Download Mode](#enter-download-mode) and read its screen. **Your confirmation lets the installer write Recovery, which sets the Knox flag.** | `STEP 4 OK` |
| 6 | `DRIVER` | Windows only, and only if the installer asks for it. [Change the driver with Zadig](#change-the-driver-with-zadig). | The installer goes on to the next row. |
| — | *(nothing to type)* | The installer now compares the tablet’s storage layout with the expected layout and stops if they differ. Then it writes Recovery. | `STEP 5 OK: Recovery transfer finished with automatic reboot off.` The tablet stays on the Download Mode screen. |
| 7 | `RECOVERY` | [Start LineageOS Recovery](#start-lineageos-recovery) with the buttons and compare its title. | `STEP 6 OK` |
| 8 | `FORMATTED` | **This erases the tablet.** In Recovery, press **Volume Up** or **Volume Down** to move and **Power** to select. Select **Factory reset → Format data/factory reset → Format data**. Wait for the message that the format succeeded, then go back to the main menu. If Recovery shows a mount or format error, type `STOP`. | `STEP 7 OK` |
| 9 | `SIDELOAD` | On the tablet, select **Apply update → Apply from ADB**. The tablet’s screen then asks for a package from the computer. Now type the confirmation word in your terminal. | The computer starts the transfer by itself and sends LineageOS to the tablet (three minutes in the test). The progress shown on the computer can stop near 47%; that is normal. Then `STEP 8 OK`. |
| 10 | `STATUS-0` | Read the tablet. It must show `Install from ADB complete` with status `0`. If Recovery asks **Install anyway?**, choose **No** and type `STOP`. If the computer lost the connection and Recovery shows no result, select **Apply from ADB** again and type `RETRY` and the code; the installer allows this once. | `STEP 9 OK` |
| 11 | `ABOUT-24` | In Recovery select **Reboot system now**. The tablet shows the LineageOS animation; the first start can take up to 15 minutes. Complete the setup screens, set a PIN, and open **Settings → About tablet**. Type the confirmation word when it shows LineageOS 24.0. If no setup screen has appeared after 15 minutes, see [If a step fails](#if-a-step-fails). | `STEP 10 OK … Installation complete.` |

The menu paths for the sales region and for removing accounts were not checked on the test tablet. If yours differ, use the search field in Settings.

Turning **OEM unlocking** on for the first time is also untested, because the test tablet was already unlocked. This guide has no other unlocking step. If the tablet shows a prompt that this guide does not describe, read it carefully before you agree. If you do not understand it, cancel it and type `STOP`: nothing has been written to the tablet at that point.

### If the installer stops

A line that starts with `STOP` gives the reason. There are two kinds of stop.

- **The checkpoint is still open.** The installer could not go on yet: it did not find the tablet, the battery is below 50%, a tool is missing, or you mistyped the code. Fix the cause and continue as described in [If a step fails](#if-a-step-fails).
- **The attempt has ended.** You typed `STOP`, or the installer found something that must not be ignored: a different tablet, a file that fails its check, or a storage layout that differs. Every later run repeats the same `STOP` line.

What you can do next depends on how far the ended attempt got:

| The attempt ended | State of the tablet | What you can do |
| --- | --- | --- |
| Before the installer began to write Recovery: any stop up to checkpoint 5, a stop at checkpoint 6 (`DRIVER`), or a stop after checkpoint 5 whose line says that no write was requested or that a file failed its check. This row does not apply if the installer has reported an uncertain Recovery write earlier in the attempt. | Unchanged, except that your accounts are removed after checkpoint 4. If it is in Download Mode, hold **Power + Volume Down** until the screen goes black; Samsung Android starts. | Begin a new attempt, or sign in again and keep using the tablet. |
| After the installer reported that the Recovery write is uncertain, and you typed `STOP` | Uncertain. Recovery may be partly written and the Knox flag may be set. | Do not start Samsung Android. Keep the tablet on the Download Mode screen. This guide has no tested next step. The procedure this project has for this state is [Return to Samsung software](RETURN-TO-STOCK.md). It erases the tablet, compares the storage layout and writes all six parts of Samsung’s software again, and it assumes that you are in Download Mode already. |
| After `STEP 5 OK`, before you selected **Format data** | Samsung Android and your data are intact. The Knox flag is set. Samsung Android is expected to replace LineageOS Recovery with its own when it next starts; the tests did not confirm this. | Start Samsung Android, then begin a new attempt or keep using the tablet. |
| After you selected **Format data** | Your data is erased, and Samsung Android may not start. The tablet can still show Recovery and Download Mode. | A new attempt is not possible, because it needs Samsung Android. Do not run `--reset`. If Recovery shows a failed install, stay in Recovery. See the steps below this table. |

If the installer reports that the Recovery write is uncertain and you have **not** typed `STOP`, the checkpoint is still open: see [Extra checkpoints after an interruption](#extra-checkpoints-after-an-interruption).

If you cannot tell which row applies, for example because the command was cut off while it was writing (a closed window, Ctrl+C, a lost cable), treat the Recovery write as uncertain. Do not start Samsung Android. Ask the agent for `--status` first, as described in [If a step fails](#if-a-step-fails), and follow what the installer says.

**To begin a new attempt** (the first and the third row of the table):

1. In your terminal, run the checkpoint command with `--reset` in place of `--human`. On Windows that is `powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File tools/install.ps1 --reset`. Confirm with `RESET` and the code. This files the ended attempt away, including the downloaded files.
2. Tell the agent: `In the sm-t380 folder, start the real install again with the same commit.`

A new attempt starts at checkpoint 1, and checkpoint 2 needs the tablet to be running Samsung Android 9. This procedure follows from how the installer works; it has not been tried on a tablet.

**If the attempt ended after the erase** (last row):

1. Try first to finish by hand. LineageOS Recovery is already on the tablet. If the tablet is not showing it, hold **Power + Home + Volume Up** until Recovery appears, then let go. Then follow [Install the system](#install-the-system). The installer keeps its checked copy of the system file, `rom.zip`, in a folder of its own, separate from `sm-t380`, so you need not download it again. To run the commands of that section there, open a normal PowerShell window and run `cd "$HOME\.local\state\gta2swifi-install"` first. On Linux or macOS the folder is `~/.local/state/gta2swifi-install`.
2. If that does not work, [return to Samsung software](RETURN-TO-STOCK.md).

Your agent can run the computer side of both with you. Tell it, for example: `Read the section "Install the system" in docs/INSTALL.md and guide me through it one step at a time. Ask before each command.` This use of the agent is untested.

### Extra checkpoints after an interruption

If a transfer or a checkpoint was cut short, the installer asks a different question when it continues. It prints the full instruction each time; these are the answers it accepts.

| The installer says | Answer | When |
| --- | --- | --- |
| The Recovery transfer is uncertain | `RECOVERY` | LineageOS Recovery opens and its title lines match. Do not start Samsung Android to find out. |
| | `RETRY` | It does not. Enter Download Mode afresh, check the product name and the lock lines again, then answer. The installer returns to checkpoint 5, and to checkpoint 6 if it needs it, and then writes Recovery again. This uses the one Recovery retry of the attempt, the same one as the `SAMSUNG` answer. |
| A format instruction was already shown | `FORMATTED` | Only if Recovery showed that the format succeeded. If you do not know, type `STOP` and finish from [Install the system](#install-the-system). |
| The transfer was interrupted | `STATUS-0` | The tablet shows `Install from ADB complete` with status `0`. |
| | `RETRY` | The computer or the cable failed and Recovery shows no result. Select **Apply from ADB** again first. The installer returns to checkpoint 9. It allows this once. If Recovery asks **Install anyway?**, choose **No** and type `STOP` instead. |

Interrupted transfers and sideload retries were not tried on a tablet.

### Enter Download Mode

1. Leave only this tablet connected, in the same USB port.
2. Power the tablet off: hold **Power**, then choose **Power off**.
3. Hold **Volume Down + Home + Power** together until a warning screen appears, then let go. **Home** is the button below the screen.
4. Press **Volume Up** once. The Download Mode screen appears.
5. Read the small text at the top. Confirm only if **Product Name** is **SM-T380** and none of the lock lines below shows a bad value.

| Line on the screen | Bad value | What it means | What to do |
| --- | --- | --- | --- |
| **FRP LOCK** | ON | A Google account is still on the tablet. | Remove every account (checkpoint 4). |
| **OEM LOCK** | ON | **OEM unlocking** is off. | Turn it on in Developer options. |
| **KG STATE** or **RMM STATE** | Prenormal | Samsung’s temporary lock against other software. | Follow the Wi-Fi advice in Part 4. |
| **KG STATE** or **RMM STATE** | Locked | A Samsung lock for which this guide has no remedy. | Do not continue. |

A missing **KG STATE** line is fine: after the Wi-Fi wait in Part 4, the test tablet showed none.

If a bad value shows, or you cannot read the text, do not confirm. Type `STOP`; nothing has been written to the tablet. Then follow [If the installer stops](#if-the-installer-stops), apply the remedy and begin a new attempt.

### Change the driver with Zadig

Heimdall can write to the tablet only if Windows uses its WinUSB driver for the tablet in Download Mode. The installer asks for this checkpoint only when Windows uses a different driver. This checkpoint has not been tested on a tablet: on the test computer the driver was already WinUSB.

**Change only the device named in step 3.** A wrong choice in Zadig can disable a keyboard, mouse or other USB device until you restore its driver in Device Manager.

1. Open Zadig.
2. Choose **Options → List All Devices**.
3. In the device list, pick the device whose USB ID is **04E8 685D**. If you cannot find it, clear **Options → Ignore Hubs or Composite Parents** and look again. Take the entry that has no interface number (no “MI”). If no entry or more than one entry matches, type `STOP`.
4. Select **WinUSB** as the driver and click **Install Driver** or **Replace Driver**. Approve the Windows prompt and wait for the success message.
5. Close Zadig. Leave the tablet in Download Mode on the same port.

### Start LineageOS Recovery

The tablet is on the Download Mode screen and Recovery has been written. Keep the cable connected. Read all five steps before you press anything, because the timing matters. A failed first attempt is not a problem: it happened in the test, and the installer has a retry for it.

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
| Samsung Android starts, or Samsung’s own Recovery opens | You held the buttons too long, so Samsung software started instead. Type `SAMSUNG` and the code instead of `RECOVERY`. The installer returns to checkpoint 5 and writes Recovery again. For checkpoint 5 you power the tablet off first: from Samsung Android in the usual way, or from Samsung’s Recovery with the power-off entry in its menu. The installer allows this retry once per attempt. This happened in the Windows test, and the second attempt worked. If it happens a second time, type `STOP` and begin a new attempt. |
| The Download Mode warning screen | Press **Volume Up** once to enter Download Mode, then repeat the button sequence from step 1. Do not press Volume Down at the warning: that starts Samsung Android. Nothing is written during this step. |
| A LineageOS Recovery with other title lines | Type `STOP`. It is not the Recovery of this release. Select **Reboot system now** to start Samsung Android. |

## Part 8. After the install

- **Set a PIN, pattern or password** if you skipped it during setup. It protects your files after a restart.
- **USB debugging** is off after a new install. Leave it off unless you need it.
- **Google apps** are not included. Installing them is not covered by this guide; see the [release notes](RELEASE-NOTES.md#what-works).
- **Charging limit.** To stop charging at a level you choose, see [Charging control](RELEASE-NOTES.md#charging-control).
- **Known problems** with this release are listed in the [release notes](RELEASE-NOTES.md#known-issues).

## If a step fails

Do not unplug the tablet during a transfer. Recovery, Download Mode and the installer all wait for you, so there is no need to hurry.

The installer saves its progress on the computer, not in the agent. After you fix the cause, start the agent in a normal PowerShell window as before and tell it: `Go into the sm-t380 folder, run the installer with --status and show me its last line.` If the line starts with `NEED HUMAN`, it names the open checkpoint: continue from there. If it starts with `STOP`, the attempt has ended; see [If the installer stops](#if-the-installer-stops).

Interrupted transfers, a lost cable, a failed format and a rejected file have not been tried on a tablet.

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

<a id="check-adb-on-windows"></a>

### Check adb on Windows

The tablet appears to Windows as a different USB device in each mode, and each needs its own driver.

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

This Device Manager procedure has not been tested on a tablet.

## Install by hand

Use this route only if you cannot use the installer. It writes the same files with the same tablet steps, but nothing checks your tablet or its storage layout for you, and no complete install by hand has been tested. It assumes you can work in a terminal.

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
2. Check that the files arrived intact. Run `sha256sum -c SHA256SUMS` on Linux or `shasum -a 256 -c SHA256SUMS` on macOS; every line must end in `OK`. On Windows, run `Get-FileHash -Algorithm SHA256` on each file and compare the result with the table on the release page.
3. Check who signed them. Run `openssl x509 -in releasekey.x509.pem -noout -fingerprint -sha256` and compare all 64 characters with the fingerprint on the release page, ignoring colons and capital letters. Stop if they differ.
4. Check Recovery against that certificate. Run these two commands. The second must print `Verified OK`.

   ```sh
   openssl x509 -in releasekey.x509.pem -pubkey -noout -out recovery.pub
   openssl dgst -sha256 -verify recovery.pub -signature recovery.img.sig recovery.img
   ```

5. Rename the system ZIP to `rom.zip`. Do not unpack it. Recovery checks its signature during the install.

### Write Recovery

1. [Enter Download Mode](#enter-download-mode) and make the same checks of its screen.
2. Write `recovery.img` with one of these tools. Keep the cable connected until it finishes.
   - **Heimdall.** Run `heimdall detect`. When it finds the tablet, run `heimdall flash --RECOVERY recovery.img --no-reboot` and wait until the transfer and the session end.
   - **Odin.** Pack the image with `tar --format=ustar -cf recovery.tar recovery.img`. Open Odin and wait for a coloured **ID:COM** box. Select **AP → recovery.tar** and leave the other slots empty. Under **Options**, clear **Auto Reboot** and **Re-Partition**. Click **Start** and wait for **PASS!**.
3. [Start LineageOS Recovery](#start-lineageos-recovery) with the buttons and compare its two title lines. If Samsung software starts instead, assume that it has replaced Recovery, and repeat from step 1.

### Install the system

1. **This erases the tablet.** In Recovery select **Factory reset → Format data/factory reset → Format data**. Wait for the message that the format succeeded and go back to the main menu. Stop on a mount or format error.
2. Select **Apply update → Apply from ADB**. On the computer run:

   ```sh
   adb devices
   adb -d sideload rom.zip
   ```

   The first command must show one tablet marked `sideload` before you run the second.
3. Wait for Recovery to finish. Judge the result on the tablet, not on the computer: the computer’s progress can stop near 47%, and adb can report success even when Recovery rejected the file. The tablet must show `Install from ADB complete` with status `0`. If Recovery asks **Install anyway?**, choose **No**. On a signature error or any other status, stay in Recovery and do not restart.
4. Only after status `0`, select **Reboot system now**. The first start can take up to 15 minutes. Complete setup and check that **Settings → About tablet** shows LineageOS 24.0.

<a id="update-later"></a>

## Update LineageOS

**From 24.0-20261127.** Use a local update to install without erasing the tablet. Have at least 3.5 GB free before downloading so there is room for the ZIP and its two working copies. Keep the tablet plugged in during the update. You need at least 20% battery if the tablet is charging or 30% if it isn’t.

1. On the tablet, open the [December release page](https://github.com/CitizenEldon/lineageos-sm-t380/releases/tag/24.0-20261208). Under **Assets**, download `lineage-24.0-20261208-UNOFFICIAL-gta2swifi.zip` (1.05 GB) to **Downloads**. Leave it unopened.
2. Open **Settings → System → System updates**. The November release can show **No updates available** or **The update check failed. Try again later.** Open **System update preferences** and turn on **Update recovery** if it is off. This keeps Recovery matched to the installed system. Go back and tap **Install local update**. Tap **Downloads** on the left (if hidden, tap **≡** first), then tap the ZIP.
3. While **Importing local update…** is on screen, keep the screen awake and stay in **System updates**. At **Update imported**, tap **OK**. Tap the **Dec 8** card marked **LineageOS Local update • Download completed**, then **Install**.
4. At **Apply update**, tap **OK**. Wait through **Preliminary update preparation**, which can stay at 0% for a short time, and the **Android system update** (**Preparing to update…**) dialog. The tablet restarts in Recovery and returns to Android automatically. Allow several minutes.
5. Unlock the tablet. Under **Settings → About tablet**, check that **LineageOS version** reads `24.0-20261208-UNOFFICIAL-gta2swifi`. You can now delete the ZIP from **Downloads** to reclaim about 1 GB.

The tested updates kept files and settings. A local update directly from 24.0-20261127 and the keeping of apps you installed are untested; see the [release notes](RELEASE-NOTES.md#not-tested).

**From 24.0-20261208 onward.** Open **Settings → System → System updates** and tap **Check for updates**. If a newer compatible build appears, download it and tap **Install**. The app supports this project’s update list. An update offered and downloaded from that list is untested.

Moving to this release from Samsung software, from a development build of this project or from another ROM always needs a clean install with **Format data**, and a new PIN afterwards. The installer in Part 7 starts only from Samsung Android 9, and Parts 1 to 4 assume Samsung Android too. From anything else, back up, then use these sections of [Install by hand](#install-by-hand) in order: step 2 of [Check the tablet](#check-the-tablet) for the board revision and bootloader, [Download and check the files](#download-and-check-the-files), [Write Recovery](#write-recovery) and [Install the system](#install-the-system).

<a id="return-to-samsung-stock"></a>

## Return to Samsung software

See [Return to Samsung software](RETURN-TO-STOCK.md). It erases the tablet again and does not clear the Knox flag.
