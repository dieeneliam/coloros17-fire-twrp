/*
 * Copyright (C) 2026 ColorOS 17 Port Project for Xiaomi Redmi 12 4G (fire)
 * SPDX-License-Identifier: Apache-2.0
 *
 * Universal early-init hardware auto-detector for ALL Xiaomi Redmi 12 4G (fire) SKUs:
 *  - Detects physical RAM tier (4 GB / 6 GB / 8 GB) -> tunes Dalvik heap, LMKD PSI,
 *    ZRAM size, and ColorOS 17 Reno 14 Luminous blur/animation tier for Mali-G52 MC2.
 *  - Detects exact IPS LCD panel revision (0a / 0b / 0c / 0d) from /proc/cmdline (lcm=)
 *    and /sys/devices/platform/soc/14000000.dispsys_config/panel_info -> applies
 *    panel-specific brightness ceiling, DSI parameters, and 90Hz ColorOS display props.
 *  - Detects NFC hardware presence via ro.boot.board_id + /dev/pn557 & /dev/nq-nci.
 *  - Maps regional SKU (23053RN02A / 23053RN02Y / 23053RN02L / 23053RN02I) cleanly.
 */

#include <cstdlib>
#include <cstring>
#include <fstream>
#include <string>
#include <unistd.h>
#include <sys/stat.h>
#include <sys/sysinfo.h>

#define _REALLY_INCLUDE_SYS__SYSTEM_PROPERTIES_H_
#include <sys/_system_properties.h>
#include <android-base/properties.h>

#include "property_service.h"
#include "vendor_init.h"

using android::base::GetProperty;
using std::string;

namespace {

void property_override(const string& prop, const string& value) {
    auto pi = const_cast<prop_info*>(__system_property_find(prop.c_str()));
    if (pi != nullptr) {
        __system_property_update(pi, value.c_str(), value.size());
    } else {
        __system_property_add(prop.c_str(), prop.size(), value.c_str(), value.size());
    }
}

string read_file_trimmed(const char* path) {
    std::ifstream f(path);
    if (!f.is_open()) return "";
    string content((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
    while (!content.empty() && (content.back() == '\n' || content.back() == '\r' || content.back() == ' ')) {
        content.pop_back();
    }
    return content;
}

bool path_exists(const char* path) {
    struct stat st{};
    return stat(path, &st) == 0;
}

// 1. Universal RAM & ColorOS 17 Luminous Animation Tier Tuning (4 GB / 6 GB / 8 GB)
void configure_ram_and_coloros_animations() {
    struct sysinfo sys{};
    sysinfo(&sys);
    const uint64_t total_ram_mb = (static_cast<uint64_t>(sys.totalram) * sys.mem_unit) / (1024ull * 1024ull);

    if (total_ram_mb > 6144) {
        // 8 GB RAM tier
        property_override("ro.fire.ram_tier", "8gb");
        property_override("dalvik.vm.heapstartsize", "16m");
        property_override("dalvik.vm.heapgrowthlimit", "256m");
        property_override("dalvik.vm.heapsize", "512m");
        property_override("dalvik.vm.heaptargetutilization", "0.5");
        property_override("dalvik.vm.heapminfree", "8m");
        property_override("dalvik.vm.heapmaxfree", "32m");
        property_override("ro.lmk.psi_partial_stall_ms", "70");
        property_override("ro.lmk.psi_complete_stall_ms", "140");
        property_override("ro.lmk.thrashing_limit", "90");
        property_override("ro.lmk.thrashing_limit_decay", "15");
        property_override("ro.lmk.swap_free_low_percentage", "20");
        property_override("ro.lmk.upgrade_pressure", "50");
        // Reno 14 ColorOS 17 full Living Flow animations + balanced Mali-G52 blur
        property_override("persist.sys.oplus.anim_level", "2");
        property_override("ro.surface_flinger.supports_background_blur", "1");
        property_override("persist.sys.sf.coloros.blur_downsample", "4");
    } else if (total_ram_mb > 4608) {
        // 6 GB RAM tier
        property_override("ro.fire.ram_tier", "6gb");
        property_override("dalvik.vm.heapstartsize", "12m");
        property_override("dalvik.vm.heapgrowthlimit", "224m");
        property_override("dalvik.vm.heapsize", "512m");
        property_override("dalvik.vm.heaptargetutilization", "0.6");
        property_override("dalvik.vm.heapminfree", "6m");
        property_override("dalvik.vm.heapmaxfree", "24m");
        property_override("ro.lmk.psi_partial_stall_ms", "80");
        property_override("ro.lmk.psi_complete_stall_ms", "200");
        property_override("ro.lmk.thrashing_limit", "75");
        property_override("ro.lmk.thrashing_limit_decay", "20");
        property_override("ro.lmk.swap_free_low_percentage", "18");
        property_override("ro.lmk.upgrade_pressure", "55");
        // Full Reno 14 spring/morph animations + lighter blur pass for Mali-G52 MC2
        property_override("persist.sys.oplus.anim_level", "2");
        property_override("ro.surface_flinger.supports_background_blur", "1");
        property_override("persist.sys.sf.coloros.blur_downsample", "6");
    } else {
        // 4 GB RAM tier (tuned for eMMC 5.1 I/O latency + smooth 90Hz ColorOS 17 animations)
        property_override("ro.fire.ram_tier", "4gb");
        property_override("dalvik.vm.heapstartsize", "8m");
        property_override("dalvik.vm.heapgrowthlimit", "192m");
        property_override("dalvik.vm.heapsize", "512m");
        property_override("dalvik.vm.heaptargetutilization", "0.65");
        property_override("dalvik.vm.heapminfree", "4m");
        property_override("dalvik.vm.heapmaxfree", "16m");
        property_override("ro.lmk.psi_partial_stall_ms", "90");
        property_override("ro.lmk.psi_complete_stall_ms", "260");
        property_override("ro.lmk.thrashing_limit", "65");
        property_override("ro.lmk.thrashing_limit_decay", "25");
        property_override("ro.lmk.swap_free_low_percentage", "15");
        property_override("ro.lmk.upgrade_pressure", "65");
        // Keep Reno 14 spring/window animations ON, downsample blur aggressively for 4GB+G52
        property_override("persist.sys.oplus.anim_level", "1");
        property_override("ro.surface_flinger.supports_background_blur", "1");
        property_override("persist.sys.sf.coloros.blur_downsample", "8");
    }
}

// 2. Automatic LCD Panel Detection & Calibration (All 4 Redmi 12 4G Panel Revisions)
void configure_display_panel() {
    const string cmdline = read_file_trimmed("/proc/cmdline");
    const string panel_info = read_file_trimmed("/sys/devices/platform/soc/14000000.dispsys_config/panel_info");
    const string combined = cmdline + " " + panel_info;

    string rev = "unknown";
    string driver = "dsi_panel_m19a_auto";
    string max_nits = "450";
    string rxtx_hint = "225";

    if (combined.find("36_02_0a") != string::npos || combined.find("36-02-0a") != string::npos) {
        rev = "0a";
        driver = "dsi_panel_m19a_36_02_0a_dsc_vdo";
        max_nits = "450";
        rxtx_hint = "225";
    } else if (combined.find("42_03_0b") != string::npos || combined.find("42-03-0b") != string::npos) {
        rev = "0b";
        driver = "dsi_panel_m19a_42_03_0b_dsc_vdo";
        max_nits = "450";
        rxtx_hint = "225";
    } else if (combined.find("42_03_0c") != string::npos || combined.find("42-03-0c") != string::npos) {
        rev = "0c";
        driver = "dsi_panel_m19a_42_03_0c_dsc_vdo";
        max_nits = "450";
        rxtx_hint = "225";
    } else if (combined.find("42_03_0d") != string::npos || combined.find("42-03-0d") != string::npos) {
        rev = "0d";
        driver = "dsi_panel_m19a_42_03_0d_dsc_vdo";
        max_nits = "450";
        rxtx_hint = "225";
    }

    property_override("ro.fire.panel.rev", rev);
    property_override("ro.fire.panel.driver", driver);
    property_override("ro.fire.panel.rxtx_ratio", rxtx_hint);
    property_override("persist.vendor.max.brightness", max_nits);
    property_override("ro.vendor.display.type", "lcd");
    property_override("ro.oplus.display.panel.type", "lcd");
    property_override("ro.oplus.display.screen.refresh_rate.max", "90");
    property_override("ro.oplus.display.screen.refresh_rate.min", "60");
    // IPS LCD cannot support AMOLED optical FOD or low-power per-pixel AOD
    property_override("ro.oplus.display.aod.support", "0");
    property_override("ro.oplus.biometrics.fingerprint.optical", "0");
    property_override("ro.oplus.biometrics.fingerprint.side", "1");
}

// 3. Universal NFC & Regional SKU Detection
void configure_sku_and_nfc() {
    const string board_id = GetProperty("ro.boot.board_id", "");
    const string hwc = GetProperty("ro.boot.hwc", "");

    const bool has_nfc_board = (board_id == "S98029AA1" || board_id == "S98029BA1" || board_id == "TBD");
    const bool has_nfc_dev = path_exists("/dev/pn557") || path_exists("/dev/nq-nci");

    if (has_nfc_board || has_nfc_dev) {
        property_override("ro.boot.product.hardware.sku", "hcesim");
        property_override("ro.fire.nfc.present", "1");
    } else {
        property_override("ro.fire.nfc.present", "0");
    }

    // Preserve accurate hardware certification model string per SKU
    if (has_nfc_board) {
        property_override("ro.product.vendor.model", "23053RN02Y");
    } else if (hwc == "IN" || hwc == "India") {
        property_override("ro.product.vendor.model", "23053RN02I");
    } else if (hwc == "LA" || hwc == "LATAM") {
        property_override("ro.product.vendor.model", "23053RN02L");
    } else {
        property_override("ro.product.vendor.model", "23053RN02A");
    }
}

}  // namespace

void vendor_load_properties() {
    configure_ram_and_coloros_animations();
    configure_display_panel();
    configure_sku_and_nfc();
}
