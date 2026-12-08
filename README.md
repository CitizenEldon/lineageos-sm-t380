# LineageOS 24.0 for the Samsung Galaxy Tab A 8.0 (2017) Wi-Fi

This project replaces the Samsung software on one old tablet, the **SM-T380**, with [LineageOS](https://lineageos.org/) 24.0, a free version of Android 17. It is an unofficial build by one person, tested on one tablet. The LineageOS project does not support it.

## Is it for your tablet?

It is for the **Galaxy Tab A 8.0 (2017) Wi-Fi, model SM-T380, 16 GB**, running Samsung Android 9. The installer also checks two things before it changes anything: board revision 05 and bootloader version `T380DXS4CUD3`.

It is **not** for the LTE model SM-T385. Tablets from sales regions other than the United States are unverified.

## Before you decide

- A first install **erases everything** on the tablet.
- It **permanently sets Samsung’s Knox warranty flag**, a marker that records that non-Samsung software was installed.
- The bootloader stays unlocked, so someone who holds the tablet can tamper with it more easily.
- Some banking, work and streaming apps may refuse to run.
- Google apps are not included.

Everyday hardware works: screen, Wi-Fi, Bluetooth, GPS, cameras, sound, microSD, charging and sleep. The [release notes](docs/RELEASE-NOTES.md) list what works, the known issues and what is untested.

## Install

Already running 24.0-20261127? [Update through Settings](docs/INSTALL.md#update-lineageos) without erasing the tablet.

Follow the **[install guide](docs/INSTALL.md)**. It assumes no experience with tablets, but you type commands on a computer, and recovering from a failed install means working in a terminal. The guide says so before you start.

The first-install guide uses an AI agent on Windows 11. You give the agent one instruction. An installer then checks the files and the tablet, and you press the tablet’s buttons and confirm each stage. The guide contains the instruction. You can rehearse the install without a tablet first.

- [Release files and verification values](https://github.com/CitizenEldon/lineageos-sm-t380/releases/tag/24.0-20261208)
- [Return to Samsung software](docs/RETURN-TO-STOCK.md)

To report a problem, [open an issue](https://github.com/CitizenEldon/lineageos-sm-t380/issues) and include the release name and what the tablet showed.

## Build from source

The [local manifest](local_manifests/gta2swifi.xml) names the device, kernel and vendor repositories and the two LineageOS apps this project changes, Launcher3 and Jelly. The [build guide](docs/dev/BUILD.md) covers building, signing and testing, and the [hardware reference](docs/dev/HARDWARE.md) describes the tablet’s parts and drivers. [AGENTS.md](AGENTS.md) holds the rules for AI agents that change the port.

## Licences

Apache 2.0 covers this project’s original work ([LICENSE](LICENSE)). LineageOS, Android, the Linux kernel and other contributors’ code keep their own licences and notices ([kernel copying notice](licenses/Linux-kernel-COPYING.txt)). Three Wi-Fi helper files in the device repository’s `wifi/helper` folder, `mac.h`, `prepare.cpp` and `stage.cpp`, have no licence header and no separate terms.

The signed system ZIP includes the Samsung firmware and libraries, libraries from a donor device, and the Widevine components that the tablet needs. Their owners’ terms apply, and the project licence grants no additional rights to them ([Qualcomm firmware terms](licenses/Qualcomm-firmware.txt), [Qualcomm component notices](licenses/Qualcomm-NOTICE.txt)).

To build from source you supply the Samsung and donor files yourself. The vendor repository contains the extractor, the file lists and the notices, and no proprietary files. Installing the signed ZIP needs no extraction.
