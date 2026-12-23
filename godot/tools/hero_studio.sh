#!/usr/bin/env bash
# HERO STUDIO in one command (2026-10-13): ends any Studio still running
# (an old copy holds the port and serves stale code), starts a fresh one and
# opens it in the browser.
#
# (2026-12-22, the Steam Machine: "I have to manually start up hero studio,
# then it says ... Hero Studio is NOT running") the Studio ran in the terminal
# that started it: closing that terminal, Ctrl-C, or using the terminal for the
# next command ended it, and the page said NOT running. It now runs in the
# BACKGROUND: the command returns, and the Studio keeps running until the
# page's QUIT button, `python3 godot/tools/meshy_pipeline.py stop`, or a
# restart with this same command. What it prints goes to a log file, and the
# start is checked: if it did not come up, the log's last lines are shown.
#
#   bash godot/tools/hero_studio.sh                # background (the default)
#   bash godot/tools/hero_studio.sh --foreground   # in this terminal, as before
set -uo pipefail
cd "$(dirname "$0")/../.."
FG=0
ARGS=()
for a in "$@"; do
	case "$a" in
		--foreground|-f) FG=1 ;;
		*) ARGS+=("$a") ;;
	esac
done
python3 godot/tools/meshy_pipeline.py stop
if [ "$FG" = 1 ]; then
	exec python3 godot/tools/meshy_pipeline.py serve "${ARGS[@]}"
fi
LOG="${XDG_CACHE_HOME:-$HOME/.cache}/hero_studio.log"
mkdir -p "$(dirname "$LOG")"
if command -v setsid >/dev/null 2>&1; then
	setsid nohup python3 godot/tools/meshy_pipeline.py serve "${ARGS[@]}" >"$LOG" 2>&1 </dev/null &
else
	nohup python3 godot/tools/meshy_pipeline.py serve "${ARGS[@]}" >"$LOG" 2>&1 </dev/null &
fi
PID=$!
for _ in $(seq 1 30); do
	grep -q "OK  the page is up\|!! The Studio\|Traceback\|cannot start" "$LOG" 2>/dev/null && break
	kill -0 "$PID" 2>/dev/null || break
	sleep 0.5
done
if grep -q "OK  the page is up" "$LOG" 2>/dev/null; then
	grep -E "Hero Studio  →|Port .* is busy|keys:|OK  the page|opened it|no browser" "$LOG"
	echo ""
	echo "Hero Studio is running in the background — this terminal is free, and closing it does not stop the Studio."
	echo "Stop it: the page's QUIT button, or  python3 godot/tools/meshy_pipeline.py stop"
	echo "Its log: $LOG"
else
	echo "!! Hero Studio did not come up. The last lines of its log ($LOG):"
	tail -25 "$LOG" 2>/dev/null | sed 's/^/   /'
	echo "!! Send Claude the lines above."
	exit 1
fi
