#!/system/bin/sh
# OneOS session diagnostics: the kernel log and a state snapshot, every 5 s.
# Started by oneos_switch.sh with the session log directory as $1. Stopped by return_to_oneui.sh at the return.
# Each log is capped at 32 MB (the newest 16 MB are kept), so a long session cannot fill the storage.
LOGS="$1"
[ -n "$LOGS" ] && [ -d "$LOGS" ] || exit 0
CAP=33554432
KEEP=16777216
echo "$(date) kernel log started (pid $$)" >> "$LOGS/kmsg_status.log"
cat /proc/kmsg >> "$LOGS/kmsg.log" 2>> "$LOGS/kmsg_status.log" &
KPID=$!
trap "kill $KPID 2>/dev/null; exit 0" TERM INT EXIT
cap() {
    f="$1"
    s=$(stat -c %s "$f" 2>/dev/null)
    [ -n "$s" ] && [ $s -gt $CAP ] || return 0
    tail -c $KEEP "$f" > "$f.cap" 2>/dev/null && cat "$f.cap" > "$f" 2>/dev/null
    rm -f "$f.cap"
    echo "$(date) $f capped (was $s bytes)" >> "$LOGS/kmsg_status.log"
}
while :; do
    sync
    {
        echo "== $(date) uptime $(cat /proc/uptime 2>/dev/null)"
        grep -E "^(MemFree|MemAvailable|SwapFree):" /proc/meminfo 2>/dev/null
        echo "load $(cat /proc/loadavg 2>/dev/null)"
        for z in /sys/class/thermal/thermal_zone*; do
            [ -f "$z/temp" ] && echo "$(basename "$z") $(cat "$z/type" 2>/dev/null) $(cat "$z/temp" 2>/dev/null)"
        done
    } >> "$LOGS/snapshot.log" 2>/dev/null
    cap "$LOGS/kmsg.log"
    cap "$LOGS/snapshot.log"
    sleep 5
done
