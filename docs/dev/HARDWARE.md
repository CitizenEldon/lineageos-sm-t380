# SM-T380 revision 05 hardware

Galaxy Tab A 8.0 (2017) Wi-Fi, 16 GB, SM-T380 rev05, bootloader `T380DXS4CUD3`. Unless marked otherwise, results cover development software on one tablet. [Signed release results](../RELEASE-NOTES.md)

## Components and drivers

Names, buses, ratings and firmware sources follow the device tree and CUD3 firmware. Only some have independent hardware confirmation. Paths are relative to `device/samsung/gta2swifi`.

| Component | Hardware | Driver or service and status |
| --- | --- | --- |
| Processor and memory | Qualcomm APQ8017/MSM8917, Cortex-A53, Adreno 308, msm8937 platform. | 64-bit ARM app runtime, some 32-bit vendor services, LZ4 swap. App heap growth limit 192 MiB, maximum 512 MiB. The device tree reserves 3 MiB for the bootloader at 0x8f600000–0x8f8fffff. Restarts work. Which component writes to that range, and long-term stability, are unknown. |
| Display and graphics | Samsung S6D7AA0X11 / TV080WXM, DSI0, 800 × 1280 at 60 Hz. | `display/`: legacy mapper, Qualcomm compositor and board lights. `power/`: minimum GPU clock 598 MHz while a finger touches the screen, 270 MHz afterward. Display works. |
| Touch, keys and cover | STM FTS8 at I²C 0x49 handles touch, Back and Recents. GPIOs serve Home and Volume Up, the power-management chip serves Power and Volume Down, and GPIO 46 serves the lid switch. | `input/` maps keys. Touch and buttons work. By default, closing the lid puts the tablet to sleep. Updates keep existing settings. Simulated lid events sleep and wake the tablet. A physical cover is untested. |
| Motion and grip | ST K2HH at 0x1d. Board sources list Semtech SX9306 at 0x29. | `sensors/` reads acceleration via Linux IIO. Stationary readings and rotation work. On 5 GHz channel 36, the Wi-Fi driver lowers its power limit while a hand is at the bottom edge. Radiated power is unmeasured. |
| Audio | Qualcomm Cajon codec and DSP, NXP TFA9890 at I²C6 0x34, QUAT MI2S speaker. | `audio/` sets routes. The kernel waits for factory calibration, loads Samsung HQ tuning and unmutes the amplifier. Recorder and Camera use the top-edge microphone near the headphone jack. Recording, speaker and headphone playback work. The DSP runs despite limited shell access to its status. Wired headset microphone and buttons are untested. |
| Cameras | Rear S5K4H5YC (8 MP), DW9807 focus and SM5703 flash. Front S5K5E3YX (5 MP). | `camera/` exposes both IDs at boot through the 32-bit provider. Preview uses NV12 Venus. Both cameras save JPEGs. Both record 1080p AVC with mono AAC on development builds. Release video recording and a same-scene stock flash comparison are untested. Auto flash can fire indoors. |
| Video and protected playback | Qualcomm Venus encoder/decoder, firmware from CUD3 BL. | `media/` registers 32-bit Qualcomm OMX components. Hardware AVC decoding uses linear reference buffers. `security/` supplies ClearKey and Widevine L3. Licensed test content plays over Wi-Fi. Commercial streaming is untested. |
| Wi-Fi and Bluetooth | WCN3660B on WCNSS Pronto. | `wifi/` installs Prima, firmware and regulatory data. `bluetooth/` selects Pronto. Hotspot internet, Bluetooth keyboards and audio playback work. At startup, services stage the Wi-Fi and Bluetooth addresses and then unmount the read-only EFS. |
| GPS and radio services | WGR7640, Qualcomm modem subsystem. | `gps/` supplies positioning and offline time zones. GPS works. Location-based time zone is untested. Five `radio/` services run with read-only factory partition descriptors. The debug shell has limited access to their properties. |
| Internal storage and microSD | eMMC on SDHC1, microSD on SDHC2. | `storage/` registers the card controller and supplies exFAT tools. microSD works. |
| USB-C and suspend | S2MM005 and SM5703 accessory switch. | `usb/` provides file transfer. Deep sleep works with Wi-Fi connected and USB data disconnected. Active USB data keeps the controller busy. |
| USB accessories | Type-C controller selects host mode. | Reconnect and raw reads work with the release driver on the tested drive. Physical exFAT file access is unverified. FAT32 coverage is limited to a disk image. The tested HFS+ drive is detected but does not mount. Non-storage accessories are untested. |
| Battery and charging | SM5703 charger and gauge, 5,000 mAh design capacity. | `health/` serves Android and Recovery. Reported USB limit 500 mA. The [charging limit](../RELEASE-NOTES.md#charging-control) defaults off and can pause charging at the selected level. Charging does not pause below 25% charge. During a pause, charging resumes if the battery falls to 15% or below. Both thresholds were tested with simulated charge levels only. Learned capacity is unverified. [Screen-off drain](../RELEASE-NOTES.md#what-works) |
| Thermal control | Pack and case share a temperature input in the board design. | `power/` supplies thermal readings and performance controls. `pa-therm0-adc` reports high temperatures that no independent measurement has confirmed. Recovery logs an unnamed maximum. Physical thermistor switching and sustained throttling are unverified. |
| Credentials and encryption | CUD3 Keymaster and Gatekeeper in Samsung’s trusted execution environment. | AES-GCM and P-256 app keys report security level 1 (trusted environment); attestation reports security level 0 (software). After restart, credential-encrypted files stay locked on a wrong PIN and open with the correct PIN. Android delays retries. Hardware enforcement of the delay is unverified. USERDATA uses ext4 file-based encryption. SELinux is enforcing. An SELinux denial in the shell log does not by itself show a hardware fault. Android Verified Boot is off. |
| Boot and Recovery | Separate 32 MiB BOOT and RECOVERY partitions. | Boot image packer: version-0 header, 2,048-byte pages, appended rev05 device tree, Qualcomm device-tree table and Samsung trailer. Recovery verifies signed ZIPs and applies single-slot (non-A/B) updates. |

## Storage map

Aliases and sizes come from the CUD3 partition map and Recovery fstab. On-tablet checks cover RECOVERY readback at p24 and HIDDEN/USERDATA geometry. Other sizes lack full independent measurement. Before any authorized raw write of a Recovery image, verify the node and byte count on the target under `/dev/block/platform/soc/7824900.sdhci/by-name/`.

| Alias | eMMC partition | Use |
| --- | --- | --- |
| `efs` | p22 | Factory identifiers. Keep read-only. |
| `boot` / `recovery` | p23 / p24, 33,554,432 bytes each | Boot images. A signed development update writes BOOT and carries the Recovery payload on SYSTEM. |
| `fota` | p26, 5,243,904 bytes | Recovery maps this to `/misc`. The command area starts with 32 bytes. Preserve the rest. |
| `system` | p45, 3,674,210,304 bytes | Single ext4 volume with vendor, product, system_ext, and ODM. |
| `cache` | p46, 314,572,800 bytes | Recovery cache. |
| `hidden` | p47, 83,886,080 bytes | Persistent ext4 `/metadata`. |
| `userdata` | p48, 11,358,154,752 bytes | Encrypted ext4 `/data`. On the reference tablet, DATA and HIDDEN use 4 KiB blocks and 256-byte inodes. |

Leave Samsung MODEM, DSP, APNHLOS, and bootloader firmware in place during port updates. The kernel accepts authenticated RPMB data writes through the Samsung listener. SSD and PERSIST stay read-only. Startup services unmount EFS after reading the identifiers.

With automatic Recovery updates on, Android compares the installed Recovery with the payload on SYSTEM and replaces it if they differ. [Install and update test coverage](../RELEASE-NOTES.md#not-tested)
