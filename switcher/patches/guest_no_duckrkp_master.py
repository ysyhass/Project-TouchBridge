"""Keep the guest from running the DuckRkp keybox path, with TrickyStore spoofing off.

DuckRkpManager is started by AxSpoofManager.systemReady() on every boot. Its load() reads a
stored keybox, and its automatic provisioning can fetch and generate keyboxes on its own. All of
that is gated by masterEnabled(), which reads spoof_trickystore_enabled and defaults to on.

This makes masterEnabled() return false, so the keybox load, the automatic provisioning
and the network scheduling it controls all stay off. Nothing else in DuckRkpManager changes.

The method must appear exactly once and read spoof_trickystore_enabled, or the script stops.

Usage: guest_no_duckrkp_master.py SMALI_ROOT_DIR
Prints the smali_* directory it changed, or nothing when the build has no DuckRkpManager.
"""
import os
import sys

SUFFIX = os.path.join("com", "android", "server", "security", "rkp", "DuckRkpManager.smali")
CLS = "Lcom/android/server/security/rkp/DuckRkpManager;"
START = ".method public final masterEnabled()Z"
NL = chr(10)
NEW = NL.join([START, "    .locals 1", "", "    # OneOS: device RKP and TrickyStore keybox spoofing stay off in the guest.", "    const/4 v0, 0x0", "", "    return v0", ".end method"])

def main(root):
    hits = [os.path.join(d, f) for d, _, fs in os.walk(root) for f in fs if os.path.join(d, f).endswith(os.sep + SUFFIX)]
    if len(hits) != 1:
        sys.exit("expected one DuckRkpManager.smali, found " + str(len(hits)))
    path = hits[0]
    rel = os.path.relpath(path, root)
    with open(path) as f:
        text = f.read()
    if CLS not in text:
        sys.exit(rel + ": not " + CLS)
    if "OneOS: device RKP" in text:
        sys.exit(rel + ": already patched")
    if text.count(START) != 1:
        sys.exit(rel + ": expected one masterEnabled, found " + str(text.count(START)) + "; not patched")
    begin = text.index(START)
    end = text.index(".end method", begin) + len(".end method")
    if "spoof_trickystore_enabled" not in text[begin:end]:
        sys.exit(rel + ": masterEnabled does not read spoof_trickystore_enabled; not patched")
    with open(path, "w") as f:
        f.write(text[:begin] + NEW + text[end:])
    print(rel + ": masterEnabled returns false, DuckRkp keybox path off", file=sys.stderr)
    print(rel.split(os.sep)[0])

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: guest_no_duckrkp_master.py SMALI_ROOT_DIR")
    main(sys.argv[1])
