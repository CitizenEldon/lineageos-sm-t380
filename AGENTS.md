# Develop LineageOS for the SM-T380

For an installation or rehearsal, follow the [agent installation guide](docs/AGENT-INSTALL.md). At a checkpoint, reply with only the installer’s last NEED HUMAN, STOP or STEP 10 OK line.

Keep LineageOS behavior standard on the SM-T380. Keep device-specific changes in `device/samsung/gta2swifi`, `kernel/samsung/msm8937`, and `vendor/samsung/gta2swifi`. The release also carries changes in Launcher3 and Jelly. The build guide names each fork. Report any further fix that requires a platform change, that is, a change outside the three device-specific directories above and the Launcher3 and Jelly forks. Look for a fix in LineageOS or AOSP first, then in `mithorium-common` and other SM-T380 ports. If none provides a fix, prefer a small open-source shim.

Use the [build guide](docs/dev/BUILD.md) to build, install a development update, and test with `tools/hwcheck.py`. Check the affected feature with a short user task. Keep the development host key and automatic USB debugging out of both public variants.

Write only the BOOT, RECOVERY, SYSTEM, CACHE, USERDATA, HIDDEN, and FOTA partitions. Never write EFS or bootloader partitions.
