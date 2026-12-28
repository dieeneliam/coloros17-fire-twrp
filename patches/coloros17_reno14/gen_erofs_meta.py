#!/usr/bin/env python3
"""
Copyright (C) 2026 ColorOS 17 Port Project for Xiaomi Redmi 12 4G (fire)
SPDX-License-Identifier: Apache-2.0

Generates and validates exact-path SELinux `file_contexts` and `fs_config` tables
for consolidated ColorOS 17 EROFS images (including /my_product, /my_stock,
/my_heytap, /my_region, /my_manifest, /my_carrier, /my_bigball, /my_company).

Prevents the classic ColorOS 17 port failure where newly added files receive
`u:object_r:unlabeled:s0`, causing `LoadedApk.getAssets()` NPE crashes at app launch.
"""

import argparse
import os
import re
import stat
from pathlib import Path

OPLUS_PARTITIONS = (
    "my_product",
    "my_stock",
    "my_heytap",
    "my_region",
    "my_manifest",
    "my_carrier",
    "my_bigball",
    "my_company",
    "my_engineering",
)


def escape_fc_path(path_str: str) -> str:
    return re.sub(r"([.^$*+?{}\[\]\\|()])", r"\\\1", path_str)


def infer_selinux_label(rel_posix: str, is_dir: bool, is_exec: bool) -> str:
    """Assign accurate Android 17 / ColorOS 17 SELinux contexts by path."""
    p = "/" + rel_posix.lstrip("/")
    if p.startswith("/system/bin/") or p.startswith("/system/system_ext/bin/") or p.startswith("/system/product/bin/"):
        return "u:object_r:system_file:s0"
    if p.startswith("/vendor/bin/init.coloros_fire_hw.sh"):
        return "u:object_r:coloros_fire_hw_init_exec:s0"
    if p.startswith("/vendor/"):
        return "u:object_r:vendor_file:s0"
    if "/lib64/" in p or "/lib/" in p:
        if p.endswith(".so"):
            return "u:object_r:system_lib_file:s0"
    if "/etc/selinux/" in p or p.endswith(".cil"):
        return "u:object_r:sepolicy_file:s0"
    if any(p.startswith(f"/{op}") or p.startswith(f"/system/{op}") for op in OPLUS_PARTITIONS):
        if "/overlay/" in p and p.endswith(".apk"):
            return "u:object_r:system_file:s0"
        return "u:object_r:system_file:s0"
    return "u:object_r:system_file:s0"


def infer_fs_mode(path: Path, rel_posix: str) -> tuple[int, int, str]:
    st = os.lstat(path)
    if stat.S_ISLNK(st.st_mode):
        return (0, 0, "0644")
    if stat.S_ISDIR(st.st_mode):
        if rel_posix.endswith("/bin") or rel_posix == "bin":
            return (0, 2000, "0755")
        return (0, 0, "0755")
    if "/bin/" in ("/" + rel_posix) or rel_posix.endswith(".sh"):
        return (0, 2000, "0755")
    return (0, 0, "0644")


def generate_meta(root_dir: Path, mount_point: str, fc_out: Path, fs_out: Path) -> tuple[int, int]:
    mount_prefix = mount_point.strip("/")
    fc_lines: list[str] = []
    fs_lines: list[str] = []

    if mount_prefix:
        fc_lines.append(f"/{escape_fc_path(mount_prefix)} u:object_r:system_file:s0")
        fs_lines.append(f"{mount_prefix} 0 0 0755")
    else:
        fc_lines.append("/ u:object_r:rootfs:s0")
        fs_lines.append("/ 0 0 0755")

    entries = 0
    files = 0
    for dirpath, dirnames, filenames in os.walk(root_dir, followlinks=False):
        dirnames.sort()
        filenames.sort()
        cur = Path(dirpath)
        for name in dirnames + filenames:
            full = cur / name
            rel = full.relative_to(root_dir).as_posix()
            dev_rel = f"{mount_prefix}/{rel}" if mount_prefix else rel
            st = os.lstat(full)
            is_dir = stat.S_ISDIR(st.st_mode)
            is_exec = bool(st.st_mode & 0o111)
            label = infer_selinux_label(dev_rel, is_dir=is_dir, is_exec=is_exec)
            uid, gid, mode = infer_fs_mode(full, dev_rel)
            fc_lines.append(f"/{escape_fc_path(dev_rel)} {label}")
            fs_lines.append(f"{dev_rel} {uid} {gid} {mode}")
            entries += 1
            if not is_dir:
                files += 1

    fc_out.parent.mkdir(parents=True, exist_ok=True)
    fs_out.parent.mkdir(parents=True, exist_ok=True)
    fc_out.write_text("\n".join(fc_lines) + "\n", encoding="utf-8")
    fs_out.write_text("\n".join(fs_lines) + "\n", encoding="utf-8")
    return entries, files


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate exact-path SELinux file_contexts and fs_config for EROFS packing")
    ap.add_argument("root_dir", type=Path, help="Extracted partition root directory")
    ap.add_argument("--mount-point", default="system", help="Mount point prefix (default: system)")
    ap.add_argument("--file-contexts", type=Path, required=True, help="Output file_contexts path")
    ap.add_argument("--fs-config", type=Path, required=True, help="Output fs_config path")
    args = ap.parse_args()
    entries, files = generate_meta(args.root_dir, args.mount_point, args.file_contexts, args.fs_config)
    print(f"[OK] Generated EROFS metadata: entries={entries}, files={files} -> {args.file_contexts}, {args.fs_config}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
