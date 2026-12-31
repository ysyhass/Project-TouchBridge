#!/system/bin/sh
# OneOS session diagnostics (2026-12-28): the kernel log, and a state snapshot plus a sync every 5 s.
# Started by oneos_switch.sh with the session log directory as its argument. Unbuffered: each
# kernel line goes to kmsg.log as the kernel prints it, and sync flushes the snapshot so a freeze
# does not lose what was written just before it.
LOGS="$1"
[ -n "$LOGS" ] && [ -d "$LOGS" ] || exit 0
echo "$(date) kernel log started (pid $$)" >> "$LOGS/kmsg_status.log"
cat /proc/kmsg >> "$LOGS/kmsg.log" 2>> "$LOGS/kmsg_status.log" &
while :; do
    sync
    {
        echo "== $(date) uptime $(cat /proc/uptime 2>/dev/null)"
        grep -E '^(MemFree|MemAvailable|SwapFree):' /proc/meminfo 2>/dev/null
        echo "load $(cat /proc/loadavg 2>/dev/null)"
        for z in /sys/class/thermal/thermal_zone*; do
            [ -f "$z/temp" ] && echo "$(basename "$z") $(cat "$z/type" 2>/dev/null) $(cat "$z/temp" 2>/dev/null)"
        done
    } >> "$LOGS/snapshot.log" 2>/dev/null
    sleep 5
done
