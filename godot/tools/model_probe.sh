#!/usr/bin/env bash
## model_probe.sh — what the game paints a character model with (2026-12-22).
## Runs tools/model_probe.tscn (a short window opens and closes) and prints,
## per model: what the FILE carries, what the IMPORT gives the game, what the
## PORTRAIT draws with. Changes nothing.
##
##   bash godot/tools/model_probe.sh graciela_ramos sam_miller alberto
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
GODOT=()
if [ -n "${GODOT_BIN:-}" ]; then GODOT=("$GODOT_BIN"); fi
if [ "${#GODOT[@]}" -eq 0 ]; then
	for pid in $(pgrep -i godot 2>/dev/null); do
		exe="$(readlink -f "/proc/$pid/exe" 2>/dev/null || true)"
		case "$(basename "${exe:-}")" in [Gg]odot*) [ -x "$exe" ] && { GODOT=("$exe"); break; } ;; esac
	done
fi
if [ "${#GODOT[@]}" -eq 0 ]; then
	for c in godot4 godot godot4.6 godot-4; do command -v "$c" >/dev/null 2>&1 && { GODOT=("$c"); break; }; done
fi
if [ "${#GODOT[@]}" -eq 0 ]; then
	for f in "$HOME"/.local/share/Steam/steamapps/common/Godot*/[Gg]odot*64* "$HOME"/Downloads/Godot_v4*x86_64 \
	         "$HOME"/Applications/Godot_v4*x86_64 "$HOME"/.local/bin/Godot_v4*x86_64; do
		[ -f "$f" ] && [ -x "$f" ] && { GODOT=("$f"); break; }
	done
fi
if [ "${#GODOT[@]}" -eq 0 ] && command -v flatpak >/dev/null 2>&1 && flatpak info org.godotengine.Godot >/dev/null 2>&1; then
	GODOT=(flatpak run org.godotengine.Godot)
fi
if [ "${#GODOT[@]}" -eq 0 ]; then
	echo "model_probe: no Godot found (open the Godot editor once, or GODOT_BIN=/path/to/godot)" >&2; exit 1
fi
"${GODOT[@]}" --path "$ROOT/godot" res://tools/model_probe.tscn -- "$@" 2>&1 | grep -E "MODEL_PROBE|──|^   (FILE|IMPORT|PORTRAIT|no file)" || true
git -C "$ROOT" checkout -q -- godot/project.godot 2>/dev/null || true
