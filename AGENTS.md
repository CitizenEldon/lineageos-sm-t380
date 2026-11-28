# Develop LineageOS for the SM-T380

For an installation or rehearsal, follow the [agent installation guide](docs/AGENT-INSTALL.md). At a checkpoint, reply with the installer’s last line alone.

Keep LineageOS behavior standard on the SM-T380. Limit Android changes to `device/samsung/gta2swifi`, `kernel/samsung/msm8937`, and `vendor/samsung/gta2swifi`. Report any fix that requires a core change. Look for a fix in LineageOS or AOSP first, then in `mithorium-common` and other SM-T380 ports. If none provides a fix, prefer a small open-source shim.

Use the [developer runbook](docs/dev/RUNBOOK.md) to build, install a development update, and test with `tools/hwcheck.py`. Check the affected feature with a short user task. Keep the development host key and automatic USB debugging out of both public variants.

Write only BOOT, RECOVERY, SYSTEM, CACHE, USERDATA, HIDDEN, and FOTA. Never write EFS or bootloader partitions.
