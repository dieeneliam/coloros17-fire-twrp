# Proprietary Dependencies & Licensing Separation

This repository strictly complies with open-source licensing and **does not redistribute** any proprietary Xiaomi, MediaTek, or OPPO/OPlus binaries, APKs, firmware images, or device-specific calibration dumps.

## 1. Open-Source Components Included in This Repository (Apache-2.0 / GPL-2.0)
- `device/xiaomi/fire/` — Universal Redmi 12 4G (`fire`) device tree, BoardConfig, overlays, VINTF compatibility matrices, SELinux policies, `libinit_fire` (`init_fire.cpp`), and runtime display/SKU auto-detector (`init.coloros_fire_hw.sh`).
- `kernel_config/` — Verified HyperOS 2.0 GKI 6.6 partition/module configuration (`fire_gki66_manifest.json`).
- `patches/coloros17_reno14/` — OPlus feature XMLs, symbol-verified `libcsextimpl.so` ARM64 patcher, and EROFS SELinux metadata generator.
- `tools/` — Official firmware query/downloader (`fetch_firmware.py`), master build pipeline (`build_coloros17_fire.py`), and universal recovery installer (`update-binary`).

## 2. User-Supplied Proprietary Inputs (Fetched Locally via `tools/fetch_firmware.py`)
1. **Xiaomi Redmi 12 4G (`fire`) Stock HyperOS 2.0 (Android 15, GKI 6.6):**
   - Provides all MediaTek MT6768 proprietary HALs and blobs listed in `vendor_config/proprietary-files.txt` & `vendor_config/proprietary-firmware.txt` (Mali-G52 EGL/GLES/Vulkan, MTK RIL/IMS/VoLTE, Camera HAL3/ISP4, Audio, Beanpod TEE, WMT Wi-Fi/BT, Goodix/FPC fingerprint HAL, NXP PN557 NFC HAL, virtual sensor hub, GKI 6.6 kernel + all 4 LCM `.ko` panel drivers).
2. **OPPO Reno 14 5G (`PLA110` / `CPH2737`) Official ColorOS 17 (Android 17) OTA:**
   - Provides proprietary ColorOS 17 `system`, `system_ext`, `product`, and OPlus `my_*` partitions (`SystemUI`, ColorOS Launcher, Control Center, Living Flow / Luminous Rendering Engine, Themes/Wallpapers, Settings, Gallery, File Manager, Clock, Weather, Widgets, Game Space).

## 3. Privacy & Security Guarantee
- Build scripts never embed IMEIs, serial numbers, MAC addresses, Google accounts, or NV calibration partitions (`nvram`/`nvdata`/`persist`) in logs or output archives.
- Official firmware queries use zeroed placeholder device IDs (`000000000000000`).
