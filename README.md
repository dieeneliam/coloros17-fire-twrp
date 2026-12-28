# OPPO ColorOS 17 (Reno 14 Base) Universal Port for Xiaomi Redmi 12 4G (`fire`)

Universal device tree, GKI 6.6 kernel configuration, automatic display/RAM/NFC hardware patcher, and automated EROFS porting pipeline for running **full OPPO ColorOS 17 (Android 17)** from **OPPO Reno 14 5G** on **ALL Xiaomi Redmi 12 4G (`fire`)** hardware variants.

## Download (Universal TWRP-Flashable ZIP — Fast Single-Pass Sideload)
- **Full TWRP ZIP (`5.46 GiB`, single file):** [ColorOS17-Reno14-fire-universal-TWRP-v1.0-reno14-PLA110-17.0.1.200-fire.zip (Google Drive)](https://drive.google.com/file/d/1uV8yeibIhenaVeq2eazVxo7p8qkGM9vR/view)
- **Drive Folder (`ZIP` + `SHA256SUMS.txt` + `RELEASE_NOTES.md`):** [ColorOS17-Redmi12-4G-fire-TWRP](https://drive.google.com/drive/folders/1MFYosXGA6h0yPBN0l0ED2By4FLBuGIPD)
- **SHA-256:** `4fd8adbb57d1f9c3ce498e48776f5ecbc395b618a4087986e9c0558c0ae31631`
- **Flash Method:** Flash in **TWRP / OrangeFox Recovery** (or `adb sideload`, NOT Magisk), then **Wipe → Format Data → `yes`**. See [Installation & Recovery Guide](docs/INSTALLATION_AND_RECOVERY.md).

## Verified Architecture Highlights
- **Target Device:** Xiaomi Redmi 12 4G (`fire`, MediaTek Helio G88 `MT6768`, Mali-G52 MC2, 90Hz IPS LCD) — **NOT Redmi 12 5G (`sky`)**.
- **Stock Firmware Breakthrough:** Redmi 12 4G stock **HyperOS 2.0** (`OS2.0.214.0.VMXEUXM` / `OS2.0.210.0.VMXMIXM`, Android 15) ships **GKI Linux 6.6.58 (`android15-6.6`)**, Boot Header v3 (`vendor_boot` 64 MiB), and modern AIDL Radio v3 / IMS v2 / PQ v7 HALs — natively satisfying Android 17's kernel/eBPF/EROFS/`close_range()` requirements without Linux 4.19 hacks.
- **Donor Firmware:** **OPPO Reno 14 5G** (`PLA110_17.0.1.200(CN01)` live on OPPO servers; `CPH2737` Global `EX01` supported when promoted) — preserving full **ColorOS 17 Living Flow Design & Luminous Rendering Engine animations**, Fluid Cloud, Control Center, Lock Screen, Themes/Icons, Widgets, Multitasking, and Game Space.
- **Universal All-Display & All-SKU Support:**
  - Automatically detects **ALL 4 Redmi 12 4G LCD panel revisions (`0a`, `0b`, `0c`, `0d`)** + fallback panels (`nt36672c`, `hx83112b`/`td4320`) at both **flash-time** (`tools/recovery_installer/update-binary`) and **boot-time** (`device/xiaomi/fire/init/init_fire.cpp` + `init.coloros_fire_hw.sh`).
  - Automatically detects **RAM tier (`4 GB / 6 GB / 8 GB`)** to balance Reno 14 animations & Mali-G52 blur without frame drops.
  - Automatically enables **NFC** only on NFC SKUs (`23053RN02Y` / `S98029AA1` / `S98029BA1` / `/dev/pn557`).

## Repository Layout
- `device/xiaomi/fire/` — Complete universal ColorOS 17 device tree, overlays, VINTF matrix, `libinit_fire`, init scripts, thermal HAL, and enforcing-ready SELinux policies.
- `kernel_config/` — Verified HyperOS 2.0 GKI 6.6 boot/partition/module configuration (`fire_gki66_manifest.json`).
- `vendor_config/` — Stock `fire` proprietary dependency manifests (`proprietary-files.txt`, `proprietary-firmware.txt`).
- `patches/coloros17_reno14/` — ColorOS 17 OPlus feature XML, symbol-verified ARM64 `libcsextimpl.so` camera eviction patcher, and EROFS SELinux metadata generator.
- `tools/` — Official firmware fetcher (`fetch_firmware.py`), master porting/EROFS pipeline (`build_coloros17_fire.py`), and universal recovery installer (`recovery_installer/update-binary`).
- `tests/` — Automated offline verification suite (`verify_all.py`).
- `docs/` — [Build Instructions](docs/BUILD_INSTRUCTIONS.md), [Installation & Recovery](docs/INSTALLATION_AND_RECOVERY.md), [Proprietary Dependencies](docs/PROPRIETARY_DEPENDENCIES.md), and [Testing & Known Bugs](docs/TESTING_AND_KNOWN_BUGS.md).
