"""Stop TrickyStoreService from starting in the guest.

RisingOS (Android 17) ships TrickyStore inside services.jar. Its only start call is
AxSpoofManager.enableSpoofing(), which calls TrickyStoreService.getInstance().initialize().
That loads the keyboxes the guest imported. Those keyboxes are revoked, so every attestation
fails, basic integrity included.

This removes those two calls and leaves everything else in AxSpoofManager as it is. Other code reads
static fields from TrickyStoreService, which need no instance, so they keep working.

Exactly one call site must match, or the script stops rather than half-patch it.

Usage: guest_no_trickystore_start.py SMALI_ROOT_DIR
Prints the smali_* directory it changed, or nothing when the build has no AxSpoofManager.
"""
import os
import sys

SUFFIX = os.path.join("com", "android", "server", "spoof", "AxSpoofManager.smali")
CLS = "Lcom/android/server/spoof/AxSpoofManager;"
TS = "Landroid/security/trickystore/TrickyStoreService;"
NL = chr(10)
OLD = NL.join(["    invoke-static {}, " + TS + "->getInstance()" + TS, "", "    move-result-object v0", "", "    invoke-virtual {v0}, " + TS + "->initialize()V"])
NEW = "    # OneOS: TrickyStoreService is not started in the guest (guest_no_trickystore_start.py)"

def main(root):
    hits = [os.path.join(d, f) for d, _, fs in os.walk(root) for f in fs if os.path.join(d, f).endswith(os.sep + SUFFIX)]
    if len(hits) != 1:
        sys.exit("expected one AxSpoofManager.smali, found " + str(len(hits)))
    path = hits[0]
    rel = os.path.relpath(path, root)
    with open(path) as f:
        text = f.read()
    if CLS not in text:
        sys.exit(rel + ": not " + CLS)
    if "OneOS: TrickyStoreService is not started" in text:
        sys.exit(rel + ": already patched")
    n = text.count(OLD)
    if n != 1:
        sys.exit(rel + ": expected one TrickyStoreService start, found " + str(n) + "; not patched")
    with open(path, "w") as f:
        f.write(text.replace(OLD, NEW))
    print(rel + ": enableSpoofing no longer starts TrickyStoreService", file=sys.stderr)
    print(rel.split(os.sep)[0])

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: guest_no_trickystore_start.py SMALI_ROOT_DIR")
    main(sys.argv[1])
