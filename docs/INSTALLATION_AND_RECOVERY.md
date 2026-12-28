# TWRP Installation, Recovery & Rollback Guide — Redmi 12 4G (`fire`)

> [!CAUTION]
> **STRICT DEVICE GUARD:** This TWRP ZIP is ONLY for **Xiaomi Redmi 12 4G (`fire`, MediaTek Helio G88 `MT6768`, models `23053RN02A / Y / L / I`)**. Do **NOT** flash onto Redmi 12 5G (`sky`, Qualcomm SM4450). The TWRP installer automatically aborts if it detects non-`fire` hardware or battery < 15%.

## 1. Mandatory Prerequisites
1. **Unlocked Bootloader** and **Stock HyperOS 2.0 (Android 15, GKI 6.6)** already installed (e.g., `OS2.0.214.0.VMXEUXM` EEA or `OS2.0.210.0.VMXMIXM` Global).
   - *Why?* MIUI 14 / HyperOS 1.0 use legacy Linux 4.19 without `vendor_boot`. HyperOS 2.0 upgrades `fire`'s GPT to **GKI 6.6 + `vendor_boot` (64 MiB)** required by Android 17 / ColorOS 17.
2. **TWRP or OrangeFox Recovery** built for `fire` HyperOS 2.0 (`vendor_boot` <= 64 MiB).
3. **Mandatory Backup:** Back up `nvram`, `nvdata`, `nvcfg`, `persist`, `protect1`, `protect2`, and `proinfo` via `mtkclient` or TWRP before flashing, and keep a stock HyperOS 2.0 fastboot `.tgz` on your PC.
4. **Storage Format:** Because the ColorOS 17 TWRP ZIP is **6.66 GiB** (> 4 GB FAT32 limit), place it on **internal storage** (before Wipe), an **exFAT microSD card**, or an **exFAT USB-OTG drive**.

## Download
- **Direct Full TWRP ZIP (`6.66 GiB`):** [ColorOS17-Reno14-fire-universal-TWRP-v1.0-reno14-PLA110-17.0.1.200-fire.zip (Google Drive)](https://drive.google.com/file/d/1uV8yeibIhenaVeq2eazVxo7p8qkGM9vR/view)
- **Release Folder:** [ColorOS17-Redmi12-4G-fire-TWRP (Google Drive)](https://drive.google.com/drive/folders/1MFYosXGA6h0yPBN0l0ED2By4FLBuGIPD)
- **Expected SHA-256:** `55fdef40e7415c4c7a3de422a1ca87b5ac75c06f56fdbe9d55385d0fff088d43`

## 1.5 Reassembling a 4-Part Split Archive Using 7-Zip (If Using Split `.7z` Parts)
Because GitHub Releases limits each file to 2 GiB, the release is split into 4 store-mode `.7z` volumes (`*.7z.001` through `*.7z.004`). **Download all 4 parts into the exact same folder first**, then extract **only `.7z.001`** (7-Zip automatically stitches `.002`–`.004` and verifies CRC32):

- **Windows (7-Zip GUI):**
  1. Install [7-Zip](https://www.7-zip.org/) if not already installed.
  2. Put all 4 downloaded files (`*.7z.001`, `*.7z.002`, `*.7z.003`, `*.7z.004`) in the **same folder**.
  3. Right-click **`*.7z.001`** -> **7-Zip** -> **Extract Here**.
  4. You will get one ready-to-flash file: `ColorOS17-Reno14-fire-universal-TWRP-v1.0-reno14-PLA110-17.0.1.200-fire.zip` (**do NOT extract the `.zip` itself** — flash it directly in TWRP!).
  5. *(Optional SHA-256 check in PowerShell)*:
     ```powershell
     Get-FileHash .\ColorOS17-Reno14-fire-universal-TWRP-v1.0-reno14-PLA110-17.0.1.200-fire.zip -Algorithm SHA256
     ```
     Expected: `55FDEF40E7415C4C7A3DE422A1CA87B5AC75C06F56FDBE9D55385D0FFF088D43`

- **Linux / macOS (Terminal):**
  ```bash
  7z x ColorOS17-Reno14-fire-universal-TWRP-v1.0-reno14-PLA110-17.0.1.200-fire.7z.001
  sha256sum -c SHA256SUMS.txt
  ```

- **Directly on Android (ZArchiver):**
  1. Download all 4 `.7z.001`–`.7z.004` files into the same folder (e.g. `Download/`).
  2. Open **ZArchiver**, tap **`*.7z.001`** -> **Extract here**.
  3. Flash the resulting `.zip` in TWRP / OrangeFox.

## 2. Flashing in TWRP / OrangeFox (Zero-OOM Streaming + Auto-Patcher)
1. Boot into **TWRP / OrangeFox**.
2. Tap **Install** -> select `ColorOS17-Reno14-fire-universal-TWRP-<tag>.zip` -> **Swipe to confirm Flash**.
3. What the TWRP installer automatically performs:
   - Verifies battery >= 15%, Redmi 12 4G (`fire` / `mt6768`) hardware, and HyperOS 2.0 `vendor_boot_a` GPT layout.
   - Auto-detects your live **IPS LCD panel revision (`0a`, `0b`, `0c`, `0d`, `nt36672c`, or `legacy60`)**, **RAM tier (`4 / 6 / 8 GB`)**, and **NFC board (`23053RN02Y` / `S98029AA1` / `S98029BA1`)**, persisting the hardware profile to `/metadata` and `/cache`.
   - Unmounts logical partitions and flashes the verified Virtual A/B sparse `images/super.img` into `/dev/block/by-name/super` using disk-backed scratch storage (`/data/media/0`, `/external_sd`, `/usb_otg`, or `/cache` — never `/tmp` RAMFS) + `simg2img` (with direct `unzip -p | dd` streaming fallback if unsparsed), preventing `/tmp` OOM crashes even on 4 GB Redmi 12 4G models.
   - Verifies SHA-256 checksums for `boot.img`, `vendor_boot.img`, `dtbo.img`, and `vbmeta*.img` before writing them to **Slot A (`_a`)** and activating Slot A via `bootctl`.
4. **CRITICAL (Clean Flash):** After TWRP reports `SUCCESS!`, go to **Wipe -> Format Data -> type `yes`**.
5. Tap **Reboot -> System**. Wait 3–5 minutes on first boot while Android 17 ART optimizes ColorOS 17 apps.

## 3. Stock HyperOS 2.0 Rollback
Boot into bootloader fastboot (`Vol Down + Power`), extract the official `fire_*_images_OS2.0.*.tgz` archive, and run `./flash_all.sh` (Linux) or `flash_all.bat` (Windows).
