# SPDX-License-Identifier: Apache-2.0
import argparse
import errno
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import secrets
import shutil
import subprocess
import sys

if os.name == "nt":
    import ctypes
    import msvcrt
else:
    import fcntl

WINDOWS_COMMAND = "powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File tools/install.ps1"
powershell = False

# GitHub release containing the four pinned assets.
RELEASE_TAG = "24.0-20261127"
BASE = "https://github.com/CitizenEldon/lineageos-sm-t380/releases/download/" + RELEASE_TAG
BUILD = "1795815178"
OWNER_TRIAL_BUILD = "1795795570"
RECOVERY_TITLE = "Version 24.0 (20261127)\nProduct name - gta2swifi"
ZIP = "lineage-24.0-20261127-UNOFFICIAL-gta2swifi.zip"
# Kernel source for the pinned images: 267b841d277ae5d4869cc198aefec2abc630592c
# Remote filename, exact byte count and SHA-256 of each release asset.
ASSETS = {
    "recovery.img": ("recovery.img", 31_029_264, "d550ba8e6e948ec7968c8db67aede30d39af14d7b00994124551ceb3787aa153"),
    "rom.zip": (ZIP, 1_047_707_932, "c548d85b95cb8e347512f70856f78f8f478d4b19077f38a5df4190975c3d6549"),
    "recovery.img.sig": ("recovery.img.sig", 256, "3c0cf3b83603d0b296b820b67471072acb33871a895aa05479b223793f254133"),
    "releasekey.x509.pem": ("releasekey.x509.pem", 1_265, "cc3f579199ec05a9937656832c4a975c5dfbfb55012b606232ec9a188e1d44d9"),
}
# SHA-256 of the DER certificate and the complete XAR stock factory PIT, respectively.
CERT_PIN = "4808858affbd9fb024e7bdeceeffc6fa6af357ac30d77e2e44dd0fa3c6272cfd"
PIT_PIN = "d9b076d2482894de7413192ad05bbc483a4d87de8c02a3781954c8277bdaf38d"
PIT_FACTORY_BYTES = 7148
ROOT = Path(__file__).resolve().parent.parent
SIMULATIONS = ("good", "wrong-device", "bad-checksum", "decline")
sim = None
state = {}

# The human has a separate turn for each physical action.
prompts = {
    "stock": ("STOCK", "Check SM-T380 Wi-Fi, 16 GB and Samsung Android 9 in Settings. Tap Build number seven times under Software information. Enable USB debugging, disconnect all other phones and tablets, connect this tablet and approve this computer."),
    "consent": ("ERASE-SM-T380-TRIP-KNOX", "This erases internal storage and permanently trips the Knox warranty flag. Open your backups on another device. Check your account access and sales region. Keep matching Samsung stock firmware and access to Windows with Odin. Authorize only if you accept both consequences."),
    "accounts": ("READY", "In Samsung Settings remove every Google and Samsung account. Enable OEM unlocking in Developer options. Stop if the switch is missing or blocked."),
    "locks": ("DOWNLOAD", "Leave only this tablet connected on the original USB port. Power off. Hold Volume Down + Home + Power, then press Volume Up at the warning. Confirm Product Name SM-T380 and that custom images are allowed. Stop for FRP LOCK ON, OEM LOCK ON, KG/RMM Prenormal or Locked, or unreadable status. Hold Power + Volume Down to exit on a mismatch."),
    "driver": ("DRIVER", "For a rehearsal, leave Zadig closed. For a real install, open Zadig from zadig.akeo.ie. Choose Options > List All Devices. If the physical device is hidden, clear Options > Ignore Hubs or Composite Parents. Select only the physical Download Mode device with USB ID 04E8:685D and no MI interface number. Stop if the entry is missing or ambiguous. Select WinUSB and Install Driver or Replace Driver. Approve the driver prompt and wait for success. Close Zadig and leave the tablet on its original port in Download Mode. Confirm in your regular owner terminal."),
    "flash-started": ("RETRY", "The Recovery transfer is uncertain. Do not start Samsung Android. If matching LineageOS Recovery already opens, answer RECOVERY after comparing its title. For one retry, re-enter a fresh Download Mode session, verify the model and locks again, then confirm RETRY."),
    "recovery": ("RECOVERY", "Hold Power + Home + Volume Down for about seven seconds. When the screen goes black, keep Power and Home held and switch immediately from Volume Down to Volume Up. Release all three when LineageOS Recovery appears (about ten seconds), then compare the full title. If the Download Mode warning appears, press Volume Up once to enter Download Mode. Nothing is written there during this step. Repeat the whole button sequence. Do not press Volume Down at the warning. It restarts the installed system. If Samsung Android or LineageOS starts, it writes its own Recovery back. Answer SAMSUNG for one retry. The installer checks Download Mode and writes Recovery again."),
    "format": ("FORMATTED", "Confirm the external backup. In matching Recovery use Volume and Power to select Factory reset > Format data/factory reset > Format data. Wait for the successful format message and return to the main menu. Stop on any mount or format error."),
    "format-started": ("FORMATTED", "A format instruction was already shown. Do not repeat it. Confirm only if Recovery displayed successful format for this installation. If its result is unknown, stop and use Install the system in docs/INSTALL.md."),
    "apply": ("SIDELOAD", "On the same tablet select Apply update > Apply from ADB. Confirm when Recovery asks for a package. If it asks Install anyway?, choose No and reply STOP."),
    "sideload-started": ("RETRY", "The transfer was interrupted. Read Recovery first. Answer STATUS-0 only for a completed install with status 0. For a host or cable failure, select Apply from ADB again and confirm RETRY when waiting for a package. If Recovery asks Install anyway?, choose No and reply STOP."),
    "result": ("STATUS-0", "Read Recovery even if host progress stopped near 47%. Confirm only for Install from ADB complete with status 0. If Recovery asks Install anyway?, choose No and reply STOP. Stop on a signature or install error. For a lost host connection with no install result, select Apply from ADB again and answer RETRY when waiting for a package."),
    "setup": ("ABOUT-24", "Select Reboot system now. Allow up to 15 minutes for setup. Complete setup, set a PIN and check Settings > About tablet shows LineageOS 24.0. On repeated restarts or no setup, stop and follow the Repeated restarts or no setup screen row in docs/INSTALL.md."),
}

class Stop(Exception):
    pass

def stop(reason):
    raise Stop(reason)

def state_digest(record):
    return hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()

def save(phase):
    state["phase"] = phase
    tmp = folder / "state.tmp"
    with tmp.open("w") as stream:
        json.dump({"state": state, "digest": state_digest(state)}, stream)
        stream.flush()
        os.fsync(stream.fileno())
    if os.name == "nt":
        # Flush the rename before displaying a format instruction or starting a write.
        if not ctypes.windll.kernel32.MoveFileExW(str(tmp), str(folder / "state.json"), 0x1 | 0x8):
            raise ctypes.WinError()
        return
    tmp.replace(folder / "state.json")
    fd = os.open(folder, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)

def halt(reason):
    state["reason"] = reason
    save("stopped")
    stop(reason)

def step(n, message):
    print("STEP {} OK: {}{}".format(n, "Simulation. " if sim else "", message), flush=True)

def executable(name):
    if os.name == "nt":
        # CreateProcess searches the working directory before PATH for a bare name.
        # Only run installed .exe files, never a same-named file in the checkout.
        for entry in os.get_exec_path():
            directory = Path(entry.strip('"'))
            if directory.is_absolute() and directory.resolve() != ROOT:
                candidate = directory / (name + ".exe")
                if candidate.is_file():
                    return str(candidate)
    else:
        path = shutil.which(name)
        if path:
            return path
    stop("Missing " + name + ". Ask the owner to install the prerequisite in docs/AGENT-INSTALL.md.")

def run(args, error, data=None, timeout=None):
    if not os.path.isabs(args[0]):
        args = [executable(args[0]), *args[1:]]
    try:
        result = subprocess.run(args, input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    except subprocess.TimeoutExpired:
        stop(error + " The command timed out.")
    if result.returncode:
        stop(error + " " + diagnostic(result))
    return result.stdout

def diagnostic(result):
    for stream in (result.stderr, result.stdout):
        for line in reversed((stream or b"").decode(errors="replace").splitlines()):
            if line.strip():
                return "Exit {}. {}".format(result.returncode, ascii(line.strip()[:240]))
    return "Exit {}. No diagnostic.".format(result.returncode)

def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()

def cert_der(path):
    return run(["openssl", "x509", "-in", str(path), "-outform", "DER"],
               "Invalid release certificate. Stop and contact the project.")

def fixtures():
    # Generate a miniature signed release once. All device I/O is simulated.
    source = folder / "fixtures"
    source.mkdir(exist_ok=True)
    key = source / "simulation.key"
    cert = source / "releasekey.x509.pem"
    if not (source / "pins.json").exists():
        (source / "rom.zip").write_bytes(b"simulation system package")
        img = source / "recovery.img"
        img.write_bytes(b"simulation recovery")
        run(["openssl", "req", "-new", "-x509", "-newkey", "rsa:2048", "-nodes",
             "-subj", "/CN=Simulation", "-keyout", str(key), "-out", str(cert)],
            "Could not create a simulation certificate. Check OpenSSL.")
        run(["openssl", "dgst", "-sha256", "-sign", str(key), "-out",
             str(source / "recovery.img.sig"), str(img)], "Could not sign the fixture. Check OpenSSL.")
        pins = {name: sha(source / name) for name in ASSETS}
        pins["fingerprint"] = hashlib.sha256(cert_der(cert)).hexdigest()
        (source / "pins.tmp").write_text(json.dumps(pins))
        (source / "pins.tmp").replace(source / "pins.json")
    return json.loads((source / "pins.json").read_text())

def verify():
    pins = fixtures() if sim else {n: pin for n, (_, _, pin) in ASSETS.items()}
    for name, (remote, size, _) in ASSETS.items():
        path = folder / name
        cached = path.exists()
        candidate = path if cached else folder / (name + ".part")
        if not cached:
            if sim:
                shutil.copyfile(folder / "fixtures" / name, candidate)
                if sim == "bad-checksum" and name == "rom.zip":
                    candidate.write_bytes(b"damaged simulation download")
            else:
                print("Downloading {} ({} bytes).".format(remote, size), flush=True)
                run(["curl", "--connect-timeout", "30", "--retry", "3", "-C", "-", "--fail", "--silent", "--show-error", "--location",
                     "--proto", "=https", "--proto-redir", "=https", "--output", str(candidate),
                     BASE + "/" + remote], "Release download failed. Check the connection and release page.")
        if not sim and candidate.stat().st_size != size:
            halt("Size mismatch for " + name + ". Discard the download and contact the project.")
        if sha(candidate) != pins[name]:
            label = "cached " + name if cached else name
            halt("SHA-256 mismatch for " + label + ". Discard the download and contact the project.")
        if not cached:
            candidate.replace(path)
    cert = folder / "releasekey.x509.pem"
    if hashlib.sha256(cert_der(cert)).hexdigest() != (pins["fingerprint"] if sim else CERT_PIN):
        halt("Certificate fingerprint mismatch. Contact the project.")
    pub = folder / "recovery.pub"
    pub.write_bytes(run(["openssl", "x509", "-in", str(cert), "-pubkey", "-noout"],
                        "Cannot read the release key. Contact the project."))
    run(["openssl", "dgst", "-sha256", "-verify", str(pub), "-signature",
         str(folder / "recovery.img.sig"), str(folder / "recovery.img")],
        "Recovery signature verification failed. Contact the project.")

def usb_serial(mode):
    if sim:
        return "simulation-tablet"
    devices = run(["adb", "devices"], "Cannot list tablets. Check Platform-Tools.").decode().splitlines()
    rows = [line.split() for line in devices if line.strip() and line != "List of devices attached"]
    if len(rows) != 1 or len(rows[0]) != 2 or rows[0][1] != mode:
        if mode == "sideload" and os.name == "nt":
            stop("Stay in Recovery, select Apply update > Apply from ADB, and connect only the original tablet on its original port. "
                 "Run adb devices in PowerShell. If the list is empty, use Device Manager to bind the Google USB Driver "
                 "to the Recovery adb interface (18D1:D001). See Windows agent setup in docs/INSTALL.md. "
                 "Continue at the saved checkpoint only when the original serial appears once with status sideload.")
        stop("Connect only the same tablet by USB in " + mode + " mode. Check the cable and the tablet screen.")
    serial = rows[0][0]
    if run(["adb", "-d", "get-serialno"], "Cannot select one USB tablet. Check the cable.").decode().strip() != serial:
        stop("Cannot identify one local USB tablet. Disconnect other devices.")
    return serial

def identify():
    serial = usb_serial("device")
    checks = [
        ("ro.product.model", "SM-T380"), ("ro.boot.revision", "5"),
        ("ro.bootloader", "T380DXS4CUD3"),
    ]
    lab = state.get("from_current_lab", False)
    if lab:
        checks.extend([("ro.build.flavor", "lineage_gta2swifi_lab-userdebug"),
                       ("ro.build.version.incremental", OWNER_TRIAL_BUILD)])
    else:
        checks.append(("ro.build.version.release", "9"))
    for prop, expected in checks:
        if sim:
            value = "SM-T385" if sim == "wrong-device" and prop == "ro.product.model" else expected
        else:
            raw = run(["adb", "-s", serial, "shell", "getprop", prop], "Could not read tablet identity. Check USB authorization.")
            value = raw.decode().strip()
        if value != expected:
            display = ascii(value)[:100]
            halt("{} reported {}, expected {}. Check the required starting software and the SM-T380 rev05 identity. See docs/INSTALL.md.".format(prop, display, expected))
    if not sim:
        device = usb_device(0x18d1 if lab else 0x04e8)
        if not matches_serial(device, serial):
            stop("USB serial and Android identity differ. Check the cable and original USB port.")
        if "port" in state and device["port"] != state["port"]:
            stop("The USB port changed. Reconnect the original tablet on its original port.")
        state["port"] = device["port"]
        battery = run(["adb", "-s", serial, "shell", "dumpsys", "battery"], "Cannot read battery level.").decode()
        level = re.search(r"(?m)^\s*level: (\d+)\s*$", battery)
        scale = re.search(r"(?m)^\s*scale: (\d+)\s*$", battery)
        if not (level and scale and int(scale[1]) == 100 and 50 <= int(level[1]) <= 100):
            stop("Charge the tablet to at least 50 percent and verify the battery reading.")
        # The 16 GB model has an 11,358,154,752-byte data partition. Allow for
        # filesystem overhead when reading its mounted capacity as the shell user.
        capacity = run(["adb", "-s", serial, "shell", "stat", "-f", "-c", "%b:%S", "/data"],
                       "Cannot read the mounted data filesystem size.").strip()
        counts = re.fullmatch(rb"([0-9]+):([0-9]+)", capacity)
        if not counts:
            stop("Cannot interpret the mounted data filesystem size.")
        if not 9 * 1024**3 <= int(counts[1]) * int(counts[2]) <= 11 * 1024**3:
            halt("Data filesystem size is outside the expected range for the 16 GB SM-T380.")
    return serial

def matches_serial(device, serial):
    # Windows PnP instance IDs are case-insensitive. Keep adb-to-adb checks exact.
    if os.name == "nt":
        return device["serial"].isascii() and serial.isascii() and device["serial"].upper() == serial.upper()
    return device["serial"] == serial

def usb_device(vendor_id):
    # In Download Mode inspect every Samsung device Heimdall might choose.
    devices = []
    if os.name == "nt":
        shell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
        raw = run([str(shell), "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "RemoteSigned",
                   "-File", str(ROOT / "tools/windows-usb.ps1"),
                   format(vendor_id, "04X")], "Cannot enumerate local USB devices.", timeout=30)
        devices = json.loads(raw.decode("utf-8"))
    elif sys.platform == "darwin":
        raw = run(["ioreg", "-a", "-p", "IOUSB", "-l"], "Cannot enumerate local USB devices.")
        nodes = list(plistlib.loads(raw))
        while nodes:
            node = nodes.pop()
            nodes.extend(node.get("IORegistryEntryChildren", []))
            if node.get("idVendor") == vendor_id:
                if not node.get("locationID"):
                    stop("Cannot identify the physical USB port.")
                devices.append(dict(product=node["idProduct"], port=str(node["locationID"]),
                                    serial=node.get("USB Serial Number", "")))
    else:
        for path in Path("/sys/bus/usb/devices").iterdir():
            if not (path / "idVendor").exists() or (path / "idVendor").read_text().strip() != format(vendor_id, "04x"):
                continue
            serial = path / "serial"
            devices.append(dict(product=int((path / "idProduct").read_text().strip(), 16),
                                port=path.name, serial=serial.read_text().strip() if serial.exists() else ""))
    if len(devices) != 1:
        stop("Exactly one local USB device with vendor ID {:04x} is required. Found {}.".format(vendor_id, len(devices)))
    return devices[0]

def download_target():
    device = usb_device(0x04e8)
    if (device["product"] != 0x685d or device["port"] != state["port"]
            or (device["serial"] != "" and not matches_serial(device, state["serial"]))):
        stop("Download Mode USB product, port or serial differs from the checked tablet. See docs/INSTALL.md.")
    return device

def check_pit(pit):
    target = download_target()
    if os.name == "nt" and (target.get("driver") or "").lower() != "winusb":
        stop("Download Mode needs the WinUSB driver. Read the saved checkpoint.")
    if pit.exists():
        pit.unlink()
    run(["heimdall", "download-pit", "--output", str(pit), "--no-reboot"],
        "Cannot read the PIT. No partition write was requested. Check USB permissions and re-enter fresh Download Mode.")
    # Heimdall can round the download up to a USB transfer boundary.
    with pit.open("rb") as stream:
        factory = stream.read(PIT_FACTORY_BYTES)
        valid = hashlib.sha256(factory).hexdigest() == PIT_PIN and all(
            not any(block) for block in iter(lambda: stream.read(65536), b""))
    if not valid:
        halt("The partition table differs from the approved rev05 CUD3 table. No partition write was requested.")
    table = run(["heimdall", "print-pit", "--file", str(pit)], "Cannot inspect the partition table.").decode().replace("\r\n", "\n")
    sizes = {}
    for entry in re.split(r"(?m)^--- Entry #\d+ ---\s*$", table)[1:]:
        name = re.search(r"(?m)^Partition Name: ([^\r\n]+)$", entry)
        count = re.search(r"(?m)^Partition Block Count: (\d+)$", entry)
        if name and name[1] in ("RECOVERY", "HIDDEN", "DATA", "USERDATA"):
            key = "DATA" if name[1] == "USERDATA" else name[1]
            if not count or key in sizes:
                halt("Ambiguous partition table. No write was requested.")
            sizes[key] = int(count[1]) * 512
    # USERDATA occupies the remaining space. identify() checks mounted capacity.
    if sizes != {"RECOVERY": 33554432, "HIDDEN": 83886080, "DATA": 0}:
        halt("Recovery, HIDDEN or data partition size differs. No write was requested.")
    if not 0 < (folder / "recovery.img").stat().st_size <= sizes["RECOVERY"]:
        halt("Recovery image does not fit the checked partition.")
    download_target()

def flash():
    verify()
    pit = folder / "checked.pit"
    if not sim:
        check_pit(pit)
    save("flash-started")
    if not sim:
        # Without --repartition, Heimdall compares this PIT to the live PIT again.
        receipt = run(["heimdall", "flash", "--resume", "--no-reboot", "--pit", str(pit),
                       "--RECOVERY", str(folder / "recovery.img")],
                      "Recovery write uncertain. Leave the screen visible. Read the saved checkpoint.")
        if b"RECOVERY upload successful" not in receipt.splitlines():
            stop("Heimdall returned without a Recovery upload receipt. Treat the write as uncertain.")
    save("recovery")
    step(5, "Recovery transfer finished with automatic reboot off.")

def sideload():
    verify()
    serial = usb_serial("sideload")
    if serial != state["serial"]:
        stop("Original serial {} and Recovery serial {} differ. Stay in Recovery. See Install the system in docs/INSTALL.md.".format(
            ascii(state["serial"]), ascii(serial)))
    if not sim:
        device = usb_device(0x18d1)
        if device["port"] != state["port"] or not matches_serial(device, serial):
            stop("Recovery USB port or serial differs from the original local tablet. Stay in Recovery.")
    save("sideload-started")
    if not sim:
        result = subprocess.run([executable("adb"), "-s", serial, "sideload", str(folder / "rom.zip")],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print("ADB sideload returned. " + diagnostic(result), flush=True)
    save("result")
    step(8, "Sideload command returned. Read the result on the tablet.")

def screen_message(phase):
    msg = prompts[phase][1]
    if phase == "accounts" and state.get("from_current_lab"):
        msg = ("Remove any accounts in LineageOS Settings. Confirm that the bootloader is already unlocked. "
               "Stop if you cannot confirm it. The next checkpoint checks the Download Mode lock status.")
    if phase in ("recovery", "flash-started"):
        msg += " Expected title: " + ("Version 24.0 (simulation)." if sim else "\n" + RECOVERY_TITLE)
    return msg

def ask():
    phase = state["phase"]
    if phase == "stopped":
        stop(state["reason"])
    if phase == "done":
        step(10, "Person confirmed LineageOS 24.0 in Settings > About tablet. " +
             ("Rehearsal complete. No tablet was used." if sim else "Installation complete."))
    elif sim and phase == "new":
        print("STATUS: Simulation initialization pending. Start the same rehearsal again.")
    else:
        mode = "Simulation only. Leave all hardware alone." if sim else "REAL INSTALL: this changes your tablet."
        print("NEED HUMAN: {} Checkpoint {}. In your own terminal in this checkout, "
              "run `{} --human` and tell me when it finishes.".format(
                  mode, phase, WINDOWS_COMMAND if powershell else "bash tools/install.sh"))

def advance(phase, reply):
    if reply == "STOP":
        halt("Person declined or reported an unsafe screen. End this installation. See docs/INSTALL.md.")
    if phase in ("flash-started", "recovery") and reply in ("RETRY", "SAMSUNG"):
        if (phase, reply) not in (("flash-started", "RETRY"), ("recovery", "SAMSUNG")):
            return
        if state.get("flash_retry"):
            stop("Recovery retry already used. See the Heimdall and Samsung Recovery rows in docs/INSTALL.md.")
        state["flash_retry"] = True
        save("locks")
        return
    if phase == "flash-started" and reply == "RECOVERY":
        phase = "recovery"
    if phase in ("sideload-started", "result") and reply == "RETRY":
        if state.get("sideload_retry"):
            stop("Sideload retry already used. Stay in Recovery and see Install the system in docs/INSTALL.md.")
        state["sideload_retry"] = True
        save("apply")
        return
    if phase == "sideload-started" and reply == "STATUS-0":
        phase = "result"
    if reply != prompts[phase][0]:
        return  # An unrecognized answer leaves the question pending.
    if phase == "stock":
        state["serial"] = identify()
        save("consent")
        step(2, "Identified one supported stock tablet.")
    elif phase == "consent":
        if identify() != state["serial"]:
            halt("Tablet changed before consent. End this installation.")
        state["consented"] = True
        save("accounts")
        step(3, "Person authorized the erase and permanent Knox flag.")
    elif phase == "accounts":
        save("locks")
    elif phase == "locks":
        step(4, "Person confirmed the Download Mode product and locks.")
        if powershell and (sim or (download_target().get("driver") or "").lower() != "winusb"):
            save("driver")
        else:
            flash()
    elif phase == "driver":
        flash()
    elif phase == "recovery":
        save("format")
        step(6, "Person confirmed matching LineageOS Recovery.")
    elif phase in ("format", "format-started"):
        save("apply")
        step(7, "Person confirmed successful format.")
    elif phase == "apply":
        sideload()
    elif phase == "result":
        save("setup")
        step(9, "Person confirmed Recovery status 0.")
    elif phase == "setup":
        save("done")

def release_check():
    pins = [pin for _, _, pin in ASSETS.values()] + [PIT_PIN, CERT_PIN]
    if (not BASE.startswith("https://") or not BUILD.isdigit() or not ZIP.endswith(".zip")
            or any(size <= 0 for _, size, _ in ASSETS.values()) or not RECOVERY_TITLE.strip()
            or not all(re.fullmatch("[0-9a-f]{64}", pin) for pin in pins)):
        stop("Incomplete release information. Wait for the approved installer.")

def check_checkout(commit):
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        stop("Obtain the full approved commit from the GitHub release page.")
    head = run(["git", "rev-parse", "HEAD"], "Cannot verify the release checkout.").decode().strip()
    if head != commit:
        stop("Checkout differs from the approved commit.")
    for path in ("tools/install.sh", "tools/install.ps1", "tools/windows-usb.ps1", "tools/agent_installer.py", "docs/AGENT-INSTALL.md"):
        if (ROOT / path).read_bytes() != run(["git", "show", commit + ":" + path], "Cannot verify the installer source."):
            stop("Local installer or guide differs from the approved commit.")

def owner_console():
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        return False
    if os.name == "nt":
        # On Windows even NUL can pass isatty(). Require console handles.
        mode = ctypes.c_ulong()
        for stream in (sys.stdin, sys.stdout):
            handle = ctypes.c_void_p(msvcrt.get_osfhandle(stream.fileno()))
            if not ctypes.windll.kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                return False
    return True

def human_reply(phase, reset=False):
    if not owner_console():
        stop("This checkpoint requires the owner's interactive terminal.")
    output, input_device = ("CONOUT$", "CONIN$") if os.name == "nt" else ("/dev/tty", "/dev/tty")
    with open(output, "w") as tty, open(input_device, "r") as keyboard:
        token = "RESET" if reset else ("VERIFY" if phase == "new" else prompts[phase][0])
        msg = ("Archive this stopped or finished session. Start again only from supported Samsung stock."
               if reset else ("Compare the release certificate SHA-256 with the value on the GitHub release page: " + CERT_PIN
                              if phase == "new" else screen_message(phase)))
        if phase == "driver" and not sim:
            # The driver may already have changed if the previous prompt was interrupted.
            if (download_target().get("driver") or "").lower() == "winusb":
                msg = "The checked Download Mode device already uses WinUSB. Leave Zadig closed. Keep the same tablet connected and confirm to continue."
        challenge = secrets.token_hex(3)
        mode = "Simulation only. Leave all hardware alone." if sim else "REAL INSTALL: this changes your tablet."
        tty.write(mode + " " + msg + "\n"
                  + "To confirm, type " + token + " " + challenge + ". For another listed answer, type that answer and the same code. To decline, type STOP.\n")
        tty.flush()
        answer = keyboard.readline().strip()
        if answer == "STOP":
            return answer
        if not answer.endswith(" " + challenge):
            stop("Confirmation did not match. Read the saved checkpoint.")
        return answer[:-(len(challenge) + 1)]

def lock(path, status=False):
    handle = path.open("a+b")
    try:
        if os.name == "nt":
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            kind = fcntl.LOCK_SH if status else fcntl.LOCK_EX
            fcntl.flock(handle, kind | fcntl.LOCK_NB)
    except OSError as exc:
        handle.close()
        if exc.errno not in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
            raise
        if status:
            return None
        stop("Another installer is active. Wait for its result.")
    return handle

def install():
    global sim, folder, state, powershell
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--from-current-lab", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--powershell", action="store_true", help=argparse.SUPPRESS)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--simulate", choices=SIMULATIONS)
    action.add_argument("--real", metavar="APPROVED_COMMIT")
    action.add_argument("--status", action="store_true")
    action.add_argument("--reply", metavar="SIMULATION_TOKEN")
    action.add_argument("--human", action="store_true")
    action.add_argument("--reset", action="store_true")
    args = parser.parse_args()
    if args.from_current_lab and not (args.real and os.name == "nt" and
                                      os.environ.get("T380_OWNER_INSTALL") == OWNER_TRIAL_BUILD):
        stop("The owner trial requires both explicit authorizations on native Windows.")
    powershell = args.powershell or os.name == "nt"
    if Path.cwd() != ROOT:
        stop("Run in the root of the installer checkout.")
    if os.name == "nt":
        if ctypes.windll.shell32.IsUserAnAdmin():
            stop("This terminal is running as Administrator. Close it and open PowerShell without Administrator rights.")
    elif os.geteuid() == 0:
        stop("Run as the tablet owner without sudo.")
    if "T380_SIMULATE" in os.environ:
        stop("Legacy simulation environment detected. Unset T380_SIMULATE and explicitly select --simulate in a fresh checkout.")
    local = ROOT / ".gta2swifi-install"
    if (ROOT / ".gta2swifi-simulation").exists():
        stop("This checkout contains a legacy simulation. Use a fresh checkout.")
    if not local.exists() and not (args.real or args.simulate):
        stop("Select --simulate SCENARIO for rehearsal or --real APPROVED_COMMIT for a published release.")
    if args.real:
        release_check()
        check_checkout(args.real)
    local.mkdir(mode=0o700, exist_ok=True)
    marker = local / "mode"
    # The lock serializes selection in a new checkout. Read-only status can poll a busy installer.
    selecting = bool(args.simulate or args.real)
    mode_lock = lock(local / "mode.lock") if selecting else None
    selected = args.simulate or args.real
    if marker.exists():
        mode = marker.read_text().strip()
        if selecting and mode != selected:
            stop("This checkout belongs to a different installation mode or scenario. Use a fresh checkout.")
    elif selecting:
        if (local / "state.json").exists():
            stop("Saved progress has lost its mode marker. Preserve this checkout and use the manual.")
        tmp = local / "mode.tmp"
        tmp.write_text(selected)
        tmp.replace(marker)
        mode = selected
    else:
        stop("No mode has been selected in this checkout.")
    sim = mode if mode in SIMULATIONS else None
    release = "simulation-" + sim if sim else BUILD + "-" + mode
    if not sim:
        if powershell and os.name != "nt":
            stop("The PowerShell real installer requires native Windows.")
        release_check()
        check_checkout(mode)
        if any(os.environ.get(k) for k in ("ADB_SERVER_SOCKET", "ANDROID_ADB_SERVER_ADDRESS", "ANDROID_ADB_SERVER_PORT")):
            stop("Use the local USB Platform-Tools server with default settings.")
        if args.reply is not None:
            stop("Real checkpoints accept answers only from the owner's terminal.")
    if sim and args.reset:
        stop("Start a different rehearsal in a fresh checkout.")
    folder = local if sim else Path.home() / ".local" / "state" / "gta2swifi-install"
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    active = lock(folder / "lock", status=args.status)
    if active is None:
        print("STATUS: Installer is active. Wait for the foreground command to finish.")
        return
    file = folder / "state.json"
    state = {"phase": "new", "release": release, "checkout": str(ROOT) if not sim else "simulation"}
    if args.from_current_lab:
        if file.exists():
            stop("Select the owner trial only when starting a fresh real session.")
        state["from_current_lab"] = True
    if file.exists():
        saved = json.loads(file.read_text())
        if "digest" not in saved or saved["digest"] != state_digest(saved["state"]):
            stop("Legacy, damaged or edited state. Preserve it and consult the manual.")
        if any(saved["state"].get(k) != state[k] for k in ("release", "checkout")):
            stop("A real session belongs to a different checkout or release. Return to its original checkout.")
        state = saved["state"]
    phase = state["phase"]
    if state.get("from_current_lab"):
        print("OWNER TRIAL: Samsung stock identity check skipped for this session. All later steps are real.", flush=True)
    if phase not in ("new", "stock", "consent", "stopped") and state.get("consented") is not True:
        stop("Missing consent record. Preserve the state and consult the manual.")
    if args.reset:
        if phase not in ("done", "stopped"):
            stop("Finish or explicitly stop this session before reset. Keep the tablet in its current safe mode.")
        if human_reply(phase, reset=True) == "RESET":
            archive = folder / ("archived-" + secrets.token_hex(8))
            archive.mkdir()
            for path in list(folder.iterdir()):
                if path.is_file() and path.name not in ("lock", "state.json"):
                    path.rename(archive / path.name)
            file.rename(archive / file.name)
            print("Session archived. Use the manual to return to verified Samsung stock before a new first install.")
        return
    if args.status or phase in ("done", "stopped") or (sim and args.human and phase == "new"):
        ask()
        return
    for tool in (["openssl"] if sim else ["curl", "openssl", "adb", "heimdall"]):
        executable(tool)
    if not sim and not (args.human or file.exists()):
        save("new")
    if args.human and phase == "format" and owner_console():
        save("format-started")  # Never display an instruction to format twice after interruption.
    reply = human_reply(phase) if args.human else args.reply
    if phase == "new":
        if (sim and args.simulate) or (not sim and reply == "VERIFY"):
            verify()
            step(1, "Release hashes, certificate fingerprint and detached Recovery signature verified.")
            if state.get("from_current_lab"):
                state["serial"] = identify()
                save("consent")
                step(2, "Checked the starting lab build, hardware, USB connection and battery.")
            else:
                save("stock")
        elif reply == "STOP":
            halt("Person declined. End this installation.")
        elif reply is not None:
            stop("Start with release verification.")
    elif reply is not None:
        advance(phase, reply)
    ask()

if __name__ == "__main__":
    os.umask(0o077)
    try:
        install()
    except Stop as exc:
        print("STOP: " + ("Simulation. " if sim else "") + str(exc))
        sys.exit(1)
    except (OSError, ValueError, KeyError, TypeError, KeyboardInterrupt) as exc:
        print("STOP: {} {}. Keep the saved state and check docs/INSTALL.md.".format(type(exc).__name__, ascii(str(exc))[:300]))
        sys.exit(1)
