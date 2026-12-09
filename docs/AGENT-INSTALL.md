# First install with an agent

Run the launcher from the root of the same checkout throughout. Choose the command for the computer connected to the tablet, or for the rehearsal computer.

| System | Installer command |
| --- | --- |
| Windows 11, native terminal | `powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File tools/install.ps1` |
| Linux or macOS | `bash tools/install.sh` |

Before starting real mode or asking the owner to change the tablet, tell them what to do if OEM unlocking is unavailable. Leave Samsung Android powered on with working Wi-Fi and automatic date and time. On one previously unlocked SM-T380, the OEM unlocking option appeared ten seconds after Wi-Fi connected. The reported wait of up to seven days and the outcome on a never-unlocked tablet are unverified. Stay on Samsung software and avoid repeated resets. Point the owner to the [install and update test coverage](RELEASE-NOTES.md#not-tested).

Append the arguments below to the launcher command. At each checkpoint, copy the installer’s last NEED HUMAN, STOP or STEP 10 OK line as your entire reply.

- **Rehearsal.** In the supplied checkout, run the launcher with `--simulate SCENARIO`. Use the scenario the owner requested: `good`, `wrong-device`, `bad-checksum` or `decline`. If it cannot start, check Git and Python as described below. Rehearsals require no USB tools or drivers.
- **Real install.** Use `--real COMMIT` in the clean detached checkout from the [install guide](INSTALL.md#start-the-installer). Compare the full output of `git rev-parse HEAD` with the installer commit on the GitHub release page. At the first prompt, the owner compares the full certificate fingerprint with the one on that release page. Stop if either value differs or the release is unavailable. Both launchers verify the same four files. [GitHub release](https://github.com/CitizenEldon/lineageos-sm-t380/releases/tag/24.0-20261208) · [Shared installer](../tools/agent_installer.py)
- **NEED HUMAN.** Relay the line and end your turn. In both modes, the owner runs the displayed command in their own foreground terminal and answers there. Never run that command, allocate a terminal, send answers, or edit progress.
- **Resume.** After the owner says the command finished, or after an interruption, use `--status` in the original checkout if its `.gta2swifi-install` directory exists. In a fresh checkout, start with the requested mode. If the session is active, wait. If the owner declines in chat or sees an unsafe screen, have them type STOP at the owner prompt. Relay the saved diagnostic.
- **STOP or STEP 10 OK.** Relay the line and end the session. Follow only the retry offered in the owner terminal. Stay in Recovery after a failed sideload. Reboot only if the tablet reports status 0. Only the owner may use `--reset` to archive a stopped or finished real session.

## Missing tools

Use the owner’s regular desktop session. On Windows, check each installer terminal with the PowerShell command below. If it prints `True` or the title says **Administrator**, close it. Turn off **Run this profile as Administrator** in Windows Terminal profile settings. Close the entire elevated window, launch PowerShell from Start, and check for `False`. [Windows Terminal profile settings](https://learn.microsoft.com/en-us/windows/terminal/customize-settings/profile-general#automatically-run-as-administrator)

```powershell
([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
```

Before a real install, find Git, Python 3.8+, OpenSSL, curl, adb (Android Platform-Tools), and Heimdall with PowerShell `Get-Command` or shell `command -v`. Check versions, including `py -3 --version` or `python3 --version`, and `heimdall version`. Show the owner the missing tools, exact packages, and proposed PATH changes. Ask before installing each missing tool. Stop if they decline.

- **Windows 11 x64.** Use `winget install --exact --id ID` for each missing package. The IDs are `Git.Git`, `Python.Python.3.13`, `Google.PlatformTools`, and `MSYS2.MSYS2`. Install Heimdall and OpenSSL in MSYS2 UCRT64. Follow the package commands and user Path steps in the Windows setup guide. Windows supplies curl.exe. If winget is unavailable, use the linked publisher installers. [Windows setup](INSTALL.md#windows-agent-setup)
- **macOS.** Use Homebrew for `git`, `python`, `openssl@3`, `curl`, and the android-platform-tools cask. Build Heimdall from the maintainer’s source with Homebrew’s `cmake` and `libusb` and the option `-DDISABLE_FRONTEND=true`. Put `heimdall` on PATH. [Platform-Tools cask](https://formulae.brew.sh/cask/android-platform-tools) · [Heimdall build instructions](https://git.sr.ht/~grimler/Heimdall)
- **Linux.** Use the distribution’s packages. Debian and Ubuntu use `git python3 openssl curl adb heimdall-flash android-sdk-platform-tools-common`. Check the Android and Samsung USB rules before real mode.

After installing a tool or changing Path, open a new terminal. Repeat the discovery and version checks. If Windows still cannot find a tool, sign out, sign back in, and repeat the checks. Before you continue, verify the tools work in that terminal. A real install also requires a verified external backup, matching stock firmware, and access to Windows with Odin.

On Windows, the owner can prepare the Google USB Driver in advance. Open a separate Administrator terminal in the extracted folder containing `android_winusb.inf`, run `pnputil /add-driver android_winusb.inf /install`, and choose **Install** when Windows asks about **Google LLC**. Close that terminal. Windows can then recognise Recovery. If `adb devices` does not show the tablet in `sideload`, follow the Device Manager steps. [Recovery driver instructions](INSTALL.md#check-adb-on-windows)

If Download Mode uses Samsung’s driver, the installer asks the owner to open Zadig. The owner replaces the driver on the matching physical `04E8:685D` device with WinUSB for Heimdall. To use Odin later, restore Samsung’s driver for that device in Device Manager. [Zadig instructions](INSTALL.md#change-the-driver-with-zadig) · [Restore the Samsung driver for Odin](RETURN-TO-STOCK.md#odin-windows-untested)
