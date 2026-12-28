#
# Copyright (C) 2026 ColorOS 17 Port Project for Xiaomi Redmi 12 4G (fire)
# SPDX-License-Identifier: Apache-2.0
#

$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/full_base_telephony.mk)
$(call inherit-product, device/xiaomi/fire/device.mk)

PRODUCT_NAME := coloros_fire
PRODUCT_DEVICE := fire
PRODUCT_MANUFACTURER := Xiaomi
PRODUCT_BRAND := Redmi
PRODUCT_MODEL := Redmi 12

PRODUCT_GMS_CLIENTID_BASE := android-xiaomi

# Preserve Redmi 12 4G hardware identity so MTK modem/ccci_rpcd, camera HAL, and NFC SKUs resolve properly
PRODUCT_BUILD_PROP_OVERRIDES += \
    BuildDesc="vnd_fire-user 15 AP3A.240905.015.A2 OS2.0.214.0.VMXEUXM release-keys" \
    BuildFingerprint=Redmi/fire_global/fire:15/AP3A.240905.015.A2/OS2.0.214.0.VMXEUXM:user/release-keys \
    DeviceName=fire \
    DeviceProduct=fire_global
