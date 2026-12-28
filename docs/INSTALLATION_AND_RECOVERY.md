# TWRP Installation, Recovery & Rollback Guide — Redmi 12 4G (`fire`)

> [!CAUTION]
> **STRICT DEVICE GUARD:** This TWRP ZIP is ONLY for **Xiaomi Redmi 12 4G (`fire`, MediaTek Helio G88 `MT6768`, models `23053RN02A / Y / L / I`)**. Do **NOT** flash onto Redmi 12 5G (`sky`, Qualcomm SM4450). The TWRP installer automatically aborts if it detects non-`fire` hardware or battery < 15%.

## 1. Mandatory Prerequisites
1. **Unlocked Bootloader** and **Stock HyperOS 2.0 (Android 15, GKI 6.6)** already installed (e.g., `OS2.0.214.0.VMXEUXM` EEA or `OS2.0.210.0.VMXMIXM` Global).
   - *Why?* MIUI 14 / HyperOS 1.0 use legacy Linux 4.19 without `vendor_boot`. HyperOS 2.0 upgrades `fire`'s GPT to **GKI 6.6 + `vendor_boot` (64 MiB)** required by Android 17 / ColorOS 17.
2. **TWRP or OrangeFox Recovery** built for `fire` HyperOS 2.0 (`vendor_boot` <= 64 MiB).
3. **Mandatory Backup:** Back up `nvram`, `nvdata`, `nvcfg`, `persist`, `protect1`, `protect2`, and `proinfo` via `mtkclient` or TWRP before flashing, and keep a stock HyperOS 2.0 fastboot `.tgz` on your PC.
4. **Storage Format:** Because the ColorOS 17 TWRP ZIP is **6.66 GiB** (> 4 GB FAT32 limit), place it on **internal storage** (before Wipe), an **exFAT microSD card**, or an **exFAT USB-OTG drive**.

## Download (Single Ready-to-Flash TWRP ZIP)
- **Full TWRP ZIP (`6.66 GiB`, single file — do NOT extract):** [ColorOS17-Reno14-fire-universal-TWRP-v1.0-reno14-PLA110-17.0.1.200-fire.zip (Google Drive)](https://drive.google.com/file/d/1uV8yeibIhenaVeq2eazVxo7p8qkGM9vR/view)
- **Release Folder:** [ColorOS17-Redmi12-4G-fire-TWRP (Google Drive)](https://drive.google.com/drive/folders/1MFYosXGA6h0yPBN0l0ED2By4FLBuGIPD)
- **Expected SHA-256:** `55fdef40e7415c4c7a3de422a1ca87b5ac75c06f56fdbe9d55385d0fff088d43`

*(Optional SHA-256 verification before flashing)*:
- **Windows (PowerShell):**
  ```powershell
  Get-FileHash .\ColorOS17-Reno14-fire-universal-TWRP-v1.0-reno14-PLA110-17.0.1.200-fire.zip -Algorithm SHA256
  ```
- **Linux / macOS:**
  ```bash
  sha256sum ColorOS17-Reno14-fire-universal-TWRP-v1.0-reno14-PLA110-17.0.1.200-fire.zip
  ```

## 2. Flashing in TWRP / OrangeFox (Do NOT Flash in Magisk)
1. Copy the single `.zip` (`ColorOS17-Reno14-fire-universal-TWRP-v1.0-reno14-PLA110-17.0.1.200-fire.zip`) to internal storage or an **exFAT** microSD / USB-OTG drive. **Do not unzip it.**
2. Boot into **TWRP / OrangeFox**.
3. Tap **Install** -> select `ColorOS17-Reno14-fire-universal-TWRP-v1.0-reno14-PLA110-17.0.1.200-fire.zip` -> **Swipe to confirm Flash**.
4. What the TWRP installer automatically performs:
   - Verifies battery >= 15%, Redmi 12 4G (`fire` / `mt6768`) hardware, and HyperOS 2.0 `boot` / `super` dynamic GPT layout.
   - Auto-detects your live **IPS LCD panel revision (`0a`, `0b`, `0c`, `0d`, `nt36672c`, or `legacy60`)**, **RAM tier (`4 / 6 / 8 GB`)**, and **NFC board (`23053RN02Y` / `S98029AA1` / `S98029BA1`)**, persisting the hardware profile to `/metadata` and `/cache`.
   - Unmounts logical partitions and flashes the verified Virtual A/B sparse `images/super.img` into `/dev/block/by-name/super` using disk-backed scratch storage (`/data/media/0`, `/external_sd`, `/usb_otg`, or `/cache` — never `/tmp` RAMFS) + `simg2img` (with direct `unzip -p | dd` streaming fallback if unsparsed), preventing `/tmp` OOM crashes even on 4 GB Redmi 12 4G models.
   - Verifies SHA-256 checksums for `boot.img`, `dtbo.img`, and `vbmeta*.img` before writing them to **Slot A (`_a`)** and activating Slot A via `bootctl`.
5. **CRITICAL (Clean Flash):** After TWRP reports `SUCCESS!`, go to **Wipe -> Format Data -> type `yes`**.
6. Tap **Reboot -> System**. Wait 3–5 minutes on first boot while Android 17 ART optimizes ColorOS 17 apps.

## 3. Stock HyperOS 2.0 Rollback
Boot into bootloader fastboot (`Vol Down + Power`), extract the official `fire_*_images_OS2.0.*.tgz` archive, and run `./flash_all.sh` (Linux) or `flash_all.bat` (Windows).
