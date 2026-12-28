#!/usr/bin/env python3
"""
Copyright (C) 2026 ColorOS 17 Port Project for Xiaomi Redmi 12 4G (fire)
SPDX-License-Identifier: Apache-2.0

One-command OTA/Fastboot Extractor + Rootless EROFS Unpacker for:
  1. Stock Redmi 12 4G (fire) HyperOS 2.0 recovery ZIP (`payload.bin`) or fastboot `.tgz`
     -> extracts `vendor.img`, `vendor_dlkm.img`, `system_dlkm.img`, `odm_dlkm.img`,
        `boot.img`, `init_boot.img` (if present), `vendor_boot.img`, `dtbo.img`,
        `vbmeta*.img`, and generates `vendor_identity.prop`.
  2. Official OPPO Reno 14 ColorOS 17 OTA ZIP (`payload.bin`)
     -> extracts ONLY system-side partitions (`system`, `system_ext`, `product`, `my_product`,
        `my_stock`, `my_heytap`, `my_region`, `my_manifest`, `my_carrier`, `my_bigball`, `my_company`),
        strictly discards Reno 14's Dimensity 8350 `vendor`/`odm`/`boot` images,
        and unpacks EROFS/ext4 images rootlessly via `fsck.erofs` into ready-to-build trees.
"""

import argparse
import re
import shutil
import subprocess
import tarfile
from pathlib import Path

FIRE_KEEP_PARTS = (
    "vendor",
    "vendor_dlkm",
    "system_dlkm",
    "odm_dlkm",
    "boot",
    "init_boot",
    "vendor_boot",
    "dtbo",
    "vbmeta",
    "vbmeta_system",
    "vbmeta_vendor",
)

RENO14_KEEP_PARTS = (
    "system",
    "system_ext",
    "product",
    "my_product",
    "my_stock",
    "my_heytap",
    "my_region",
    "my_manifest",
    "my_carrier",
    "my_bigball",
    "my_company",
)

OPLUS_MY_PARTS = (
    "my_product",
    "my_stock",
    "my_heytap",
    "my_region",
    "my_manifest",
    "my_carrier",
    "my_bigball",
    "my_company",
)


def find_payload_dumper() -> str:
    for cand in ("payload-dumper-go", "/go/bin/payload-dumper-go", str(Path.home() / "go/bin/payload-dumper-go")):
        found = shutil.which(cand) if "/" not in cand else (cand if Path(cand).exists() else None)
        if found:
            return found
    raise RuntimeError("payload-dumper-go not found. Install via: go install github.com/ssut/payload-dumper-go@latest")


def list_payload_partitions(ota_zip: Path) -> set[str]:
    dumper = find_payload_dumper()
    out = subprocess.check_output([dumper, "-l", str(ota_zip)], text=True, stderr=subprocess.STDOUT)
    found: set[str] = set()
    for line in out.splitlines():
        # Match lines like: "Found partitions:\nsystem (1.2 GB), vendor (600 MB), ..." or "name (size)"
        for m in re.finditer(r"\b([a-z][a-z0-9_]+)\s*\(", line):
            found.add(m.group(1))
    return found


def dump_payload_partitions(ota_zip: Path, out_dir: Path, wanted: tuple[str, ...]) -> list[str]:
    dumper = find_payload_dumper()
    available = list_payload_partitions(ota_zip)
    selected = [p for p in wanted if p in available] if available else list(wanted)
    if not selected:
        raise RuntimeError(f"None of requested partitions {wanted} found in {ota_zip} (available={sorted(available)})")
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [dumper, "-c", "4", "-p", ",".join(selected), "-o", str(out_dir), str(ota_zip)]
    print(f"[EXTRACT] Running: {' '.join(cmd)}")
    subprocess.check_call(cmd)
    return selected


def unpack_erofs_image(img_path: Path, dest_dir: Path) -> None:
    fsck = shutil.which("fsck.erofs")
    if not fsck:
        raise RuntimeError("fsck.erofs not found (install erofs-utils)")
    dest_dir.mkdir(parents=True, exist_ok=True)
    print(f"[UNPACK] {img_path.name} ({img_path.stat().st_size / (1024**2):.1f} MiB) -> {dest_dir}")
    subprocess.check_call([
        fsck,
        f"--extract={dest_dir}",
        "--no-preserve-owner",
        "--overwrite",
        str(img_path),
    ], stdout=subprocess.DEVNULL)


def unpack_reno14_tree(img_dir: Path, tree_dir: Path, delete_imgs: bool = False) -> None:
    """Rootlessly unpack Reno 14 EROFS images into system/, system_ext/, and product/ roots."""
    sys_root = tree_dir / "system_root"
    sysext_root = tree_dir / "system_ext_root"
    prod_root = tree_dir / "product_root"

    for d in (sys_root, sysext_root, prod_root):
        if d.exists():
            shutil.rmtree(d)

    sys_img = img_dir / "system.img"
    if not sys_img.exists():
        raise RuntimeError(f"Missing extracted Reno 14 system.img in {img_dir}")
    unpack_erofs_image(sys_img, sys_root)
    if delete_imgs:
        sys_img.unlink()

    # Unpack my_* into system_root/system/my_* for consolidation into fire's system_a
    for sub in OPLUS_MY_PARTS:
        sub_img = img_dir / f"{sub}.img"
        if sub_img.exists():
            unpack_erofs_image(sub_img, sys_root / "system" / sub)
            if delete_imgs:
                sub_img.unlink()

    # Keep system_ext and product separate so fire's stock fstab.mt6768 mounts them cleanly!
    sysext_img = img_dir / "system_ext.img"
    if sysext_img.exists():
        unpack_erofs_image(sysext_img, sysext_root)
        if delete_imgs:
            sysext_img.unlink()

    prod_img = img_dir / "product.img"
    if prod_img.exists():
        unpack_erofs_image(prod_img, prod_root)
        if delete_imgs:
            prod_img.unlink()

    print(f"[OK] Unpacked Reno 14 ColorOS 17 trees -> {sys_root}, {sysext_root}, {prod_root}")


def extract_fire_fastboot_tgz(tgz_path: Path, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    wanted = {f"{p}.img" for p in FIRE_KEEP_PARTS} | {"super.img"}
    print(f"[EXTRACT] Scanning fastboot archive {tgz_path.name}...")
    with tarfile.open(tgz_path, "r:*") as tf:
        for member in tf.getmembers():
            base = Path(member.name).name
            if base in wanted and member.isfile():
                dest = out_dir / base
                print(f"  -> {base} ({member.size / (1024**2):.1f} MiB)")
                with tf.extractfile(member) as src, dest.open("wb") as dst:
                    shutil.copyfileobj(src, dst, length=1 << 22)


def write_fire_identity_prop(out_dir: Path) -> None:
    prop_path = out_dir / "vendor_identity.prop"
    prop_path.write_text(
        "# Verified Xiaomi Redmi 12 4G (fire / MT6768) hardware identity\n"
        "ro.product.vendor.device=fire\n"
        "ro.product.vendor.manufacturer=Xiaomi\n"
        "ro.product.vendor.brand=Redmi\n",
        encoding="utf-8",
    )
    print(f"[OK] Wrote {prop_path}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Extract fire HyperOS 2.0 vendor/kernel & Reno 14 ColorOS 17 system partitions")
    sub = ap.add_subparsers(dest="cmd", required=True)

    f = sub.add_parser("fire", help="Extract Redmi 12 4G HyperOS 2.0 vendor/boot/dlkm from recovery .zip or fastboot .tgz")
    f.add_argument("archive", type=Path)
    f.add_argument("--out-dir", type=Path, default=Path("./work/fire_vendor"))

    d = sub.add_parser("reno14", help="Extract OPPO Reno 14 ColorOS 17 system & my_* images from OTA .zip")
    d.add_argument("ota_zip", type=Path)
    d.add_argument("--out-dir", type=Path, default=Path("./work/reno14_imgs"))
    d.add_argument("--unpack-tree", type=Path, default=None, help="Also rootlessly unpack EROFS images into directory tree")
    d.add_argument("--delete-imgs-after-unpack", action="store_true", help="Delete intermediate donor .img files after unpacking to save disk space")

    args = ap.parse_args()
    if args.cmd == "fire":
        if args.archive.suffix == ".zip":
            dump_payload_partitions(args.archive, args.out_dir, FIRE_KEEP_PARTS)
        else:
            extract_fire_fastboot_tgz(args.archive, args.out_dir)
        write_fire_identity_prop(args.out_dir)
        return 0

    if args.cmd == "reno14":
        dump_payload_partitions(args.ota_zip, args.out_dir, RENO14_KEEP_PARTS)
        print(f"[OK] Extracted Reno 14 ColorOS 17 system & my_* images to {args.out_dir} (vendor/odm/boot excluded).")
        if args.unpack_tree is not None:
            unpack_reno14_tree(args.out_dir, args.unpack_tree, delete_imgs=args.delete_imgs_after_unpack)
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
