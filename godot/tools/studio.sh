#!/usr/bin/env bash
## The splat studio: walk a painted place, point, mark what it needs (2026-12-24).
##   bash godot/tools/studio.sh [diner|cathedral]
##
## Finds Godot: GODOT_BIN, the Godot editor that is running now, godot4 /
## godot on PATH, the Steam install, a Godot_v4* download in the usual
## folders, or the Flatpak org.godotengine.Godot.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"

GODOT=()
find_godot() {
	if [ -n "${GODOT_BIN:-}" ] && { [ -x "$GODOT_BIN" ] || command -v "$GODOT_BIN" >/dev/null 2>&1; }; then
		GODOT=("$GODOT_BIN"); return
	fi
	# the editor that is open right now knows where Godot lives
	local pid exe
	for pid in $(pgrep -i godot 2>/dev/null); do
		exe="$(readlink -f "/proc/$pid/exe" 2>/dev/null || true)"
		case "$(basename "${exe:-}")" in
			[Gg]odot*) [ -x "$exe" ] && { GODOT=("$exe"); return; } ;;
		esac
	done
	local c
	for c in godot4 godot godot4.7 godot4.6 godot-4; do
		if command -v "$c" >/dev/null 2>&1; then GODOT=("$c"); return; fi
	done
	local f
	for f in \
		"$HOME/.local/share/Steam/steamapps/common/Godot Engine/godot.x11.opt.tools.64" \
		"$HOME/.steam/steam/steamapps/common/Godot Engine/godot.x11.opt.tools.64" \
		"$HOME"/.local/share/Steam/steamapps/common/Godot*/[Gg]odot*64* \
		"$HOME"/Downloads/Godot_v4*x86_64 "$HOME"/Downloads/*/Godot_v4*x86_64 \
		"$HOME"/Applications/Godot_v4*x86_64 "$HOME"/Applications/Godot*.AppImage \
		"$HOME"/Desktop/Godot_v4*x86_64 "$HOME"/.local/bin/Godot_v4*x86_64 "$HOME"/Godot_v4*x86_64; do
		if [ -f "$f" ] && [ -x "$f" ]; then GODOT=("$f"); return; fi
	done
	if command -v flatpak >/dev/null 2>&1 && flatpak info org.godotengine.Godot >/dev/null 2>&1; then
		GODOT=(flatpak run org.godotengine.Godot); return
	fi
}

find_godot
if [ "${#GODOT[@]}" -eq 0 ]; then
	echo "error: no Godot found. Open the Godot editor once and run this again (it uses the running editor's Godot)," >&2
	echo "       or: GODOT_BIN=/path/to/godot bash godot/tools/studio.sh" >&2
	exit 1
fi

PLACE="${1:-diner}"
exec "${GODOT[@]}" --path "$ROOT/godot" --fullscreen res://tools/SplatStudio.tscn -- --place "$PLACE"
