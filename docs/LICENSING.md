# Component licences and notices

Apache 2.0 covers this project’s original work. LineageOS, Android, the Linux kernel, and other contributors’ code retain their own licences and notices. Three device Wi-Fi helpers in `wifi/helper` lack an explicit licence header or established separate terms. They are `mac.h`, `prepare.cpp`, and `stage.cpp`. [Project licence](../LICENSE) · [Kernel copying notice](../licenses/Linux-kernel-COPYING.txt)

The signed system ZIP includes the Samsung firmware and libraries, donor-device libraries, and Widevine components the tablet needs. Their owners’ terms apply. The project licence grants no additional rights to these components. [Qualcomm firmware terms](../licenses/Qualcomm-firmware.txt) · [Qualcomm component notices](../licenses/Qualcomm-NOTICE.txt)

To build from source, supply the stock and donor files. The vendor repository contains the extractor, file lists, and notices. It omits proprietary files. Installing the signed ZIP requires no extraction. [Source repositories](../local_manifests/gta2swifi.xml)
