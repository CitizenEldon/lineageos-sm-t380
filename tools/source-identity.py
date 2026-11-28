#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Record build inputs and verify published sources against them with a fresh vendor extraction."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

PROJECTS = {
    "device/samsung/gta2swifi": "android_device_samsung_gta2swifi",
    "kernel/samsung/msm8937": "android_kernel_samsung_msm8937",
    "vendor/samsung/gta2swifi": "proprietary_vendor_samsung_gta2swifi",
}
DEVICE, KERNEL, VENDOR = PROJECTS
BRANCH = "refs/heads/lineage-24.0"


def git(repo, *args):
    return subprocess.check_output(["git", "-C", repo, *args])


def revision(repo, ref):
    return git(repo, "rev-parse", "--verify", ref).decode().strip()


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def snapshot(android):
    records = {}
    for path in PROJECTS:
        repo = android / path
        head = revision(repo, "HEAD")
        require(not git(repo, "status", "--porcelain", "--untracked-files=all"),
                f"Build checkout has uncommitted inputs: {path}")
        ignored = set(git(repo, "ls-files", "-oz", "--ignored", "--exclude-standard").split(b"\0")) - {b""}
        # Only the lab product imports this ignored key. Neither public variant does.
        if path == DEVICE:
            ignored.discard(b"lab-adb.pub")
        require(not ignored, f"Ignored files in build checkout {path}: {sorted(ignored)!r}")
        tracked = git(repo, "ls-files", "-vz").split(b"\0")
        require(all(not row or row.startswith(b"H ") for row in tracked),
                f"Build checkout contains hidden index changes: {path}")
        tree = revision(repo, head + "^{tree}")
        records[path] = {"commit": head, "tree": tree}
    return records


def entries(repo, ref):
    result = {}
    for row in git(repo, "ls-tree", "-rz", ref).split(b"\0"):
        if row:
            header, path = row.split(b"\t", 1)
            mode, kind, oid = header.decode().split()
            require(kind == "blob", f"Unsupported entry: {path!r}")
            result[os.fsdecode(path)] = (mode, oid)
    return result


def clone(public, target, commit):
    target.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "clone", "-q", "--no-checkout", "--no-hardlinks", public, target], check=True)
    git(target, "checkout", "-q", "--detach", commit)


def verify_vendor(android, pub, commits, built, dump, scratch):
    dev = scratch / DEVICE
    vendor = scratch / VENDOR
    for path, dest in ((DEVICE, dev), (VENDOR, vendor)):
        clone(pub / (PROJECTS[path] + ".git"), dest, commits[path])

    # extract-utils derives the Android root from its own real path. A symlink
    # here would silently direct extraction back into the live build tree.
    shutil.copytree(android / "tools/extract-utils", scratch / "tools/extract-utils",
                    ignore=shutil.ignore_patterns(".git", "__pycache__"))
    (scratch / "prebuilts").symlink_to(android / "prebuilts", target_is_directory=True)

    recipe = entries(vendor, "HEAD")
    lists = {"components.list", "proprietary-files.txt"}
    lists.update(f"{c}/proprietary-files.txt" for c in (dev / "components.list").read_text().split())
    expected_metadata = lists | {"README.md", "NOTICE", "LICENSE", ".gitignore", "extract-files.sh"}
    require(set(recipe) == expected_metadata | {"licenses/LICENSE.qcom", "licenses/Qualcomm-NOTICE.txt",
                                                "licenses/wireless-regdb-copyright"},
            "Unexpected files or missing extraction instructions in public vendor tree")
    for name in lists:
        require((vendor / name).read_bytes() == (dev / name).read_bytes(),
                f"Public extraction list differs from device: {name}")

    expected = entries(android / VENDOR, built[VENDOR]["commit"])
    require(not set(recipe).intersection(expected), "Publication contains generated vendor inputs")
    subprocess.run([vendor / "extract-files.sh", dump], cwd=scratch, check=True)
    require(not git(vendor, "diff", "--name-only", "HEAD"), "Extraction changed a publication input")
    # Include ignored output and symlinks. No generated path may be missing or extra.
    present = set()
    for parent, dirs, files in os.walk(vendor):
        if Path(parent) == vendor:
            dirs.remove(".git")
        for name in [*files, *(d for d in dirs if (Path(parent) / d).is_symlink())]:
            present.add((Path(parent) / name).relative_to(vendor).as_posix())
    different = (present - set(recipe)) ^ expected.keys()
    require(not different, "Vendor path set differs: " + ", ".join(sorted(different)))
    for path, (mode, oid) in expected.items():
        target = vendor / path
        if target.is_symlink():
            actual_mode, data = "120000", os.fsencode(os.readlink(target))
        else:
            require(target.is_file(), f"Unsupported extracted file type: {path}")
            actual_mode = "100755" if target.stat().st_mode & 0o111 else "100644"
            data = target.read_bytes()
        require(actual_mode == mode and data == git(android / VENDOR, "cat-file", "blob", oid),
                f"Vendor content or executable mode differs: {path}")
    count = sum(p.startswith("proprietary/") for p in expected)
    require(count > 0, "Empty proprietary payload")
    print(f"Vendor matches {built[VENDOR]['tree']}: {count} proprietary files, "
          f"{len(expected) - count} generated build files. All bytes and modes match.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--android", type=Path, default=Path("android"))
    actions = parser.add_subparsers(dest="action", required=True)
    record = actions.add_parser("record")
    record.add_argument("receipt", type=Path)
    record.add_argument("--build", required=True, help="Build number or explicit rehearsal label")
    verify = actions.add_parser("verify")
    verify.add_argument("receipt", type=Path)
    verify.add_argument("publication", type=Path)
    verify.add_argument("dump", type=Path, help="Fresh staged stock and donor files")
    artifact = verify.add_mutually_exclusive_group(required=True)
    artifact.add_argument("--ota", type=Path, help="Final public OTA ZIP from this build")
    artifact.add_argument("--rehearsal", action="store_true", help="Compare sources without a build artifact")
    args = parser.parse_args()
    android = args.android.resolve()
    current = snapshot(android)
    if args.action == "record":
        with args.receipt.open("x") as stream:
            json.dump({"build": args.build, "sources": current}, stream, indent=2)
            stream.write("\n")
        print(f"Recorded clean inputs for {args.build} in {args.receipt}")
        return
    receipt = json.loads(args.receipt.read_text())
    if args.ota:
        with zipfile.ZipFile(args.ota) as ota:
            metadata = dict(line.split("=", 1) for line in
                            ota.read("META-INF/com/android/metadata").decode().splitlines())
        require(metadata.get("pre-device") == "gta2swifi" and
                metadata.get("post-build", "").startswith("samsung/lineage_gta2swifi/gta2swifi:") and
                metadata.get("post-build-incremental") == receipt["build"],
                "Public OTA product or build number differs from this receipt")
    built = receipt["sources"]
    require(current == built, "Build checkout differs from the saved build receipt")
    pub, dump = args.publication.resolve(), args.dump.resolve(strict=True)
    require(dump.is_dir(), "Staged stock and donor directory required")
    commits = {}
    for path, name in PROJECTS.items():
        repo = pub / (name + ".git")
        commits[path] = revision(repo, BRANCH + "^{commit}")
        tree = revision(repo, commits[path] + "^{tree}")
        print(f"{name}: publication {commits[path]}, tree {tree}", flush=True)
        if path != VENDOR:
            require(tree == built[path]["tree"], f"Publication tree differs from build: {path}")
    with tempfile.TemporaryDirectory(prefix="t380-source-identity-") as directory:
        verify_vendor(android, pub, commits, built, dump, Path(directory))
    require(snapshot(android) == built, "Build inputs changed during verification")
    print(f"Source identity passed for {receipt['build']}.")


if __name__ == "__main__":
    main()
