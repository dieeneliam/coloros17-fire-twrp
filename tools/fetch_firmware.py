#!/usr/bin/env python3
"""
Copyright (C) 2026 ColorOS 17 Port Project for Xiaomi Redmi 12 4G (fire)
SPDX-License-Identifier: Apache-2.0

Official Firmware Resolver & Resumable Downloader for:
  1. Target Base: Xiaomi Redmi 12 4G (fire) stock HyperOS 2.0 (Android 15 + GKI 6.6)
  2. Donor Base:  OPPO Reno 14 5G (PLA110 CN / CPH2737 Global) & Reno 14 Pro (PKZ110)
                  official ColorOS 17 (Android 17) OTA packages queried live from OPPO servers.

Note: Proprietary OEM firmware packages are downloaded directly from official Xiaomi/OPPO
servers by the builder locally and are NEVER committed or redistributed in this repository.
"""

import argparse
import base64
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

# Verified Xiaomi Redmi 12 4G (fire) HyperOS 2.0 GKI 6.6 official releases
FIRE_OFFICIAL_BUILDS = {
    "eea_recovery": {
        "version": "OS2.0.214.0.VMXEUXM",
        "android": "15.0 (GKI 6.6.58)",
        "url": "https://cdnorg.d.miui.com/OS2.0.214.0.VMXEUXM/fire_eea_global-ota_full-OS2.0.214.0.VMXEUXM-user-15.0-87578c62fd.zip",
        "md5": "87578c62fdb5debf2be62f8ba0e3e2ea",
        "filename": "fire_eea_global-ota_full-OS2.0.214.0.VMXEUXM-user-15.0-87578c62fd.zip",
    },
    "eea_fastboot": {
        "version": "OS2.0.214.0.VMXEUXM",
        "android": "15.0 (GKI 6.6.58)",
        "url": "https://cdnorg.d.miui.com/OS2.0.214.0.VMXEUXM/fire_eea_global_images_OS2.0.214.0.VMXEUXM_20261022.0000.00_15.0_eea_788fd540fe.tgz",
        "md5": "788fd540fe6cdbab41e3e9605644dcd2",
        "filename": "fire_eea_global_images_OS2.0.214.0.VMXEUXM_20261022.0000.00_15.0_eea_788fd540fe.tgz",
    },
    "global_recovery": {
        "version": "OS2.0.210.0.VMXMIXM",
        "android": "15.0 (GKI 6.6.58)",
        "url": "https://cdnorg.d.miui.com/OS2.0.210.0.VMXMIXM/fire_global-ota_full-OS2.0.210.0.VMXMIXM-user-15.0-d93a260097.zip",
        "md5": "d93a26009794c644bf2e501a3041af4c",
        "filename": "fire_global-ota_full-OS2.0.210.0.VMXMIXM-user-15.0-d93a260097.zip",
    },
    "global_fastboot": {
        "version": "OS2.0.210.0.VMXMIXM",
        "android": "15.0 (GKI 6.6.58)",
        "url": "https://cdnorg.d.miui.com/OS2.0.210.0.VMXMIXM/fire_global_images_OS2.0.210.0.VMXMIXM_20260916.0000.00_15.0_global_4b0edfd9d1.tgz",
        "md5": "4b0edfd9d1ef02283788a835241bc67b",
        "filename": "fire_global_images_OS2.0.210.0.VMXMIXM_20260916.0000.00_15.0_global_4b0edfd9d1.tgz",
    },
}

# Verified OPPO Reno 14 / 14 Pro ColorOS 17 (Android 17) OTA query profiles
RENO14_DONOR_PROFILES = {
    "reno14_cn": {
        "name": "OPPO Reno 14 5G (PLA110 CN - Dimensity 8350)",
        "model": "PLA110",
        "server": "CN",
        "nv": "NV97",
        "group_letter": "F",
        "android": 17,
        "req_mode": "taste",
        "verified_version": "PLA110_17.0.1.200(CN01)",
        "verified_ota": "PLA110_11.F.22_2220_202612181354",
        "verified_md5": "01cc9671e2909e43b0c253ade4da8936",
    },
    "reno14pro_cn": {
        "name": "OPPO Reno 14 Pro 5G (PKZ110 CN - Dimensity 8450)",
        "model": "PKZ110",
        "server": "CN",
        "nv": "NV97",
        "group_letter": "F",
        "android": 17,
        "req_mode": "manual",
        "verified_version": "PKZ110_17.0.1.200(CN01)",
        "verified_ota": "PKZ110_11.F.41_2410_202612101634",
        "verified_md5": "b11d52e1e6c7ff9de0804e42bf2fe4ff",
    },
    "reno14_in": {
        "name": "OPPO Reno 14 5G (CPH2737 India EX01 - Dimensity 8350)",
        "model": "CPH2737",
        "server": "IN",
        "nv": "NV1B",
        "group_letter": "F",
        "android": 17,
        "req_mode": "taste",
        "verified_version": "CPH2737_17.0.x(EX01) [staged rollout]",
        "verified_ota": "pending public endpoint promotion",
        "verified_md5": "",
    },
}

OPLUS_DOWNLOAD_HEADERS = {
    "userId": "oplus-ota|16002018",
    "User-Agent": "okhttp/3.12.12",
}


def md5_file(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def download_resumable(url: str, dest: Path, headers: dict[str, str] | None = None, expected_md5: str = "") -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["curl", "-fL", "--http1.1", "-C", "-", "--retry", "5", "--retry-delay", "3", "-o", str(dest)]
    if headers:
        for k, v in headers.items():
            cmd.extend(["-H", f"{k}: {v}"])
    cmd.append(url)
    print(f"[DL] Downloading -> {dest}")
    subprocess.check_call(cmd)
    if expected_md5:
        actual = md5_file(dest)
        if actual.lower() != expected_md5.lower():
            raise RuntimeError(f"MD5 mismatch for {dest}: expected {expected_md5}, got {actual}")
        print(f"[OK] MD5 verified: {actual}")
    return dest


def query_reno14_live(profile_key: str) -> dict:
    """Query OPPO's Component OTA v3 server via oplus_ota if available."""
    prof = RENO14_DONOR_PROFILES[profile_key]
    ref_src = Path(__file__).resolve().parent.parent / "refs" / "oplus-ota" / "src"
    if ref_src.exists() and str(ref_src) not in sys.path:
        sys.path.insert(0, str(ref_src))
    try:
        from oplus_ota.protocol import query as oplus_query
    except ImportError as exc:
        raise RuntimeError(
            "oplus_ota library not installed. Install with `pip install httpx cryptography` "
            "and clone https://github.com/fishing-agents/oplus-ota into refs/oplus-ota."
        ) from exc

    base_ver = f"{prof['model']}{prof['nv']}_11.{prof['group_letter']}.01_0001_100001010000"
    pkg = oplus_query(
        prof["model"],
        base_ver,
        prof["server"],
        nv=prof["nv"],
        android=prof["android"],
        req_mode=prof["req_mode"],
        beta=False,
    )
    return {
        "profile": profile_key,
        "name": prof["name"],
        "version": pkg.version,
        "ota_version": pkg.ota_version,
        "android": pkg.android,
        "size_bytes": pkg.size,
        "size_gib": round(pkg.size / (1024**3), 2),
        "md5": pkg.md5,
        "security_patch": pkg.security_patch,
        "url": pkg.url,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Official firmware resolver & downloader for Redmi 12 4G (fire) + Reno 14 ColorOS 17")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="List verified official fire HyperOS 2.0 & Reno 14 ColorOS 17 profiles")

    q = sub.add_parser("query-donor", help="Query live OPPO OTA servers for Reno 14 ColorOS 17")
    q.add_argument("--profile", choices=list(RENO14_DONOR_PROFILES), default="reno14_cn")
    q.add_argument("--json", action="store_true", help="Output JSON")

    df = sub.add_parser("download-fire", help="Download official Redmi 12 4G HyperOS 2.0 stock ROM")
    df.add_argument("--variant", choices=list(FIRE_OFFICIAL_BUILDS), default="eea_fastboot")
    df.add_argument("--out-dir", type=Path, default=Path("./downloads/fire"))

    dd = sub.add_parser("download-donor", help="Query & download official OPPO Reno 14 ColorOS 17 OTA")
    dd.add_argument("--profile", choices=list(RENO14_DONOR_PROFILES), default="reno14_cn")
    dd.add_argument("--out-dir", type=Path, default=Path("./downloads/reno14"))

    args = ap.parse_args()

    if args.cmd == "list":
        print("=== Target: Xiaomi Redmi 12 4G (fire) — HyperOS 2.0 (Android 15 / GKI 6.6) ===")
        for k, v in FIRE_OFFICIAL_BUILDS.items():
            print(f"  {k:16s} | {v['version']} | {v['android']} | md5={v['md5']}")
        print("\n=== Donor: OPPO Reno 14 Series — ColorOS 17 (Android 17) ===")
        for k, v in RENO14_DONOR_PROFILES.items():
            print(f"  {k:16s} | {v['verified_version']} | {v['name']}")
        return 0

    if args.cmd == "query-donor":
        info = query_reno14_live(args.profile)
        if args.json:
            print(json.dumps(info, indent=2))
        else:
            for k, v in info.items():
                print(f"{k}: {v}")
        return 0

    if args.cmd == "download-fire":
        spec = FIRE_OFFICIAL_BUILDS[args.variant]
        download_resumable(spec["url"], args.out_dir / spec["filename"], expected_md5=spec["md5"])
        return 0

    if args.cmd == "download-donor":
        info = query_reno14_live(args.profile)
        fname = f"{info['ota_version']}_ColorOS17.zip"
        download_resumable(info["url"], args.out_dir / fname, headers=OPLUS_DOWNLOAD_HEADERS, expected_md5=info["md5"])
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
