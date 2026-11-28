#!/usr/bin/env python3
"""Verify the SM-T380 Connectivity optimizer output for the pinned 24.0 sources."""
import argparse
import hashlib
from pathlib import Path
import re
import shutil
import struct
import subprocess
import tempfile
from zipfile import ZipFile

REFERENCE = "d553deb8b6e3238bf0b4da3512fb09a27ff28699ff0b7fde19ede40aa796d369"
DESCRIPTOR = ("(Ljava/lang/String;Landroid/net/DataUsageRequest;"
              "Landroid/net/connectivity/android/net/netstats/IUsageCallback;)Landroid/net/DataUsageRequest;")


def check_service(jar):
    with ZipFile(jar) as archive:
        names = [n for n in archive.namelist() if n.endswith(".dex")]
        if names != ["classes.dex"] or hashlib.sha256(archive.read(names[0])).hexdigest() != REFERENCE:
            raise ValueError("Service DEX differs from the reference compilation")


def extract_system(ota, disk, brotli):
    commands = ota.read("system.transfer.list").decode().splitlines()
    if commands[0] != "4" or ota.getinfo("system.patch.dat").file_size:
        raise ValueError("Expected a full v4 block OTA")
    with tempfile.TemporaryFile(dir=disk.parent) as stream:
        with ota.open("system.new.dat.br") as src:
            shutil.copyfileobj(src, stream, 1024 * 1024)
        stream.seek(0)
        blocks = 0
        with subprocess.Popen([brotli, "-d", "-c"], stdin=stream, stdout=subprocess.PIPE) as dec:
            with disk.open("wb") as image:
                for line in commands[4:]:
                    op, ranges = line.split()
                    count, *values = map(int, ranges.split(","))
                    if op not in ("new", "zero", "erase") or count != len(values) or count % 2:
                        raise ValueError(f"Unexpected transfer command {line}")
                    for start, end in zip(values[::2], values[1::2]):
                        if not 0 <= start < end <= 3674210304 // 4096:
                            raise ValueError("Transfer exceeds SM-T380 SYSTEM")
                        if op != "erase":
                            blocks += end - start
                        if op != "new":
                            continue
                        image.seek(start * 4096)
                        remaining = (end - start) * 4096
                        while remaining:
                            chunk = dec.stdout.read(min(remaining, 1024 * 1024))
                            if not chunk:
                                raise ValueError("Truncated SYSTEM transfer")
                            image.write(chunk)
                            remaining -= len(chunk)
                image.truncate(3674210304)
            if dec.stdout.read(1) or dec.wait() or blocks != int(commands[1]):
                raise ValueError("SYSTEM transfer count or Brotli exit status is invalid")


def check_package(path, out):
    bins = out / "host/linux-x86/bin"
    with ZipFile(path) as ota, tempfile.TemporaryDirectory(dir=out) as temp:
        tmp = Path(temp)
        meta = dict(line.split("=", 1) for line in ota.read("META-INF/com/android/metadata").decode().splitlines())
        script = ota.read("META-INF/com/google/android/updater-script").decode()
        if (meta.get("pre-device") != "gta2swifi" or meta.get("ota-wipe") == "yes" or
                set(re.findall(r"/by-name/([\w-]+)", script)) != {"boot", "system"} or
                any(token in script for token in ("format(", "write_raw_image(")) or
                any('run_program("/tmp/install/bin/backuptool.sh"' not in line or
                    '/by-name/system", "ext4")' not in line
                    for line in script.splitlines() if "run_program(" in line)):
            raise ValueError("Unexpected device, wipe or updater destinations")
        boot = ota.read("boot.img")
        size, = struct.unpack_from("<I", boot, 8)
        page, = struct.unpack_from("<I", boot, 36)
        kernel = out / "target/product/gta2swifi/obj/KERNEL_OBJ/arch/arm64/boot/Image.gz-dtb"
        if boot[:8] != b"ANDROID!" or boot[page:page + size] != kernel.read_bytes():
            raise ValueError("BOOT kernel differs from this build")

        def dump(image, source, destination):
            subprocess.run([bins / "debugfs_static", "-R", f"dump {source} {tmp / destination}", tmp / image],
                           check=True)
            return tmp / destination

        extract_system(ota, tmp / "system.img", bins / "brotli")
        with ZipFile(dump("system.img", "/system/apex/com.android.tethering.capex", "tethering.capex")) as capex:
            capex.extract("original_apex", tmp)
        with ZipFile(tmp / "original_apex") as apex:
            apex.extract("apex_payload.img", tmp)
        for name, cls, abstract in (
            ("framework-connectivity-t", "Landroid/net/INetworkStatsService;", True),
            ("service-connectivity", "Landroid/net/connectivity/com/android/server/net/NetworkStatsService;", False),
        ):
            jar = dump("apex_payload.img", f"/javalib/{name}.jar", name + ".jar")
            listing = subprocess.check_output([bins / "dexdump", jar], text=True, errors="replace", timeout=40)
            section, = [s for s in listing.split("Class descriptor  : ") if s.startswith(f"'{cls}'")]
            pattern = (r"name\s*: 'registerUsageCallback'\s+type\s*: '" + re.escape(DESCRIPTOR)
                       + r"'\s+access\s*: ([^\n]+)\n(?:\s+hiddenapi\s*: [^\n]*\n)?\s+code([^\n]*(?:\n\s+registers\s*: \d+)?)")
            access, code = re.findall(pattern, section)[0]
            if "PUBLIC" not in access or ("ABSTRACT" in access) != abstract or ("registers" in code) == abstract:
                raise ValueError(f"Unexpected method flags or code in {name}")
            if not abstract:
                check_service(jar)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--jar", type=Path)
    mode.add_argument("--ota", type=Path)
    parser.add_argument("--out", type=Path, default=Path("out"), help="Android output tree for this OTA")
    args = parser.parse_args()
    if args.jar:
        check_service(args.jar)
    else:
        check_package(args.ota, args.out.resolve())
    print("Connectivity verification passed")
