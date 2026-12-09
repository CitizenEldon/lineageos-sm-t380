# Build and test LineageOS for the SM-T380

Target: LineageOS 24.0, 16 GB SM-T380 rev05, Samsung CUD3 firmware. For published binaries, see the [install guide](../INSTALL.md).

The release replaces Launcher3 and Jelly with `CitizenEldon` forks of LineageOS’s `lineage-24.0` branch. The device overlay centers five dock icons. The Launcher3 fork sets taskbar and navigation spacing for a tablet with hardware keys. The Jelly fork keeps address suggestions in step with the typed text. Switch each app back to LineageOS’s own project when LineageOS’s `lineage-24.0` branch includes that app’s fix.

## Requirements

- x86-64 Linux, case-sensitive filesystem, 400 GB free on SSD, 32 GB RAM.
- Repo, Git LFS, ccache and Android host build packages.
- Samsung CUD3 firmware and the donor files in the device repository’s `SOURCES.md`. Supply proprietary files separately.

A full build from a fresh public checkout on this configuration is untested.

[release.xml](../../local_manifests/release.xml) pins the full tree for build `1796736965`. [gta2swifi.xml](../../local_manifests/gta2swifi.xml) pins six projects and leaves every other project at the revision your LineageOS manifest selects.

## Sync the release sources

Start in a checkout of this repository (the hub) at tag `24.0-20261208`. Sync into a new Android tree, so that no existing local manifest overrides the release manifest.

```bash
set -e
hub=$PWD
tree=$HOME/android/lineage24
mkdir -p "$tree"
cd "$tree"
repo init -u https://github.com/CitizenEldon/lineageos-sm-t380.git \
  -b refs/tags/24.0-20261208 -m local_manifests/release.xml --git-lfs
repo sync -c -j4
```

Stage CUD3 and donor inputs from the device repository’s `proprietary-files.txt` lists. Extract WCNSS and Venus firmware from `NON-HLOS.bin` in BL. From the Android root run `vendor/samsung/gta2swifi/extract-files.sh /absolute/path/to/staged-dump`. Verify all 309 payloads against the [release hashes](../../local_manifests/vendor-payloads.sha256).

```bash
(cd vendor/samsung/gta2swifi && sha256sum -c "$hub/local_manifests/vendor-payloads.sha256")
```

If upstream changes the Settings resources, compare the Battery and Display layouts and row drawables with the originals listed in the device repository’s `SOURCES.md`.

## Choose the product

| Lunch selection | Purpose and access |
| --- | --- |
| `lineage_gta2swifi cp2a user` | Alternate public variant. Build it like the public release, with build-time release keys and a public-only output directory. |
| `lineage_gta2swifi cp2a userdebug` | Public release with standard userdebug tools and policy. Runtime USB debugging and automatic USB debugging at first boot both default to off. |
| `lineage_gta2swifi_lab cp2a userdebug` | Development only. Android and Recovery trust the development host key. Authenticated USB debugging starts at first boot and after a wipe. The ZIP is signed with the Android test certificate. |

All three products use Samsung’s hardware key and PIN services. Keep the development host authorization out of both public variants.

## Build a development update

Run from the Android root. Reserve the output directory `out` for development builds; the public build uses `out-user`. Save the last working ZIP and matching Recovery for rollback. Put only the authorized host’s public key in `device/samsung/gta2swifi/lab-adb.pub` (git-ignored). Keep the private key on the host.

Compile `service-connectivity.jar` on one CPU, then build the rest in parallel. When the build contains duplicate Connectivity interfaces, R8 can drop `registerUsageCallback`, which Android needs to boot. `-j1` alone does not limit R8 to one CPU; `taskset -c 0` does. Substitute another single CPU if CPU 0 is unavailable.

An affected output is an output directory whose `service-connectivity.jar` lacks the method. To recover one, stop any running build and set `RECOVER_CONNECTIVITY=1`; the script then moves the generated `android_common_apex31` service directory aside. For a routine rebuild, the script moves only the cached JAR.

```bash
cd "$tree"
set -e -o pipefail
export OUT_DIR=out
source build/envsetup.sh
test -s device/samsung/gta2swifi/lab-adb.pub
lunch lineage_gta2swifi_lab cp2a userdebug
jar="$OUT_DIR/soong/.intermediates/packages/modules/Connectivity/service/service-connectivity/android_common_apex31/dex/service-connectivity.jar"
# Set RECOVER_CONNECTIVITY=1 only to recover an affected output.
if [[ ${RECOVER_CONNECTIVITY:-0} == 1 && -d ${jar%/dex/*} ]]; then
    mv "${jar%/dex/*}" "$(mktemp -d "$OUT_DIR/prior-apex31.XXXXXX")/"
fi
if [[ -f "$jar" ]]; then
    mv "$jar" "$(mktemp -d "$OUT_DIR/prior-connectivity.XXXXXX")/"
fi
taskset -c 0 build/soong/soong_ui.bash --make-mode -j1 "$jar"
python3 "$hub/tools/check-connectivity.py" --jar "$jar"
m -j8 otapackage recoveryimage check_ota_package_signature dexdump brotli debugfs_static
product="$ANDROID_PRODUCT_OUT"
ota="$product/lineage_gta2swifi_lab-ota.zip"
test -s "$ota" && test -s "$product/recovery.img"
```

Before installation, verify the ZIP signature and that the ZIP targets `gta2swifi`. Require that the metadata does not contain `ota-wipe=yes` and that the updater script writes only SYSTEM and BOOT. Check the tethering APEX in the reconstructed signed SYSTEM for a public, concrete `NetworkStatsService.registerUsageCallback` with code and the `INetworkStatsService` descriptor. With the compiler revision that the release manifest pins, the service DEX must have the same SHA-256 hash as the reference DEX built without the duplicate original-name header; `check-connectivity.py` compares them. Install BOOT, SYSTEM and the matching Wi-Fi module from the same build.

```bash
unzip -p "$ota" META-INF/com/android/metadata
unzip -p "$ota" META-INF/com/google/android/updater-script
out/host/linux-x86/bin/check_ota_package_signature \
  build/make/target/product/security/testkey.x509.pem "$ota"
python3 "$hub/tools/check-connectivity.py" --ota "$ota" --out "$OUT_DIR"
```

## Sign the public build

Sign the custom Samsung BOOT and Recovery images at build time with your private keys, configured in `keys.mk` as LineageOS’s signing guide describes. Keep keys outside the repositories and never commit them. [LineageOS build signing](https://wiki.lineageos.org/signing_builds)

Use a separate checkout and output directory in a private build environment. Mount the prepared signing directory read-only at `vendor/lineage-priv/keys`. Build from the Android root and verify there. Substitute another single CPU if CPU 0 is unavailable.

```bash
set -eo pipefail
export OUT_DIR=out-user
export BUILD_NUMBER=1796736965 BUILD_DATETIME=1796736965
export TARGET_KERNEL_ADDITIONAL_FLAGS="KBUILD_BUILD_VERSION=6 KBUILD_BUILD_TIMESTAMP='Fri Nov 27 17:28:27 CET 2026'"
export GOMAXPROCS=8 NINJA_HIGHMEM_NUM_JOBS=1
# Optional compiler cache.
export USE_CCACHE=1 CCACHE_EXEC=/usr/bin/ccache CCACHE_DIR="$HOME/.cache/ccache"
export BUILD_USERNAME=lineage BUILD_HOSTNAME=android-build
unset WITH_ADB_INSECURE
source build/envsetup.sh
lunch lineage_gta2swifi cp2a userdebug
jar="$OUT_DIR/soong/.intermediates/packages/modules/Connectivity/service/service-connectivity/android_common_apex31/dex/service-connectivity.jar"
mapfile -t inputs < <(sed "s|^out/|$OUT_DIR/|" "$hub/local_manifests/optimizer-inputs.list")
m -j8 "${inputs[@]}"
if [[ -f "$jar" ]]; then mv "$jar" "$(mktemp -d "$OUT_DIR/prior-dex.XXXXXX")/"; fi
taskset -c 0 build/soong/soong_ui.bash --make-mode -j1 "$jar"
python3 "$hub/tools/check-connectivity.py" --jar "$jar"
m -j8 otapackage recoveryimage otatools check_ota_package_signature dexdump apksigner
ota="$ANDROID_PRODUCT_OUT/lineage_gta2swifi-ota.zip"
cert=vendor/lineage-priv/keys/releasekey
"$OUT_DIR/host/linux-x86/bin/check_ota_package_signature" "$cert.x509.pem" "$ota"
python3 "$hub/tools/check-connectivity.py" --out "$OUT_DIR" --ota "$ota"
cmp "$ANDROID_PRODUCT_OUT/recovery.img" <(unzip -p "$ota" recovery.img)
openssl dgst -sha256 -keyform DER -sign "$cert.pk8" -out recovery.img.sig "$ANDROID_PRODUCT_OUT/recovery.img"
openssl dgst -sha256 -verify <(openssl x509 -in "$cert.x509.pem" -pubkey -noout) -signature recovery.img.sig "$ANDROID_PRODUCT_OUT/recovery.img"
```

Inspect the ZIP, Recovery and embedded Recovery update for signing identities, enforcing policies, USB defaults and the Connectivity method. Neither Android nor Recovery may trust the development host. The inspection also finds upstream `test.o` in the tethering module, Bluetooth scenario JSON and diagnostic tools; these are expected.

Public Android and Recovery set `ro.debuggable=0`, `ro.secure=1` and `ro.adb.secure=1`. Fresh Android data defaults to USB debugging off. Recovery starts authenticated adb on the unlocked tablet. Both images carry upstream userdebug policy exceptions for `su`, `backuptool`, `pdt_app`, `qti-testscripts` and `vendor-qti-testscripts`. Recovery’s own domain is permissive. Record the permissive domains compiled into the policy separately from the kernel’s global enforcement mode.

## Install a development update

Use only for authorized updates between compatible development builds with the same key provider. To switch from a build that used software keys to one that uses hardware keys, back up, wipe data in Recovery and enroll again. [Installation guide](../INSTALL.md)

Use known-good Recovery that trusts the ZIP. Record the Recovery that runs and the automatic Recovery update preference. When the preference is on, Android replaces a differing Recovery with the SYSTEM payload at first boot. A full update with the preference off is untested.

Run the commands from the Android tree in the shell where the build set `ota`. Connect only the development tablet by USB. Unlock it and approve USB debugging if prompted. Before Recovery, read the serial and verify device, board, bootloader and build with Platform-Tools. Stop on any failed check.

```bash
set -euo pipefail
ANDROID_SERIAL=$(adb -d get-serialno)
a() { adb -s "$ANDROID_SERIAL" "$@"; }
prop() { a shell getprop "$1" | tr -d '\r'; }
test "$(prop ro.serialno)" = "$ANDROID_SERIAL"
test "$(prop ro.product.device)" = gta2swifi
test "$(prop ro.boot.revision)" = 5
test "$(prop ro.bootloader)" = T380DXS4CUD3
test "$(prop ro.build.type)" = userdebug
case "$(prop ro.build.fingerprint)" in
    samsung/lineage_gta2swifi_lab/gta2swifi:*) ;;
    *) exit 1 ;;
esac
want=$(unzip -p "$ota" META-INF/com/android/metadata | sed -n 's/^post-build-incremental=//p')
[[ $want =~ ^[0-9]+$ ]]
test "$want" -gt "$(prop ro.build.date.utc)"
```

In the same shell, sideload the ZIP and check both Recovery results.

```bash
a reboot sideload
timeout 90 adb -s "$ANDROID_SERIAL" wait-for-sideload
a sideload "$ota"
timeout 90 adb -s "$ANDROID_SERIAL" wait-for-recovery
test "$(prop ro.serialno)" = "$ANDROID_SERIAL"
test "$(prop ro.product.device)" = gta2swifi
test -z "$(prop ro.twrp.version)"
if [[ "$(a shell id -u | tr -d '\r')" != 0 ]]; then
    a root
    timeout 30 adb -s "$ANDROID_SERIAL" wait-for-recovery
fi
log=$(mktemp)
a pull /tmp/recovery.log "$log"
rg 'Update package verification took' "$log" | tail -1 | rg 'result 0'
rg 'Install from ADB complete' "$log" | tail -1 | rg 'status: 0'
a exec-out 'dd if=/dev/block/platform/soc/7824900.sdhci/by-name/fota bs=32 count=1 2>/dev/null' | cmp -n 32 - /dev/zero
```

If any check fails, keep the log and stay in Recovery. After all checks pass, restart in the same shell.

```bash
a reboot
```

Preserve DATA and HIDDEN on updates. Never write EFS, modem or bootloader partitions during port installation. When the Home screen appears, check that `prop sys.boot_completed` returns 1, `prop ro.boot.boot_recovery` returns 0 and `prop ro.build.version.incremental` returns the value of `want`. Unlock the existing user and open a previously saved file.

## Test a build

Run `tools/hwcheck.py` from the hub root against a `lineage_gta2swifi_lab` userdebug build. `--list` lists the checks and `--only` selects groups. The last output line is a JSON result. Exit status 0 means all selected observations passed, 1 a measured failure and 2 missing evidence.

```bash
python3 tools/hwcheck.py --list
python3 tools/hwcheck.py --serial "$ANDROID_SERIAL" --only boot,security,display,input
python3 tools/hwcheck.py --serial "$ANDROID_SERIAL" --only wifi.connectivity,radio.services,power.battery
python3 tools/hwcheck.py --serial "$ANDROID_SERIAL" --only camera.inventory,video.components,video.decode
```

Check SELinux while startup is still in the kernel log, then check for denials after using both cameras and transferring files over Wi-Fi. If wireless debugging was approved for the network once only, switching USB to file transfer may show the network prompt again. Approve the network prompt and recheck the listener. During testing, keep authenticated USB debugging on and preserve saved networks.

For scrolling comparisons, use the same All apps screen, 20 swipes and frame counter across runs.

After testing, delete only test files and apps. Restore the original settings, volume, network, USB mode and Home screen. Use the [hands-on checks](#record-each-hands-on-check) when automation cannot establish a result.

### Record each hands-on check

Use an unlocked 16 GB SM-T380 rev05 with CUD3. Record source revisions, build, boot ID, starting settings and test object. For each check, describe what you see or hear, record evidence and mark pass, fail or pending. List missing checks and blockers. Compare with the [hardware reference](HARDWARE.md).

### Checks that need equipment or a person

- [ ] **Microphone and headset.** Keep the top-edge hole near the headphone jack clear. Listen to speech recorded at arm’s length. Check wired headset microphone routing and buttons, and Bluetooth call audio.
- [ ] **Camera flash.** Compare automatic flash with Samsung stock under the same indoor lighting if available.
- [ ] **Location and card options.** Check location-based time zone and adopted storage.
- [ ] **Overnight battery loss.** With Wireless debugging off, record the time and charge level. Unplug USB, leave saved Wi-Fi on, and turn the screen off. In the morning, record the time, charge level, and any restarts.
- [ ] **Charging.** On release software, check whether charging resumes when the charge level falls to the selected limit. Observe charging on a 5 V wall adapter and the charging screen with the tablet powered off. Record battery runtime and learned capacity separately if measured.
- [ ] **Protected video.** Try playback with a commercial service if available. The Widevine L3 test clip covers only test content.
- [ ] **Install and stock restore.** Back up and follow the [install guide](../INSTALL.md). Record starting software, host, Recovery title, format and sideload results, first boot and stops. For supported same-key updates check data retention. For authorized stock restores check Samsung setup, build, Recovery, Wi-Fi and USB.
- [ ] **USB drive.** On release software, connect a known exFAT drive, open a file and eject it. Reconnect the computer and check charging, file transfer and authorized adb. Physical exFAT file access on the release driver is unverified. Android detects the tested HFS+ drive but cannot open its files.

### Checks to repeat for each build

- [ ] **Display and input.** Adjust brightness, drag into each corner, and scroll. Press Power, Home, Back, Recents, and both volume keys. Rotate and return to portrait. Look for the full Calculator answer and the two-row Home clock on a fresh layout. Check the Updater security label in portrait for wrapping.
- [ ] **Camera and playback.** Open Camera, take a photo, wait for the thumbnail, open Gallery and return to Camera. Repeat for both lenses in portrait and landscape. Play 1080p AVC and 720p HEVC clips. Seek, pause and press Home in a picture-in-picture player.
- [ ] **USB file copy.** Select **File transfer**. In the host file manager copy a 1 MiB test file to the tablet’s **Download** folder, read it back, compare bytes and delete it. Enumeration alone does not verify a copy. Host tools must use the current session’s folder handle. Restore the previous USB mode and confirm authenticated debugging.
- [ ] **Sleep, Wi-Fi, and memory.** Record the boot ID and suspend success count. Leave saved Wi-Fi on, disconnect USB data, and turn the screen off. After 60 seconds, wake the tablet, reconnect, and compare the counters and boot ID. Open a web page, switch between apps, and record stalls.
- [ ] **Recovery and data.** During an authorized update, record the Recovery version, signature verification, and installation status. Require status 0. Reboot, unlock, and open an existing file. Record the Recovery update preference. With it on, check the replacement Recovery after Android’s first boot. For a same-provider update, unlock with the existing PIN and check the original files and protected app key.

### Options for the automatic checks

Use Python 3.8 or later and Android Platform-Tools on Linux or macOS with a development userdebug target.

| Check | What you need |
| --- | --- |
| Wi-Fi | Join a network. Use `--ping ADDRESS` for a host that answers ICMP. |
| Audio and video | Stage matching `stagefright` and `slesTest_recBuffQueue` executables in the device path, native test directory, or `/data/local/tmp/`. Disconnect external audio routes before `audio.acoustic`. It uses a temporary microphone recording. Restore the original volume afterward. |
| Camera and motion | Install matching CTS Verifier, grant Camera permission, close it, light both scenes, and put the tablet on a still stand. Check that a new photo opens in Gallery. |
| Bluetooth and GPS | Use `--bt-name NAME` with a visible peer. Optional Linux pairing uses `--bluez-peer TABLET_MAC` and can create a persistent bond. Use `--bluez-source SOURCE` for incoming audio. For `--outdoors`, start a precise GPS request first. Check for a position fix. Satellite reports alone do not confirm one. |
| Card and sleep | Use `--sd-inserted` for a backed-up portable card. Use `--suspend` only with USB data disconnected, a working separate debug transport, and a free RTC wake alarm or prepared `--external-wake` fixture. Otherwise use the manual sleep check above. |

## Verify the source checkout

From the Android root, compare each checkout with the release manifest. Git LFS supplies the four WebView APKs. After extraction, recheck vendor hashes. Verify the target, timestamp, SDK and patch level in the signed ZIP metadata.

```bash
repo forall -e -c 'test "$(git rev-parse HEAD)" = "$REPO_RREV" && git diff --quiet HEAD --'
unzip -p "$ota" META-INF/com/android/metadata
```

The published ZIP identifies `gta2swifi`, SDK 37, patch level `2026-12-01` and timestamp `1796736965`. Rebuilding with your own signing keys produces different signed files. The installer expects the project’s published hashes.
