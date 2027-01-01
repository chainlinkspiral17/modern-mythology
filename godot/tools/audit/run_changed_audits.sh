#!/usr/bin/env bash
# THE SCOPED SUITE (2026-10-13). The user: "audit taking over an hour for
# simple fixes." run_all_audits.sh records every locale builder several
# times over (the marker sightline gate alone is ~40 min) — and a prompt
# edit in the Hero Studio roster, a portrait shader, a Drive script or a
# playbook cannot move a single box in any locale.
#
# This looks at what changed (commits not yet on the remote branch, plus
# the working tree) and:
#   · if EVERYTHING is in the light set below → runs the checks those files
#     can fail (Python compiles, JSON parses, GDScript passes gdparse +
#     gdinfer_check, shell scripts parse, .tscn syntax) — seconds;
#   · if ANYTHING else changed (a builder, a locale .tscn, chapter JSON,
#     Background3D / the director, audio, the audits themselves) → runs the
#     full run_all_audits.sh, unchanged.
#
#   bash godot/tools/audit/run_changed_audits.sh            # vs origin/claude/mythology-game-fiction-ji1t2g
#   (2026-10-25: was origin/claude/3d-locales-clean — 78 rooms behind the unified branch,
#    so the perf gate probed the whole world for a two-builder pass)
#   bash godot/tools/audit/run_changed_audits.sh <base>     # vs another ref
#   FULL=1 bash godot/tools/audit/run_changed_audits.sh     # always the whole suite
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../../.."
BASE="${1:-origin/claude/mythology-game-fiction-ji1t2g}"

# Files no audit in run_all_audits.sh reads to judge the world's geometry,
# cameras, story wiring or audio: tools, the portrait + hero-art runtime,
# docs. Anything not matched here sends the run to the full suite.
LIGHT='^(godot/(scripts|tools|resources/scenes|resources/games)/gauntlet(_room)?/[^/]*|godot/scenes/games/gauntlet_room/[^/]*|godot/tools/splat/files/[^/]*\.json|godot/tools/meshy_[^/]*|godot/tools/space\.py|godot/tools/audit/space_test\.py|godot/tools/hero_art_priority\.py|godot/tools/meshy_roster\.json|godot/tools/hero_uploader/.*|godot/tools/drive_[^/]*|godot/tools/audit/drive_(write_audit|guard_test)\.py|godot/tools/[^/]*\.sh|godot/tools/Portrait[^/]*|godot/tools/(VN|Vn)[^/]*|godot/tools/ArtReview[^/]*|godot/tools/PerfProbe\.gd|godot/tools/ScreenProbe\.(gd|tscn)|godot/autoload/(Settings|ScreenMgr)\.gd|godot/scenes/menu/(SettingsOverlay|MusicPlayerOverlay|SaveSlotOverlay)\.gd|godot/scenes/game/(DialogueBox|ChoiceMenu)\.gd|godot/scenes/previz/Previz\.gd|godot/tools/audit/window_api_audit\.py|godot/tools/lambda_capture_check\.py|godot/tools/(voice_ages\.py|elevenlabs_render\.py|ages\.json|merge_user_work\.py|voice_studio\.html|voice_in_game\.py|sound_survey\.py|manuscript_pictures\.py)|godot/tools/audit/ages_audit\.py|godot/tools/audit/prop_budget_audit\.py|godot/tools/blender/slim_model(_test)?\.py|godot/tools/portraits/.*|godot/scripts/vn/(Portrait3D|HeroArt)\.gd|godot/scripts/HeroProp\.gd|godot/scripts/vn/ArtMask\.gd|godot/tools/audit/(empty_frame_audit|portrait_side_audit)\.py|godot/resources/vn/portrait_sides\.json|godot/assets/shaders/portrait_[^/]*|godot/assets/art/hero/README\.md|godot/tools/audit/run_changed_audits\.sh|lore/manuscripts/[^/]+/pictures\.json|.*\.md|\.gitignore)$'

# the Drive gates run on EVERY change, light or not (2026-10-13)
python3 godot/tools/audit/drive_write_audit.py || { echo "EXIT 1"; exit 1; }
python3 godot/tools/audit/drive_guard_test.py | tail -1
python3 godot/tools/audit/drive_guard_test.py >/dev/null || { echo "EXIT 1"; exit 1; }
# and FREE SPACE never clears a picture the Drive doesn't hold whole (2026-12-25)
SPOUT="$(python3 godot/tools/audit/space_test.py 2>&1)" || { echo "$SPOUT" | grep "FAIL\|Error"; echo "EXIT 1"; exit 1; }
echo "$SPOUT" | tail -1

# the window gate runs on EVERY change too (2026-11-09, the user: "Ultrawide
# setting isn't taking, still."): a size / mode set on the DisplayServer
# directly leaves the game at its old size inside the new window
python3 godot/tools/audit/window_api_audit.py || { echo "EXIT 1"; exit 1; }
# and no lambda writes a captured local, anywhere (the APPLY button that
# always applied 720p)
python3 godot/tools/lambda_capture_check.py | tail -1
python3 godot/tools/lambda_capture_check.py >/dev/null || { python3 godot/tools/lambda_capture_check.py | grep CAPTURE; echo "EXIT 1"; exit 1; }

# and Hero Studio's ANGLES page opens with saved paintings in place (2026-12-24:
# "angles not loading": a name used in one file and defined in another)
python3 godot/tools/audit/angles_page_audit.py || { echo "EXIT 1"; exit 1; }

# the hand-directed flanks name real views
python3 godot/tools/audit/portrait_side_audit.py --check || { echo "EXIT 1"; exit 1; }
# no installed model is in shards (2026-11-10, the riverboat: 10,000 triangles
# in 2,884 loose pieces sat in the game for two weeks because a triangle
# count was the only gate). Reads the .glb files; none on this machine = pass.
python3 godot/tools/meshy_integrity.py --gate | tail -1
python3 godot/tools/meshy_integrity.py --gate >/dev/null || { python3 godot/tools/meshy_integrity.py --gate | grep "✗"; echo "EXIT 1"; exit 1; }

CHANGED="$( { git diff --name-only "$BASE"...HEAD 2>/dev/null; git diff --name-only; git diff --name-only --cached;
              git ls-files --others --exclude-standard; } | sort -u | grep -v '^$' )"
if [ -z "$CHANGED" ]; then
    echo "nothing changed against $BASE"; echo "EXIT 0"; exit 0
fi
# PERF GATE (2026-10-16): a room whose builder / scene / GLB changed is
# re-measured (tools/PerfProbe.gd) and may not draw more than its cap — see
# perf_gate.py. Without Godot it notes the rooms and passes.
python3 godot/tools/audit/perf_gate.py --changed "$BASE" || { echo "EXIT 1"; exit 1; }
# CHOICE GATE (2026-11-10, the user: "making choices in the menu still breaks
# the game"): every choice in the game laid out and its first and last
# option clicked (tools/VnChoiceProbe) when the menu or a scene changed.
# Needs Godot, as the perf gate does; without it, it notes that and passes.
if echo "$CHANGED" | grep -Eq 'godot/scenes/game/ChoiceMenu\.gd|godot/resources/scenes/|godot/tools/VnChoiceProbe'; then
    if [ -n "${GODOT_BIN:-}" ]; then
        CP_OUT="$("$GODOT_BIN" --headless --path godot res://tools/VnChoiceProbe.tscn 2>/dev/null | grep -E "✗|VnChoiceProbe\]" || true)"
        echo "$CP_OUT" | tail -1
        echo "$CP_OUT" | grep -q " 0 finding(s)" || { echo "$CP_OUT" | grep "✗" | head -20; echo "EXIT 1"; exit 1; }
    else
        echo "choice gate · no GODOT_BIN: not run (godot --headless --path godot res://tools/VnChoiceProbe.tscn)"
    fi
fi
# MENU GATE (2026-11-10): the pause menu and the options worked with a real
# mouse over a line of the story (tools/VnMenuFlowProbe) — the options opened
# UNDER the pause menu and Escape left them over a running story.
if echo "$CHANGED" | grep -Eq 'godot/scenes/menu/(SettingsOverlay|MusicPlayerOverlay|SaveSlotOverlay|MainMenu)\.gd|godot/scenes/game/(InGameMenu|GameEngine|HudBar)\.gd|godot/tools/VnMenuFlowProbe'; then
    if [ -n "${GODOT_BIN:-}" ]; then
        MF_OUT="$("$GODOT_BIN" --headless --path godot res://tools/VnMenuFlowProbe.tscn 2>/dev/null | grep -E "✗|VnMenuFlowProbe\]" || true)"
        echo "$MF_OUT" | tail -1
        echo "$MF_OUT" | grep -q "\] 0 finding(s)" || { echo "$MF_OUT" | grep "✗" | head -20; echo "EXIT 1"; exit 1; }
        MM_OUT="$("$GODOT_BIN" --headless --path godot res://tools/VnMenuFlowProbe.tscn -- --main 1 2>/dev/null | grep -E "✗|VnMenuFlowProbe\]" || true)"
        echo "$MM_OUT" | tail -1
        echo "$MM_OUT" | grep -q " 0 finding(s)" || { echo "$MM_OUT" | grep "✗" | head -20; echo "EXIT 1"; exit 1; }
    else
        echo "menu gate · no GODOT_BIN: not run (godot --headless --path godot res://tools/VnMenuFlowProbe.tscn)"
    fi
fi
# MOOD LIGHTS GATE (2026-12-17, pass 736): from pass 188 to pass 735 no mood
# moved a light in any frame a tool rendered (MoodCycler looked under
# current_scene; the tools put the game under the root). A day/night room is
# loaded where the tools put it and `night` must switch its suns off.
if echo "$CHANGED" | grep -Eq 'godot/scripts/MoodCycler\.gd|godot/scripts/vn/(Background3D|VnDirector)\.gd|godot/tools/(MoodLightsGate|VnLineShot|VnAutoTrace)'; then
    if [ -n "${GODOT_BIN:-}" ]; then
        ML_OUT="$("$GODOT_BIN" --headless --path godot res://tools/MoodLightsGate.tscn 2>/dev/null | grep -E "✗|MoodLightsGate\]" || true)"
        echo "$ML_OUT" | tail -1
        echo "$ML_OUT" | grep -q " 0 finding(s)" || { echo "$ML_OUT" | grep "✗" | head -20; echo "EXIT 1"; exit 1; }
    else
        echo "mood lights gate · no GODOT_BIN: not run (godot --headless --path godot res://tools/MoodLightsGate.tscn)"
    fi
fi
# BED GATE (2026-12-18): every room tone played at -80 dB for five months and
# no gate could see it, because none listened. When the mix's code or tables
# change, a passage is played headless and each bus's peak read: the room
# tone and the weather must be heard, and neither as loud as a voice
# (bed_alive_audit.py). Needs Godot and the bed files; without either it
# says so and passes.
if echo "$CHANGED" | grep -Eq 'godot/autoload/(AudioMgr|SFXBank|Settings)\.gd|godot/scenes/game/GameEngine\.gd|godot/resources/audio/|godot/tools/VnAutoTrace|godot/tools/audit/bed_alive_audit'; then
    python3 godot/tools/audit/bed_alive_audit.py || { echo "EXIT 1"; exit 1; }
fi
HEAVY="$(echo "$CHANGED" | grep -Ev "$LIGHT" || true)"
if [ -n "${FULL:-}" ] || [ -n "$HEAVY" ]; then
    [ -n "$HEAVY" ] && { echo "full suite — these can move the world:"; echo "$HEAVY" | head -20 | sed 's/^/   /'; }
    # (2026-10-24, pass 173) a pass that moved a locale's geometry or cameras
    # re-checks that locale's shot markers before the long suite: five frames
    # authored for old plans had walked into furniture unnoticed.
    LOCS="$(echo "$CHANGED" | grep -Eo 'godot/(scenes/locales/|tools/blender/locales/build_)[a-z0-9_]+\.(tscn|py)$' | sed -E 's#.*/(build_)?([a-z0-9_]+)\.(tscn|py)$#\2#' | sort -u | tr '\n' ' ')"
    if [ -n "$LOCS" ]; then
        echo "shot markers of the changed locale(s): $LOCS"
        python3 godot/tools/audit/marker_aim_audit.py $LOCS 2>/dev/null | tail -1
        python3 godot/tools/audit/marker_aim_audit.py $LOCS >/dev/null 2>&1 || { echo "   FAIL marker_aim_audit $LOCS"; exit 1; }
        python3 godot/tools/audit/vantage_obstruction_audit.py --markers $LOCS 2>/dev/null | tail -1
        python3 godot/tools/audit/vantage_obstruction_audit.py --markers $LOCS >/dev/null 2>&1 || { echo "   FAIL vantage_obstruction_audit --markers $LOCS"; exit 1; }
    fi
    bash godot/tools/audit/run_all_audits.sh
    exit $?
fi

echo "scoped checks — $(echo "$CHANGED" | wc -l | tr -d ' ') changed file(s), none of them geometry, cameras, story or audio:"
FAIL=0
while IFS= read -r f; do
    [ -f "$f" ] || continue                       # deleted
    case "$f" in
        *.py)   python3 -m py_compile "$f" 2>&1 && echo "   ok  py   $f" || { echo "   FAIL py   $f"; FAIL=1; } ;;
        *.json) python3 -c "import json,sys; json.load(open(sys.argv[1]))" "$f" 2>&1 && echo "   ok  json $f" || { echo "   FAIL json $f"; FAIL=1; } ;;
        *.sh)   bash -n "$f" 2>&1 && echo "   ok  sh   $f" || { echo "   FAIL sh   $f"; FAIL=1; } ;;
        *.gd)   { gdparse "$f" >/dev/null && python3 godot/tools/gdinfer_check.py "$f" | grep -q " 0 suspect" \
                      && python3 godot/tools/lambda_capture_check.py "$f" >/dev/null; } \
                    && echo "   ok  gd   $f" || { echo "   FAIL gd   $f (gdparse / gdinfer_check / lambda_capture_check)"; FAIL=1; } ;;
        *.tscn) python3 godot/tools/audit/tscn_syntax_audit.py >/dev/null 2>&1 \
                    && echo "   ok  tscn $f" || { echo "   FAIL tscn $f (tscn_syntax_audit)"; FAIL=1; } ;;
        *)      echo "   --  $f" ;;
    esac
done <<< "$CHANGED"
# the age ledger and the roster must agree (2026-10-16)
if echo "$CHANGED" | grep -q "ages.json\|meshy_roster.json\|ages_audit.py"; then
    python3 godot/tools/audit/ages_audit.py | tail -1
    python3 godot/tools/audit/ages_audit.py >/dev/null && echo "   ok  age ledger agrees with the roster" || { echo "   FAIL age ledger (ages_audit.py)"; FAIL=1; }
fi
# the props' budgets: entries, tiers, each set's video memory (2026-10-27)
if echo "$CHANGED" | grep -q "meshy_roster.json\|meshy_pipeline.py\|prop_budget_audit.py"; then
    python3 godot/tools/audit/prop_budget_audit.py | tail -1
    python3 godot/tools/audit/prop_budget_audit.py >/dev/null && echo "   ok  prop budgets" || { echo "   FAIL prop budgets (prop_budget_audit.py)"; FAIL=1; }
fi
# the roster must still load through the pipeline's own validator
if echo "$CHANGED" | grep -q "meshy_roster.json\|meshy_pipeline.py"; then
    python3 -c "import sys; sys.path.insert(0,'godot/tools'); import meshy_pipeline as M; M.load_roster()" \
        && echo "   ok  roster loads (meshy_pipeline.load_roster)" || { echo "   FAIL roster"; FAIL=1; }
fi
echo "EXIT $FAIL"
exit $FAIL
