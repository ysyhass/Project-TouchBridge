#!/bin/sh
# Turn TrickyStore off in a RisingOS overlay set by patching only its services_patched.jar.
# Runs the two TrickyStore patchers in turn with scripts/patch-built-jar.sh, copies the result over the
# set jar, and updates that one line of app-android/packages/risingos.sha256. Nothing else in the set
# is rebuilt, and the guard patches on the rest of services_patched.jar are kept as they are.
#
# Usage: scripts/patch-risingos-trickystore.sh [overlay set folder]
#   default folder: out/overlays_risingos_fast. PINS overrides the pin file (for tests).
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
SET=$1
[ -n "$SET" ] || SET="$ROOT/out/overlays_risingos_fast"
JAR="$SET/services_patched.jar"
PINS=${PINS:-$ROOT/app-android/packages/risingos.sha256}
[ -f "$JAR" ] || { echo "no services_patched.jar in $SET" >&2; exit 1; }
W=$(mktemp -d)
trap "rm -rf $W" EXIT
sh "$ROOT/scripts/patch-built-jar.sh" "$JAR" "$ROOT/switcher/patches/guest_no_trickystore_start.py" "$W/step1.jar"
sh "$ROOT/scripts/patch-built-jar.sh" "$W/step1.jar" "$ROOT/switcher/patches/guest_no_duckrkp_master.py" "$W/step2.jar"
cp "$W/step2.jar" "$JAR"
sha256sum "$JAR" > "$W/jar.sha"
NEW=$(cut -d " " -f 1 "$W/jar.sha")
sed -i "s/^[0-9a-f]* *services_patched.jar$/$NEW  services_patched.jar/" "$PINS"
grep "services_patched.jar" "$PINS"
GS="$SET/guards.txt"
if [ -f "$GS" ]; then
    sed -i "s/^[0-9a-f]* *services_patched.jar$/$NEW  services_patched.jar/" "$GS"
    sha256sum "$GS" > "$W/guards.sha"
    GNEW=$(cut -d " " -f 1 "$W/guards.sha")
    sed -i "s/^[0-9a-f]* *guards.txt$/$GNEW  guards.txt/" "$PINS"
fi
echo "updated services_patched.jar in $SET and its pin; the rest of the set is unchanged"
