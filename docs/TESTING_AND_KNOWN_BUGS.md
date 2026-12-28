# Hardware Verification Matrix & Known Limitations

> [!IMPORTANT]
> **Honesty & Verification Status:** All build tools, display/RAM/NFC auto-detectors, SELinux metadata generators, binary patchers, and EROFS repacking pipelines have been **verified offline** in Linux via `tests/verify_all.py`. Because this remote Linux build VM has **no physical Xiaomi Redmi 12 4G (`fire`) handset connected**, **no on-device hardware feature is falsely marked "Passed"** below. Every on-device check must be validated on real `fire` hardware with `adb logcat` / `dmesg` / `pstore` logs before declaring a stable daily-driver release.

## 1. Automated Offline Verification (Executed & Passed in Build Environment)

| Component | Verification Method | Status |
| :--- | :--- | :--- |
| Device Tree XMLs, Overlays & VINTF Matrices | `xmlstarlet val` & Python `ElementTree` validation | Verified |
| Universal Display Auto-Detector (`0a/0b/0c/0d/nt36672c/legacy60`) | Live shell harness across all 6 panel signatures | Verified |
| Universal RAM (`4/6/8 GB`), NFC SKU & FP Auto-Detector | Live shell harness across all SKU combinations | Verified |
| Recovery Installer Device Guard (`fire` allow / `sky` 5G block) | Live dry-run execution of `update-binary` | Verified |
| MediaTek `libcsextimpl.so` Camera Eviction Binary Patcher | ELF64 AArch64 symbol resolution + opcode verification | Verified |
| EROFS LZ4HC-9 Packing, SELinux Exact Labels & `super` Budget | End-to-end `mkfs.erofs` + `dump.erofs` + `fsck.erofs` + ZIP build | Verified |
| Live Official Firmware Resolution (`fire` HyperOS 2.0 + Reno 14 ColorOS 17) | Live CDN & OPPO Component OTA v3 query | Verified |

## 2. On-Device 16-Point Hardware Test Matrix (Requires Physical `fire` Hardware)

| # | Test Item | Expected Architecture | On-Device Status | Notes / Debug Commands |
| :- | :--- | :--- | :--- | :--- |
| 1 | First Boot (GKI 6.6 + EROFS `system_a`) | HyperOS 2.0 GKI 6.6 mounts EROFS ColorOS 17 | `PENDING ON-DEVICE TEST` | Collect `/sys/fs/pstore/console-ramoops*` if bootlooping |
| 2 | Setup Wizard | ColorOS 17 OOBE (`CN01` or `EX01`) | `PENDING ON-DEVICE TEST` | Verify GMS behavior if using `PLA110` CN01 vs `CPH2737` EX01 |
| 3 | System UI & Reno 14 Animations | Living Flow + Luminous blur tuned for Mali-G52 | `PENDING ON-DEVICE TEST` | Profile with `adb shell dumpsys gfxinfo com.android.systemui` |
| 4 | Display & 90Hz Refresh Rate (`0a/0b/0c/0d`) | All 4 LCM `.ko` modules in `vendor_ramdisk` + auto-detect | `PENDING ON-DEVICE TEST` | Check `getprop persist.vendor.fire.panel.rev` & `dumpsys display` |
| 5 | Touchscreen (`fts_8720` / `xiaomi_touch`) | Stock HyperOS 2.0 `vendor_dlkm` modules | `PENDING ON-DEVICE TEST` | Verify multitouch + edge gestures |
| 6 | Wi-Fi & Bluetooth (`gen4m_6768` / WMT) | Stock `/dev/wmtWifi` + `bt_drv_connac1x.ko` | `PENDING ON-DEVICE TEST` | Verify 2.4/5GHz Wi-Fi, Hotspot (`dnsmasq`), BT A2DP |
| 7 | Mobile Network & Dual SIM | Stock MTK AIDL `IRadio* v3` + `md1img` | `PENDING ON-DEVICE TEST` | Verify both SIM slots, LTE data, APN |
| 8 | Calls, SMS & VoLTE / VoWiFi | Stock MTK `IRadioIms v2` + `IMtkRadioExIms` | `PENDING ON-DEVICE TEST` | Carrier-dependent; verify IMS registration in `*#*#4636#*#*` |
| 9 | Cameras (50MP / 8MP UW / 2MP Macro / 8MP Front) | Stock MTK Camera HAL3 + `libcsextimpl.so` eviction fix | `PENDING ON-DEVICE TEST` | See Known Limitation #3 regarding `OplusCamera` vs Camera2 |
| 10 | Side-Mounted Fingerprint (Goodix / FPC) | Stock `fire` FP HAL + side-capacitive config | `PENDING ON-DEVICE TEST` | Watch `Settings` enrollment completion (`remain == 0` quirk) |
| 11 | Sensors (Accel, Light, Virtual Prox, Virtual Gyro) | Stock MTK sensor hub (`init.sensor_1_0.rc`) | `PENDING ON-DEVICE TEST` | Verify call-screen-off virtual proximity behavior |
| 12 | GPS / GNSS (`gps_drv_stp.ko`) | Stock MTK GNSS HAL | `PENDING ON-DEVICE TEST` | Verify cold lock + A-GPS |
| 13 | USB, Charging & Battery Stats | Stock MTK charger + 18W max | `PENDING ON-DEVICE TEST` | Verify MTP/ADB/OTG and Settings battery capacity reading |
| 14 | Audio (Speaker, Mic, 3.5mm Jack, BT) | Stock `IMtkAudio` + `ISoundTriggerHw v2` | `PENDING ON-DEVICE TEST` | Verify call uplink/downlink + 3.5mm jack detection |
| 15 | Sleep/Wake & Overnight Standby Battery | Helio G88 `schedutil` + stripped Reno 14 NPU daemons | `PENDING ON-DEVICE TEST` | Measure overnight deep-sleep (`dumpsys batterystats`) |
| 16 | Recovery, SELinux Enforcing & Rollback | Enforcing `sepolicy` + TWRP/OrangeFox + stock rollback | `PENDING ON-DEVICE TEST` | Collect `dmesg | grep avc` before locking enforcing |

## 3. Known Hardware Limitations & Honest Trade-Offs

1. **Always-On Display (IPS LCD Hardware Limit):** Redmi 12 4G uses a backlit **IPS LCD**, not AMOLED. True low-power AOD is physically unsupported; it is intentionally disabled in `OplusColorOSOverlayFire` and `com.oplus.oplus-feature.fire.xml` to prevent severe backlight battery drain and overheating.
2. **Gyroscope & Proximity Sensor:** Redmi 12 4G lacks a dedicated hardware gyroscope and uses a software-assisted virtual proximity sensor. This port preserves Xiaomi's stock virtual sensor stack and intentionally omits `android.hardware.sensor.gyroscope.xml` rather than faking hardware support.
3. **ColorOS Camera (`OplusCamera`) vs. Xiaomi MT6768 Camera HAL3:** OPPO's stock `OplusCamera` queries Reno 14 proprietary APS/OPlus camera vendor tags (50MP LYT600 + 3.5x periscope telephoto). Basic Camera2 capture may work after the `libcsextimpl.so` eviction patch, but multi-lens switching (ultrawide/macro) or OPlus APS night/portrait modes may crash on MT6768 HAL3; a Camera2/Aperture/GCam companion fallback should be tested in Phase 3.
4. **Reno 14 Donor Region (`PLA110` CN01 vs. `CPH2737` Global EX01):** As of Dec 28, 2026, `PLA110_17.0.1.200(CN01)` is live on OPPO's public OTA server while `CPH2737` Global `EX01` is still rolling out in stages. `CN01` requires enabling Google basic services toggle + Play Store install and stripping CN bloat; once `CPH2737` EX01 is available publicly, the same pipeline consumes it directly with native GMS.
5. **Mali-G52 MC2 Blur Budget:** Reno 14's Dimensity 8350 (`Mali-G615 MC6`) is ~6–8x faster in GPU shader throughput than Helio G88 (`Mali-G52 MC2`). Full Reno 14 spring/morph/window animations are preserved, while multi-pass real-time Gaussian blur is dynamically downsampled (`4x`/`6x`/`8x` based on `8GB`/`6GB`/`4GB` RAM) to keep 90Hz frame pacing smooth.
6. **Optional Vendor Services (`vendor.oplus.hardware.*`):** Declared optional in `oplus_coloros17_compatibility_matrix.xml`. Some ColorOS Settings sub-menus (e.g., Reno 14 80W SUPERVOOC battery health, O-Haptics linear motor, 5G Smart Switch) are hidden via `unavailable-oplus-feature` or require smali stubs in `oplus-services.jar` once first-boot `logcat` is captured on hardware.
