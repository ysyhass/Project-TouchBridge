#!/usr/bin/env python3
"""Android 13 guest (oneos-oneui51 fork): the GPU memory stat reads never abort system_server.

ActivityManagerService, AppProfiler and the statsd system-memory pull (SystemMemoryUtil) read
Debug.getGpuTotalUsageKb() and
Debug.getGpuPrivateMemoryKb() for the memory stats the statsd pull and the low-memory
accounting use. On One UI 9's kernel the native read (libmeminfo ReadProcessGpuUsageKb ->
android::bpf::BpfMap ctor) aborts system_server with SIGABRT, every hour from the statsd pull
(logged at 07:27, 08:27, 09:27 in the S23 guest). The stat is only a reporting value: this
replaces each call with the constant 0 in the same register, so the caller sees "no GPU use"
and the native read is never made. Nothing else changes.

    guest_gpu_stat_safe_a13.py <services smali dir>   -> prints the smali dir it changed
"""
import os
import re
import sys

TARGETS = [
    os.path.join("com", "android", "server", "am", "ActivityManagerService.smali"),
    os.path.join("com", "android", "server", "am", "AppProfiler.smali"),
    os.path.join("com", "android", "server", "stats", "pull", "SystemMemoryUtil.smali"),
]
GPU = re.compile(r"^(\s*)invoke-static \{\}, Landroid/os/Debug;->(getGpuTotalUsageKb|getGpuPrivateMemoryKb)\(\)J\s*$")
MOVE = re.compile(r"^\s*move-result-wide (v\d+)\s*$")
MARK = "    # OneOS: GPU memory stat read disabled (aborts system_server in libmeminfo); reports 0."


def patch(path):
    lines = open(path).read().split("\n")
    out = []
    n = 0
    i = 0
    while i < len(lines):
        m = GPU.match(lines[i])
        if m:
            j = i + 1
            while j < len(lines) and lines[j].strip() == "":
                j += 1
            mv = MOVE.match(lines[j]) if j < len(lines) else None
            if not mv:
                sys.exit(f"guest_gpu_stat_safe_a13: {m.group(2)} not followed by move-result-wide in {path}")
            out.append(MARK)
            out.append(f"    const-wide/16 {mv.group(1)}, 0x0")
            n += 1
            i = j + 1
            continue
        out.append(lines[i])
        i += 1
    if n == 0:
        sys.exit(f"guest_gpu_stat_safe_a13: no GPU stat reads in {path}")
    open(path, "w").write("\n".join(out))
    return n


def main(root):
    total = 0
    top = None
    for rel in TARGETS:
        hits = [os.path.join(d, f) for d, _, fs in os.walk(root) for f in fs
                if os.path.join(d, f).endswith(os.sep + rel)]
        if len(hits) != 1:
            sys.exit(f"guest_gpu_stat_safe_a13: {len(hits)} copies of {rel}")
        path = hits[0]
        if MARK in open(path).read():
            sys.exit("guest_gpu_stat_safe_a13: already patched")
        total += patch(path)
        top = os.path.relpath(path, root).split(os.sep)[0]
    print(f"GPU stat reads replaced: {total}", file=sys.stderr)
    print(top)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
