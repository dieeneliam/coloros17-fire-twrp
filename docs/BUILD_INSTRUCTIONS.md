# Build Instructions — ColorOS 17 (Reno 14) Universal Port for Redmi 12 4G (`fire`)

## 1. Host Prerequisites (Ubuntu 24.04 / Debian)
```bash
sudo apt-get update && sudo apt-get install -y \
  git python3 python3-pip curl wget clang lld make \
  erofs-utils android-sdk-libsparse-utils mkbootimg \
  lz4 zstd brotli zip unzip p7zip-full xmlstarlet device-tree-compiler binutils

pip install httpx cryptography
```
Optional for `super.img` assembly: install `lpmake` / `lpunpack` (from AOSP `otatools.zip`) and `payload-dumper-go` to extract `payload.bin`.

## 2. Fetch Official Firmware Locally (No Proprietary Redistribution)
```bash
cd /home/antigravity/coloros17-fire

# Inspect verified official Xiaomi fire HyperOS 2.0 (GKI 6.6) & OPPO Reno 14 ColorOS 17 profiles
python3 tools/fetch_firmware.py list

# 1) Download stock Redmi 12 4G HyperOS 2.0 (Android 15 + GKI 6.6.58)
python3 tools/fetch_firmware.py download-fire --variant eea_fastboot --out-dir ./downloads/fire

# 2) Query & download official OPPO Reno 14 ColorOS 17 (Android 17) donor OTA
python3 tools/fetch_firmware.py query-donor --profile reno14_cn
python3 tools/fetch_firmware.py download-donor --profile reno14_cn --out-dir ./downloads/reno14
```
> **Note on Reno 14 Global (`CPH2737`) vs China (`PLA110`):** As of Dec 28, 2026, `PLA110_17.0.1.200(CN01)` and `PKZ110_17.0.1.200(CN01)` (Android 17, Dec 2026 security patch) are live directly on OPPO's official OTA servers. When `CPH2737` Global `EX01` ColorOS 17 promotes to public manual/taste endpoints (or if you supply a local `CPH2737` ColorOS 17 OTA ZIP), use `--profile reno14_in` or point `--donor-system-root` directly to the extracted Global `EX01` tree.

## 3. Extract Partitions (One Command via `tools/extract_ota.py`)
```bash
# Extract fire HyperOS 2.0 vendor/boot/dtbo/vbmeta images (discarding MIUI system)
python3 tools/extract_ota.py \
  --fire-archive ./downloads/fire/fire_*.zip \
  --fire-out ./work/fire_vendor \
  --donor-archive ./downloads/reno14/*.zip \
  --donor-out ./work/reno14_donor
```
This automatically invokes `payload-dumper-go` (or fastboot `.tgz` unpacker + `lpunpack`), populates `./work/fire_vendor/` with `vendor.img`, `vendor_dlkm.img`, `system_dlkm.img`, `odm_dlkm.img`, `boot.img`, `vendor_boot.img` (all 4 LCM drivers `0a/0b/0c/0d`), `dtbo.img`, `vbmeta*.img`, and `vendor_identity.prop`, and extracts only Reno 14's hardware-independent ColorOS 17 partitions (`system`, `system_ext`, `product`, `my_*`) into `./work/reno14_donor/` (**never mixing Dimensity 8350 vendor/boot/odm binaries into `fire`**).

## 4. Build the Universal TWRP-Flashable ZIP
```bash
python3 tools/build_coloros17_fire.py \
  --donor-system-root ./work/reno14_donor \
  --fire-vendor-dir ./work/fire_vendor \
  --work-dir ./work_build \
  --out-dir ./out_release \
  --tag v1.0-reno14-cos17-fire
```
Outputs in `./out_release/`:
- `system_a.img` — Consolidated ColorOS 17 EROFS (LZ4HC level 9), verified via `dump.erofs` & `fsck.erofs`
- `super.img` — Virtual A/B sparse dynamic partition image assembled via AOSP 15 `lpmake --sparse` and verified via `simg2img` + `lpdumps`
- `ColorOS17-Reno14-fire-universal-TWRP-v1.0-reno14-cos17-fire.zip` — **TWRP / OrangeFox flashable ZIP** bundling `images/super.img` (`ZIP_STORED`), SHA-256 verified `boot`/`vendor_boot`/`dtbo`/`vbmeta*`, `META-INF/com/android/metadata`, and the zero-`/tmp`-OOM `update-binary` with live display (`0a/0b/0c/0d`), RAM (`4/6/8 GB`), and NFC auto-patcher
- `build_manifest.json` — Full SHA-256 manifest & dynamic `super` capacity report

## 5. Run Automated Offline Verification Tests
```bash
python3 tests/verify_all.py
```
