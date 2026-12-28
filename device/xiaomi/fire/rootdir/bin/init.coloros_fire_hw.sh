#!/vendor/bin/sh
#
# Copyright (C) 2026 ColorOS 17 Port Project for Xiaomi Redmi 12 4G (fire)
# SPDX-License-Identifier: Apache-2.0
#
# Universal Runtime Hardware & Display Auto-Detector for Xiaomi Redmi 12 4G (fire).
# Supports ALL 4 known Redmi 12 4G LCD panel revisions (0a / 0b / 0c / 0d) plus fallback
# panels, ALL RAM tiers (4 / 6 / 8 GB), NFC/non-NFC SKUs, and Goodix/FPC side FP sensors.
#
# Testable offline on Linux host by overriding FIRE_PROC_CMDLINE, FIRE_PANEL_INFO,
# FIRE_PROC_MEMINFO, FIRE_DEV_ROOT, and FIRE_SETPROP_BIN.
#

set -u

CMDLINE_FILE="${FIRE_PROC_CMDLINE:-/proc/cmdline}"
PANEL_INFO_FILE="${FIRE_PANEL_INFO:-/sys/devices/platform/soc/14000000.dispsys_config/panel_info}"
MEMINFO_FILE="${FIRE_PROC_MEMINFO:-/proc/meminfo}"
DEV_ROOT="${FIRE_DEV_ROOT:-/dev}"
SETPROP_BIN="${FIRE_SETPROP_BIN:-setprop}"

apply_prop() {
    key="$1"
    val="$2"
    "$SETPROP_BIN" "$key" "$val" 2>/dev/null || true
}

read_safe() {
    if [ -r "$1" ]; then
        cat "$1" 2>/dev/null || true
    fi
}

CMDLINE="$(read_safe "$CMDLINE_FILE")"
PANEL_INFO="$(read_safe "$PANEL_INFO_FILE")"
COMBINED="$CMDLINE $PANEL_INFO"

# ------------------------------------------------------------------------------
# 1. Automatic LCD Display Panel Detection & Per-Panel Patching
# ------------------------------------------------------------------------------
PANEL_REV="unknown"
PANEL_DRIVER="dsi_panel_m19a_unknown"
PANEL_VENDOR="generic"
MAX_NITS="450"
MAX_FPS="90"
RXTX_RATIO="225"
TOUCH_DRIVER="fts_8720"

case "$COMBINED" in
    *36_02_0a*|*36-02-0a*)
        PANEL_REV="0a"
        PANEL_DRIVER="dsi_panel_m19a_36_02_0a_dsc_vdo"
        PANEL_VENDOR="csot_m19a_0a"
        MAX_NITS="450"
        MAX_FPS="90"
        RXTX_RATIO="225"
        TOUCH_DRIVER="fts_8720"
        ;;
    *42_03_0b*|*42-03-0b*)
        PANEL_REV="0b"
        PANEL_DRIVER="dsi_panel_m19a_42_03_0b_dsc_vdo"
        PANEL_VENDOR="tianma_m19a_0b"
        MAX_NITS="450"
        MAX_FPS="90"
        RXTX_RATIO="225"
        TOUCH_DRIVER="fts_8720"
        ;;
    *42_03_0c*|*42-03-0c*)
        PANEL_REV="0c"
        PANEL_DRIVER="dsi_panel_m19a_42_03_0c_dsc_vdo"
        PANEL_VENDOR="m19a_rev_0c"
        MAX_NITS="450"
        MAX_FPS="90"
        RXTX_RATIO="225"
        TOUCH_DRIVER="fts_8720"
        ;;
    *42_03_0d*|*42-03-0d*)
        PANEL_REV="0d"
        PANEL_DRIVER="dsi_panel_m19a_42_03_0d_dsc_vdo"
        PANEL_VENDOR="m19a_rev_0d"
        MAX_NITS="450"
        MAX_FPS="90"
        RXTX_RATIO="225"
        TOUCH_DRIVER="fts_8720"
        ;;
    *nt36672c*)
        PANEL_REV="nt36672c"
        PANEL_DRIVER="panel_sc_nt36672c_vdo_90hz"
        PANEL_VENDOR="novatek_90hz"
        MAX_NITS="450"
        MAX_FPS="90"
        RXTX_RATIO="225"
        TOUCH_DRIVER="xiaomi_touch"
        ;;
    *hx83112b*|*td4320*)
        PANEL_REV="legacy60"
        PANEL_DRIVER="panel_legacy_60hz"
        PANEL_VENDOR="legacy_60hz"
        MAX_NITS="420"
        MAX_FPS="60"
        RXTX_RATIO="225"
        TOUCH_DRIVER="xiaomi_touch"
        ;;
esac

apply_prop "persist.vendor.fire.panel.rev" "$PANEL_REV"
apply_prop "persist.vendor.fire.panel.driver" "$PANEL_DRIVER"
apply_prop "persist.vendor.fire.panel.vendor" "$PANEL_VENDOR"
apply_prop "persist.vendor.fire.panel.rxtx_ratio" "$RXTX_RATIO"
apply_prop "persist.vendor.fire.touch.driver" "$TOUCH_DRIVER"
apply_prop "persist.vendor.max.brightness" "$MAX_NITS"
apply_prop "ro.oplus.display.screen.refresh_rate.max" "$MAX_FPS"
apply_prop "ro.oplus.display.panel.type" "lcd"
apply_prop "ro.oplus.display.aod.support" "0"

# ------------------------------------------------------------------------------
# 2. Automatic RAM Tier Detection -> ColorOS 17 Reno 14 Animation & Blur Tuning
# ------------------------------------------------------------------------------
MEM_KB="$(awk '/^MemTotal:/ {print $2; exit}' "$MEMINFO_FILE" 2>/dev/null || echo 0)"
MEM_MB="$((MEM_KB / 1024))"

if [ "$MEM_MB" -gt 6144 ]; then
    RAM_TIER="8gb"
    ANIM_LEVEL="2"
    BLUR_DOWNSAMPLE="4"
elif [ "$MEM_MB" -gt 4608 ]; then
    RAM_TIER="6gb"
    ANIM_LEVEL="2"
    BLUR_DOWNSAMPLE="6"
else
    RAM_TIER="4gb"
    ANIM_LEVEL="1"
    BLUR_DOWNSAMPLE="8"
fi

apply_prop "persist.vendor.fire.ram_tier" "$RAM_TIER"
apply_prop "persist.sys.oplus.anim_level" "$ANIM_LEVEL"
apply_prop "persist.sys.sf.coloros.blur_downsample" "$BLUR_DOWNSAMPLE"

# ------------------------------------------------------------------------------
# 3. Automatic NFC Hardware & Side Fingerprint Sensor Detection
# ------------------------------------------------------------------------------
BOARD_ID=""
for token in $CMDLINE; do
    case "$token" in
        androidboot.board_id=*)
            BOARD_ID="${token#androidboot.board_id=}"
            ;;
    esac
done

NFC_PRESENT="0"
case "$BOARD_ID" in
    S98029AA1|S98029BA1|TBD)
        NFC_PRESENT="1"
        ;;
esac
if [ -e "${DEV_ROOT}/pn557" ] || [ -e "${DEV_ROOT}/nq-nci" ]; then
    NFC_PRESENT="1"
fi
apply_prop "persist.vendor.fire.nfc.present" "$NFC_PRESENT"

FP_SENSOR="unknown"
if [ -e "${DEV_ROOT}/goodix_fp" ]; then
    FP_SENSOR="goodix"
elif [ -d "/sys/devices/platform/fpc" ] || [ -e "${DEV_ROOT}/fpc1020" ]; then
    FP_SENSOR="fpc"
fi
apply_prop "persist.vendor.fire.fp.sensor" "$FP_SENSOR"
apply_prop "persist.vendor.fire.hw_detect.done" "1"
exit 0
