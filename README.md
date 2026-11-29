# LineageOS 24.0 for Samsung SM-T380

This unofficial Android 17 release supports the **Galaxy Tab A 8.0 (2017) Wi-Fi, 16 GB SM-T380, board revision 05** (`gta2swifi`). Tests cover one US (XAR) tablet with Samsung Android 9 firmware and bootloader `T380DXS4CUD3`. Other boards, capacities, regions, and firmware are unverified. Do not install on the LTE SM-T385.

**A first install erases internal storage and permanently trips the Samsung Knox warranty flag.** Check that you can open your backup on another device.

If **OEM unlocking** is missing or Download Mode shows **KG STATE: Prenormal**, stay on Samsung Android, join Wi-Fi with automatic date and time on, and check both again. This cleared the lock on the test tablet, which had been unlocked before, had no SIM, and had never been on a carrier or payment plan. Other tablets may need the reported wait of up to seven days of uninterrupted uptime. Avoid repeated resets. A tablet that has never been unlocked is untested. [Install, update, or restore Samsung software](docs/INSTALL.md)

In build **1795815178**, the English welcome title fits in portrait and landscape. The Windows 11 installer downloaded and verified this release and completed all ten steps from Samsung Android 9 on the previously unlocked tablet. Heimdall on Debian 13 restored Samsung Android 9 with the XAR firmware. [Hardware results and known issues](docs/RELEASE-NOTES.md) · [Release files and installer test](https://github.com/CitizenEldon/lineageos-sm-t380/releases/tag/24.0-20261127)

## Install with your AI agent

Copy the full installer commit (40 characters) and signing certificate SHA-256 fingerprint (64 hexadecimal digits) from the release page. Replace COMMIT in the instruction below before giving it to your agent. At the certificate prompt, compare the entire fingerprint. Stop if either value differs or the release is unavailable. [GitHub release 24.0-20261127](https://github.com/CitizenEldon/lineageos-sm-t380/releases/tag/24.0-20261127)

```text
For an experimental first install, check git --version first. If Git is missing, ask before installing Git for this system, then verify it in a fresh terminal. Clone https://github.com/CitizenEldon/lineageos-sm-t380.git into a new, empty sm-t380 directory. Check out COMMIT detached and verify git rev-parse HEAD equals COMMIT. Stop if the approved commit is missing or differs. Read docs/AGENT-INSTALL.md at that commit and use its installer for this computer.
```

For a hardware-free rehearsal in a fresh checkout, tell your agent “Read docs/AGENT-INSTALL.md and rehearse the good scenario.”

## Build from source

The local manifest lists the device, kernel, and vendor repositories and branches. The vendor repository gives extraction instructions. The signed ZIP includes the files needed to run the tablet. [Local manifest](local_manifests/gta2swifi.xml) · [Component notices](docs/LICENSING.md)

[Build instructions](docs/dev/RUNBOOK.md) · [Hardware reference](docs/dev/HARDWARE.md) · [Hands-on checklist](docs/dev/HUMAN-CHECKLIST.md)
