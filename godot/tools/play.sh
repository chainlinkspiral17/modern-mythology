#!/usr/bin/env bash
## Play the game in its OWN window, straight from the checkout (2026-11-08).
##
## (2026-11-09, the user: "give me a copy paste that opens a game that
## works.") With no argument it opens FULLSCREEN, the story filling a wide
## screen: the window mode is passed to the game itself (`-- --screen …`,
## read by Settings), so the launch does not depend on what was saved or on
## the Godot editor.
##
##   bash godot/tools/play.sh                # fullscreen, the screen's own size
##   bash godot/tools/play.sh ultrawide      # 3440x1440 (fullscreen on a 3440x1440 screen)
##   bash godot/tools/play.sh 1080p          # 720p | 900p | 1080p | 1440p: a window
##   bash godot/tools/play.sh saved          # whatever Settings last saved
##   bash godot/tools/play.sh hands          # straight into THE HANDS ROOM (2027-01-01): one person, every basic move of the hands, to be walked round
##   bash godot/tools/play.sh speed          # not the game: how fast the prologue's street runs here (2026-12-28), about two minutes, then the numbers for each choice of Settings, 3D DETAIL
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
	echo "       or: GODOT_BIN=/path/to/godot bash godot/tools/play.sh" >&2
	exit 1
fi

MODE="${1:-fullscreen}"
GAME_ARGS=()
case "$MODE" in
	fullscreen|wide)                    GAME_ARGS=(--screen fullscreen) ;;
	ultrawide|720p|900p|1080p|1440p)    GAME_ARGS=(--screen "$MODE") ;;
	saved)                              ;;
	speed)                              ;;
	hands)                              GAME_ARGS=(--screen fullscreen) ;;
	*) echo "usage: play.sh [fullscreen | ultrawide | 1440p | 1080p | 900p | 720p | saved | hands | speed]" >&2; exit 1 ;;
esac

echo "· Godot: ${GODOT[*]}"
# (2026-11-10) WHICH BUILD: say what this checkout is before it runs, and say
# so loudly when a pull did not land — a merge left half-done, files in
# conflict, or commits on the server this checkout does not have. A fix that
# is not on the machine looks exactly like a fix that did not work.
if command -v git >/dev/null 2>&1 && git -C "$ROOT" rev-parse --git-dir >/dev/null 2>&1; then
	BR="$(git -C "$ROOT" rev-parse --abbrev-ref HEAD 2>/dev/null)"      # the branch this checkout is on
	case "$BR" in ""|HEAD) BR="claude/mythology-game-fiction-ji1t2g" ;; esac
	echo "· build: $(git -C "$ROOT" log -1 --format='%h  %cd  %s' --date=format:'%m-%d %H:%M' 2>/dev/null)"
	if [ -f "$(git -C "$ROOT" rev-parse --git-dir)/MERGE_HEAD" ] || [ -n "$(git -C "$ROOT" diff --name-only --diff-filter=U 2>/dev/null)" ]; then
		echo ""
		echo "  !! THE LAST PULL DID NOT FINISH — this is NOT the new version. Files in conflict:"
		git -C "$ROOT" diff --name-only --diff-filter=U 2>/dev/null | sed 's/^/       /'
		echo "  !! Send Claude these lines."
		echo ""
	fi
	if timeout 12 git -C "$ROOT" fetch -q origin "$BR" 2>/dev/null; then
		BEHIND="$(git -C "$ROOT" rev-list --count "HEAD..origin/$BR" 2>/dev/null || echo 0)"
		if [ "${BEHIND:-0}" -gt 0 ]; then
			echo ""
			echo "  !! THIS CHECKOUT IS $BEHIND COMMIT(S) BEHIND — the newest fixes are not in the game you are about to see."
			echo "  !! Newest on the server: $(git -C "$ROOT" log -1 --format='%h  %s' "origin/$BR" 2>/dev/null)"
			echo ""
		else
			echo "· up to date with the server"
		fi
	fi
fi
# (2026-12-26) what a staged chapter needs and git doesn't hold (its moving
# figures, its painted rooms): copied from the Drive once, before Godot reads
# the models in. Without them the chapter plays the way it did before.
if command -v python3 >/dev/null 2>&1; then
	python3 "$ROOT/godot/tools/splat/chapter_files.py" || echo "  !! some of a chapter's files did not come (the lines above say why) — send Claude those lines"
fi
# (2026-12-28) the speed test needs the street's own files and nothing else
if [ "$MODE" = speed ]; then exec "${GODOT[@]}" --path "$ROOT/godot" --fullscreen res://tools/StreetSpeed.tscn; fi
# (2026-12-22) every model wears its OWN pictures: Godot extracts a model's
# maps once and never replaces them, so a re-cut, re-made or pulled model kept
# the first maps it was given (white or scrambled on a new model). This
# rewrites any map that is not the GLB's own and leaves the mark below.
if command -v python3 >/dev/null 2>&1; then
	python3 "$ROOT/godot/tools/meshy_pipeline.py" maps --quiet || echo "  !! the model-picture check failed (the lines above say why) — send Claude those lines"
fi
# (2026-11-10) Godot plays a model from its import cache, not from the .glb:
# a model the pipeline just re-cut (`meshy_pipeline.py slim` leaves this
# mark) is re-imported first, or the game would show the old one.
# (2026-12-22) twice: a pass that re-imports a model's maps can leave the
# model itself for the next pass (measured: a re-cut GLB whose four maps
# re-imported was still the old scene after one pass).
if [ -f "$ROOT/godot/.godot/models_changed" ]; then
	echo "· models changed on disk: re-importing first (a few minutes) …"
	"${GODOT[@]}" --headless --path "$ROOT/godot" --import >/dev/null 2>&1 || true
	"${GODOT[@]}" --headless --path "$ROOT/godot" --import >/dev/null 2>&1 || true
	rm -f "$ROOT/godot/.godot/models_changed"
fi
# (2026-12-24) the painted places: Andy's paintings are never in git, so the
# files the game shows them from are made here, from the paintings on this
# machine or on the Drive. A place that can't be made is left out of the game.
if command -v python3 >/dev/null 2>&1; then
	MM_GODOT="$(printf '%s\n' "${GODOT[@]}")" python3 "$ROOT/godot/tools/splat/build_packs.py" || echo "  !! the painted places were not checked (the lines above say why) — the game starts without them; send Claude those lines"
fi
# (2026-12-25) the temp music: audio is never in git, so a track a pull has just
# given a scene is brought from the Drive here, once (a read, by file id). A
# track that can't be brought leaves its scene with the music it had.
if command -v python3 >/dev/null 2>&1; then
	python3 "$ROOT/godot/tools/music_pd_pull.py" --play || echo "  !! some music did not come from the Drive (the lines above say why) — send Claude those lines"
fi
if [ "$MODE" = hands ]; then exec "${GODOT[@]}" --path "$ROOT/godot" res://scenes/vn/HandsRoom.tscn -- "${GAME_ARGS[@]}"; fi
echo "· screen: $MODE   (lines starting [ScreenMgr] below say what the window is doing)"
if [ "${#GAME_ARGS[@]}" -gt 0 ]; then
	exec "${GODOT[@]}" --path "$ROOT/godot" -- "${GAME_ARGS[@]}"
fi
exec "${GODOT[@]}" --path "$ROOT/godot"
