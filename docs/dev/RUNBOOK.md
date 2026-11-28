# Develop and test the SM-T380 port

Use this procedure to build and sign LineageOS for the 16 GB SM-T380, board revision 05, with CUD3 firmware. Release **1795815178** passes ZIP and Recovery signature and content checks. Extraction from the listed inputs reproduces all 309 proprietary files and four generated build files. For tablet results and limits, see the [release notes](../RELEASE-NOTES.md) and the [release test record](https://github.com/CitizenEldon/lineageos-sm-t380/releases/tag/24.0-20261127).

## Sync a separate checkout

Start in the hub checkout on x86-64 Linux. Use a case-sensitive filesystem, Repo, Git LFS, and the Android host build packages. Allow 400 GB of free SSD space and 32 GB of RAM. A full build from a fresh public checkout on this hardware remains untested. The source tree supplies Java and Clang.

```bash
set -e
hub=$PWD
tree=$HOME/android/lineage24
mkdir -p "$tree"
cd "$tree"
repo init -u https://github.com/LineageOS/android.git -b lineage-24.0 --git-lfs
mkdir -p .repo/local_manifests
cp "$hub/local_manifests/gta2swifi.xml" .repo/local_manifests/
repo sync -c -j4
```

The manifest selects the three SM-T380 projects and Sony TimeKeep. The vendor repository supplies the extractor and notices. Stage the CUD3 and donor files listed in the device’s `proprietary-files.txt` files. Take the WCNSS and Venus firmware from `NON-HLOS.bin` in the BL archive. From the Android root, run `vendor/samsung/gta2swifi/extract-files.sh /absolute/path/to/staged-dump`. Record the source revisions, upstream manifest, and uncommitted differences before building.

If upstream changes the Settings resources, compare the Battery and Display layouts and row drawables with the originals listed in the device repository’s `SOURCES.md`.

## Choose the product

| Lunch selection | Purpose and access |
| --- | --- |
| `lineage_gta2swifi cp2a user` | Alternate public user build. Use build-time release keys and a public-only output directory. |
| `lineage_gta2swifi cp2a userdebug` | Public release. Uses standard LineageOS userdebug tools and policy. Runtime debugging and automatic USB debugging default off. Neither public variant trusts the development host key. |
| `lineage_gta2swifi_lab cp2a userdebug` | Development only. Android and Recovery trust the development host key. Authenticated USB debugging starts on first boot and after a wipe. The ZIP uses the Android test certificate. |

All three products use Samsung’s hardware key and PIN services. Keep the development host authorization out of both public variants.

## Build a development update

From the Android root, reserve `out` for development. Keep the matching ZIP and Recovery from your last working build for rollback. Put the authorized host’s **public** debugging key in the ignored file `device/samsung/gta2swifi/lab-adb.pub`. Keep the private key on the host.

The R8 optimizer can discard `registerUsageCallback` when it sees two definitions of the same Connectivity interface. Android cannot start without that method. Run the Soong rule for the service on **one CPU**, then build the rest in parallel. Ninja’s `-j1` alone lets the optimizer use several workers. Use CPU 0 if available, or substitute another single CPU.

For an output with this fault, stop the build and move the generated `android_common_apex31` service directory aside. For a routine rebuild, move only the cached JAR. The checker includes the reference digest for these source revisions.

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

Before installation, verify the ZIP signature and the `gta2swifi` target. Check that the metadata omits `ota-wipe=yes` and the updater writes only SYSTEM and BOOT. The checker reconstructs SYSTEM from the signed ZIP and inspects the tethering APEX. Require a public, concrete `NetworkStatsService.registerUsageCallback` with code and the descriptor from `INetworkStatsService`. For this compiler revision, compare the regenerated service DEX with the reference compiled without the duplicate original-name header. Keep the matching BOOT, SYSTEM, and Wi-Fi module together.

```bash
unzip -p "$ota" META-INF/com/android/metadata
unzip -p "$ota" META-INF/com/google/android/updater-script
out/host/linux-x86/bin/check_ota_package_signature \
  build/make/target/product/security/testkey.x509.pem "$ota"
python3 "$hub/tools/check-connectivity.py" --ota "$ota" --out "$OUT_DIR"
```

## Sign the public build

Use a separate output directory for public builds. Sign the custom Samsung BOOT and Recovery images at build time. Configure the project keys through LineageOS’s private `keys.mk`. Keep the key directory outside the repositories, mount it read-only during the build, and never commit it. [LineageOS build signing](https://wiki.lineageos.org/signing_builds)

In a separate checkout, mount your prepared signing directory read-only at `vendor/lineage-priv/keys` in a private build environment. Run these commands from the Android root. Use CPU 0 if available, or substitute another single CPU. Verify the signed files in the same environment.

```bash
set -eo pipefail
export OUT_DIR=out-user
export BUILD_USERNAME=lineage BUILD_HOSTNAME=android-build
unset WITH_ADB_INSECURE
source build/envsetup.sh
lunch lineage_gta2swifi cp2a userdebug
jar="$OUT_DIR/soong/.intermediates/packages/modules/Connectivity/service/service-connectivity/android_common_apex31/dex/service-connectivity.jar"
if [[ -f "$jar" ]]; then mv "$jar" "$(mktemp -d "$OUT_DIR/prior-dex.XXXXXX")/"; fi
taskset -c 0 build/soong/soong_ui.bash --make-mode -j1 "$jar"
python3 "$hub/tools/check-connectivity.py" --jar "$jar"
m -j5 otapackage recoveryimage otatools selinux_policy check_ota_package_signature apksigner dexdump
ota="$ANDROID_PRODUCT_OUT/lineage_gta2swifi-ota.zip"
cert=vendor/lineage-priv/keys/releasekey
"$OUT_DIR/host/linux-x86/bin/check_ota_package_signature" "$cert.x509.pem" "$ota"
python3 "$hub/tools/check-connectivity.py" --out "$OUT_DIR" --ota "$ota"
cmp "$ANDROID_PRODUCT_OUT/recovery.img" <(unzip -p "$ota" recovery.img)
openssl dgst -sha256 -keyform DER -sign "$cert.pk8" -out recovery.img.sig "$ANDROID_PRODUCT_OUT/recovery.img"
openssl dgst -sha256 -verify <(openssl x509 -in "$cert.x509.pem" -pubkey -noout) -signature recovery.img.sig "$ANDROID_PRODUCT_OUT/recovery.img"
```

Inspect the ZIP, Recovery, and embedded Recovery update. Check their signing identities, enforcing policies, USB defaults, and the Connectivity method. Verify that neither image trusts the development host. Expected upstream files include the tethering module’s `test.o`, the Bluetooth scenario JSON, and diagnostic tools.

In build 1795815178, Android and Recovery set `ro.debuggable=0`, `ro.secure=1`, and `ro.adb.secure=1`. On fresh data, Android starts with USB debugging off. Recovery starts authenticated adb on the unlocked tablet. Both images include upstream userdebug policy exceptions for `su`, `backuptool`, `pdt_app`, `qti-testscripts`, and `vendor-qti-testscripts`. Recovery also marks its own process domain permissive. Record the compiled domain list separately from the kernel’s global enforcing state.

## Install a development update

Use this procedure only for an authorized update between compatible development builds with the same key provider. Switching from software keys to hardware keys requires a backup, a Recovery data wipe, and fresh enrollment. Follow the [installation guide](../INSTALL.md). Use a known-good Recovery that trusts the ZIP. With automatic Recovery updates on, Android replaces a different Recovery with the payload on SYSTEM at first boot. Record the preference and the Recovery that ran. A full update with the preference off remains untested.

From the Android tree, use the `ota` set above. Connect only your development tablet by USB. Unlock it and approve the USB debugging prompt if it appears. Before entering Recovery, use Platform-Tools to read the serial and check the device, board, bootloader, and build. Stop if any check fails.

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

In the same shell, sideload the ZIP and check Recovery’s verification and installation results.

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

Preserve DATA and HIDDEN during an update. Never write EFS, modem or bootloader partitions during port installation. After Home appears, check `prop sys.boot_completed` (1), `prop ro.boot.boot_recovery` (0) and `prop ro.build.version.incremental` (the value in `want`). Unlock the existing user and open a previously saved file.

## Test an update

From the hub root, list the checks and select groups for your development tablet. The checker requires a userdebug target. The last line contains JSON. Exit status 0 means all selected observations passed, 1 means a measured failure, and 2 means evidence is missing.

```bash
python3 tools/hwcheck.py --list
python3 tools/hwcheck.py --serial "$ANDROID_SERIAL" --only boot,security,display,input
python3 tools/hwcheck.py --serial "$ANDROID_SERIAL" --only wifi.connectivity,radio.services,power.battery
python3 tools/hwcheck.py --serial "$ANDROID_SERIAL" --only camera.inventory,video.components,video.decode
```

Check SELinux while the kernel log includes startup. Check for denials after using both cameras and transferring files over Wi-Fi. With one-time network approval for wireless debugging, switching USB to file transfer can prompt for permission again. Recheck the listener after the network prompt is approved. Leave authenticated USB debugging on and preserve saved Wi-Fi networks.

Open Camera, take a photo, wait for the thumbnail, then open Gallery and return. Repeat for both lenses and orientations. For USB transfer use the host file manager or the tablet’s **Download** folder. Write 1 MiB, compare the returned bytes and delete it. USB enumeration alone cannot establish a successful copy. For sleep, leave Wi-Fi connected and disconnect USB data. For scrolling, use the same All apps screen, 20 swipes and frame counter across runs.

Use the [hands-on checklist](HUMAN-CHECKLIST.md) when a check needs a person. Delete only test files and apps. Restore the original settings, volume, network, USB mode, and Home screen. Record the source revisions, build, result, evidence, missing checks, and blockers.

## Match the publication sources to the signed files

Before building, record the build number and the three clean input repositories. Keep the receipt with the signed files. Set `receipt` to the path for the new receipt and export the chosen `BUILD_NUMBER`.

```bash
python3 "$hub/tools/source-identity.py" --android "$tree" record "$receipt" --build "$BUILD_NUMBER"
```

To verify a build, use the clean Android checkouts at the exact three commit IDs in its receipt. Set `publication` to the directory containing the three bare publication copies, `dump` to the fresh stock and donor dump, and `ota` to the signed ZIP. The verifier reads the `lineage-24.0` branch in each copy.

For release **1795815178**, the device release commit edits four Markdown files. Its parent has the device tree in the build receipt. With the publication copies for that release, prepare a temporary directory for the verifier.

```bash
set -e
publication=$(realpath "$publication")
inputs=$(mktemp -d)
device=android_device_samsung_gta2swifi.git
branch=refs/heads/lineage-24.0
parent=$(git -C "$publication/$device" rev-parse "${branch}^")
test "$(git -C "$publication/$device" rev-parse "${parent}^{tree}")" = 1f651f8494e26e042b69cddb6b95a53b91740646
git init -q --bare "$inputs/$device"
git -C "$inputs/$device" fetch -q --no-tags "$publication/$device" "$parent:$branch"
ln -s "$publication/android_kernel_samsung_msm8937.git" "$inputs/"
ln -s "$publication/proprietary_vendor_samsung_gta2swifi.git" "$inputs/"
publication=$inputs
```

Run the check against the receipt and signed files.

```bash
python3 "$hub/tools/source-identity.py" --android "$tree" verify "$receipt" "$publication" "$dump" --ota "$ota"
```

The verifier checks the OTA identity, device and kernel trees, extraction lists, and reconstructed vendor file paths, modes, and bytes. Save the result with the build. The hub release has one root commit. Its ID on the release page identifies the installer checkout. [Installation guide](../INSTALL.md) · [Component notices](../LICENSING.md)
