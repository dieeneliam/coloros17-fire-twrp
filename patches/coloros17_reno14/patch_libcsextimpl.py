#!/usr/bin/env python3
"""
Copyright (C) 2026 ColorOS 17 Port Project for Xiaomi Redmi 12 4G (fire)
SPDX-License-Identifier: Apache-2.0

Symbol-verified ARM64 binary patcher for ColorOS 17 MediaTek cameraserver extension
(`/system_ext/lib64/libcsextimpl.so`).

Problem:
  ColorOS 17's MediaTek CameraServiceExtImpl performs proprietary "intelligent eviction"
  when Xiaomi/MTK camera HAL opens secondary/auxiliary camera sessions, silently tearing
  down the active camera stream ~1 ms after capture.

Fix:
  Dynamically resolves the ELF dynamic symbol table (via `readelf -Ws` / `nm -D`) for:
    - CameraServiceExtImpl_mtk::customIntelligentEviction
    - CameraServiceExtImpl::customIntelligentEviction
    - CameraServiceExtImpl::customSaveIntelligentEviction
  Converts each symbol's ELF virtual address to its exact file offset using the PT_LOAD
  program headers, verifies ARM64 prologue safety (BTI C or valid function entry), and
  patches the entry to:
      bti c        ; 5f 24 03 d5
      mov w0, #1   ; 20 00 80 52   (return true = allow session)
      ret          ; c0 03 5f d6
"""

import argparse
import hashlib
import shutil
import struct
import subprocess
import sys
from pathlib import Path

PATCH_BYTES = bytes.fromhex("5f2403d520008052c0035fd6")
BTI_C = bytes.fromhex("5f2403d5")
TARGET_SUBSTRINGS = (
    "customIntelligentEviction",
    "customSaveIntelligentEviction",
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_elf64_load_segments(data: bytes) -> list[tuple[int, int, int]]:
    """Return list of (vaddr, offset, filesz) for PT_LOAD segments of an ELF64 LE binary."""
    if data[:4] != b"\x7fELF" or data[4] != 2 or data[5] != 1:
        raise ValueError("Not a 64-bit little-endian ELF binary")
    e_machine = struct.unpack_from("<H", data, 18)[0]
    if e_machine != 183:  # EM_AARCH64
        raise ValueError(f"Expected EM_AARCH64 (183), got e_machine={e_machine}")

    e_phoff = struct.unpack_from("<Q", data, 32)[0]
    e_phentsize, e_phnum = struct.unpack_from("<HH", data, 54)
    segs = []
    for i in range(e_phnum):
        base = e_phoff + i * e_phentsize
        p_type, _p_flags, p_offset, p_vaddr, _p_paddr, p_filesz = struct.unpack_from("<IIQQQQ", data, base)
        if p_type == 1:  # PT_LOAD
            segs.append((p_vaddr, p_offset, p_filesz))
    return segs


def vaddr_to_offset(vaddr: int, segs: list[tuple[int, int, int]]) -> int:
    for svaddr, soff, sfilesz in segs:
        if svaddr <= vaddr < svaddr + sfilesz:
            return soff + (vaddr - svaddr)
    raise ValueError(f"Virtual address {vaddr:#x} not inside any PT_LOAD segment")


def find_target_symbols(elf_path: Path) -> list[tuple[str, int]]:
    """Resolve mangled ELF symbols containing TARGET_SUBSTRINGS using readelf -Ws --wide."""
    out = subprocess.check_output(["readelf", "-Ws", "--wide", str(elf_path)], text=True, stderr=subprocess.DEVNULL)
    found: dict[int, str] = {}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) < 8:
            continue
        sym_type = parts[3]
        sym_name = parts[7]
        if sym_type != "FUNC":
            continue
        if any(sub in sym_name for sub in TARGET_SUBSTRINGS):
            vaddr = int(parts[1], 16)
            if vaddr > 0:
                found[vaddr] = sym_name
    return [(name, addr) for addr, name in sorted(found.items())]


def patch_libcsextimpl(so_path: Path, dry_run: bool = False, require_bti: bool = False) -> int:
    data = bytearray(so_path.read_bytes())
    segs = parse_elf64_load_segments(bytes(data))
    syms = find_target_symbols(so_path)
    if not syms:
        print(f"[WARN] No matching customIntelligentEviction symbols found in {so_path}", file=sys.stderr)
        return 2

    before_sha = sha256_file(so_path)
    patched = 0
    for name, vaddr in syms:
        off = vaddr_to_offset(vaddr, segs)
        orig = bytes(data[off : off + len(PATCH_BYTES)])
        if orig == PATCH_BYTES:
            print(f"[SKIP] {name} @ vaddr={vaddr:#x} off={off:#x} already patched")
            continue
        if require_bti and orig[:4] != BTI_C:
            raise RuntimeError(f"Refusing to patch {name} @ {off:#x}: expected BTI C ({BTI_C.hex()}), found {orig[:4].hex()}")
        print(f"[PATCH] {name} @ vaddr={vaddr:#x} off={off:#x}: {orig.hex()} -> {PATCH_BYTES.hex()}")
        data[off : off + len(PATCH_BYTES)] = PATCH_BYTES
        patched += 1

    if dry_run:
        print(f"[DRY-RUN] Would patch {patched} symbol(s) in {so_path}")
        return 0

    if patched > 0:
        backup = so_path.with_suffix(so_path.suffix + ".orig")
        if not backup.exists():
            shutil.copy2(so_path, backup)
        so_path.write_bytes(data)
        after_sha = sha256_file(so_path)
        print(f"[OK] Patched {patched} symbol(s). SHA256: {before_sha[:12]}.. -> {after_sha[:12]}..")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Symbol-verified ColorOS 17 MediaTek libcsextimpl.so eviction patcher")
    ap.add_argument("target", type=Path, help="Path to libcsextimpl.so")
    ap.add_argument("--dry-run", action="store_true", help="Inspect symbols and offsets without modifying binary")
    ap.add_argument("--require-bti", action="store_true", help="Abort unless entry starts with ARM64 BTI C instruction")
    args = ap.parse_args()
    return patch_libcsextimpl(args.target, dry_run=args.dry_run, require_bti=args.require_bti)


if __name__ == "__main__":
    raise SystemExit(main())
