#!/usr/bin/env bash
# Run every audit tool in this directory and print the summary
# line from each. Zero-issue means the map is clean for that
# audit dimension.
set -e
cd "$(dirname "${BASH_SOURCE[0]}")"

# ── Drive gates (2026-10-13 · the user: "I want nothing more going to a
# public shared folder. Very serious.") — first, and in every run: no
# rclone write outside drive_guard.py, and every way past the guard is
# refused (shared drive, root_folder_id, env overrides, an ownerless
# folder, another remote, a changed owner). Nonzero fails.
# (pass 381) every gate header carries the suite's elapsed seconds, so a
# gate that has grown slow shows in the log (one had grown from a few
# minutes to forty without anyone seeing which).
echo "── drive_write_audit.py ── t+${SECONDS}s"
python3 drive_write_audit.py || exit 1
echo "── drive_guard_test.py ── t+${SECONDS}s"
python3 drive_guard_test.py | tail -1; python3 drive_guard_test.py >/dev/null || exit 1
# FREE SPACE never clears a picture the Drive doesn't hold whole (2026-12-25)
echo "── space_test.py ── t+${SECONDS}s"
SPOUT="$(python3 space_test.py 2>&1)" || { echo "$SPOUT" | grep "FAIL\|Error"; exit 1; }
echo "$SPOUT" | tail -1
# (2026-11-09) every gate below DEFERS its failure to the end: the suite
# used to stop at the first one, and the gates after it never ran — a
# roster that the Hero Studio loader rejects went out behind a failing
# ambient gate that way. Only the Drive gates above stop the run.
DEFERRED=""
echo ""
for f in audit_*.py; do
    echo "── $f ── t+${SECONDS}s"
    python3 "$f" 2>/dev/null | tail -2
    echo ""
done

echo "── locale_geometry_audit.py ── t+${SECONDS}s"
python3 locale_geometry_audit.py 2>/dev/null | tail -2
echo ""

# ── Shot-cue coverage (2026-08-12 · gated 2026-09-11) ──────────
# A cue that names an object the locale has no marker for used to punch
# the lens into a wall; since 2026-08-12 the director substitutes, but a
# blind cue still means the frame is not the one the line asked for.
# Reached ZERO on 2026-09-11 (1532 object cues across 123 presets) by
# authoring the missing markers and retargeting the cues whose object
# does not exist — a knock at a window the cell does not have is a knock
# on the wall. Nonzero fails.
echo "── shot_marker_audit.py ── t+${SECONDS}s"
BOUT="$(python3 shot_marker_audit.py 2>/dev/null)" || true
echo "$BOUT" | tail -2
BN="$(echo "$BOUT" | tail -1 | grep -oE "^[0-9]+ blind" | grep -oE "^[0-9]+")"
if [ "${BN:-999}" -gt 0 ]; then
    echo "$BOUT" | grep "^==\|x  shot_"
    echo "REGRESSION  $BN blind object cue(s) (ceiling 0)"; DEFERRED="$DEFERRED shot_marker_audit"; fi
echo ""

# ── Preset-vantage gate (2026-08-11) ───────────────────────────
# Every Background3D camera preset must SEE its locale's geometry
# (the graustark_ruins preset stood 350m from all four chapters'
# staging and every one rendered flat brown). Nonzero exit fails.
echo "── preset_vantage_audit.py ── t+${SECONDS}s"
# Captured (not piped) so a nonzero exit fails the suite under set -e.
VOUT="$(python3 preset_vantage_audit.py 2>/dev/null)" || {
    echo "$VOUT" | grep -v "^\[" || true; DEFERRED="$DEFERRED preset_vantage_audit"; }
echo "$VOUT" | grep -v "^\[" | tail -2
echo ""

# ── Marker-aim gate (2026-08-19) ───────────────────────────────
# Every vn_shot marker is a CAMERA POSE (VnDirector assigns its
# global_transform to the camera; forward is −Z). A wave of markers
# shipped facing 180° from their subjects. Nonzero exit fails.
echo "── marker_aim_audit.py ── t+${SECONDS}s"
# (2026-09-24: the exit status is captured BEFORE the grep filter —
# `$(audit | grep -v …) || {…}` took grep's status, so this gate could
# never fail and four misaims rode through suites 13 and 14)
AOUT="$(python3 marker_aim_audit.py 2>/dev/null)" && ARC=0 || ARC=$?
AOUT="$(echo "$AOUT" | grep -v "^\[")"   || true
if [ "$ARC" -ne 0 ]; then
    echo "$AOUT" | grep -E "MISAIM|misaim" || true; DEFERRED="$DEFERRED marker_aim_audit"; fi
echo "$AOUT" | tail -2
echo ""

# ── VN story gate (2026-08-30) ─────────────────────────────────
# Every directive in every chapter must RESOLVE: bg presets, CG
# paths, jump targets, moods, beats, panels, bgm/sfx files. The
# engine degrades gracefully on all of these, which is exactly why
# they rot unnoticed (ten chapters opened in silence for months —
# their bgm files never existed). Nonzero exit fails.
echo "── vn_story_audit.py ── t+${SECONDS}s"
# (2026-10-30) A MISSING ASSET is reported, not a stop: the .mp3 bgm are
# git-ignored (user-side files), and a fresh checkout never has them, so this
# step exited the suite before every gate below it — doorways, overlaps,
# obstruction, the dry-run — and 727 clips and a dry-run failure grew unseen
# for a month. Every other story problem still fails the suite.
SOUT="$(python3 vn_story_audit.py 2>/dev/null)" || {
    SREAL="$(echo "$SOUT" | grep "PROBLEM" | grep -v "file missing" || true)"
    if [ -n "$SREAL" ]; then echo "$SREAL"; DEFERRED="$DEFERRED vn_story_audit"; fi
    SMISS="$(echo "$SOUT" | grep -c "file missing" || true)"
    echo "$SMISS missing asset file(s), not a gate; the ones git does NOT ignore (to make):"
    echo "$SOUT" | grep "file missing" | sed -E 's/.*file missing: //' | sort -u | while read -r f; do
        (cd ../.. && git check-ignore -q "$f") || echo "   MISSING  $f"; done; }
echo "$SOUT" | tail -2
echo ""

# ── Blender dry-run gate (2026-09-24) ──────────────────────────
# Every builder runs its REAL kit code against a stand-in bpy. The
# recorder-based gates accept any arguments, so a builder that dies in
# Blender passed them all and left its GLB missing on the Deck
# (chillwave_interior and missing_link_exterior, since the twelfth
# support pass). Nonzero exit fails.
# ── Light-direction gate (2026-09-24) ─────────────────────────
# 32 key/sun/moon/overhead lights pointed UP (a copied Rx(+45) sign
# slip) and lit ceilings instead of floors. Nonzero exit fails.
# Doorways (2026-09-24, the user: "doorways obstructed or misaligned"):
# a GATE since 2026-09-25 — doors set into massings are hosted, not
# blocked; the last 30 real ones (a bench across a door, a lectern 3 cm
# inside the clearance, guest chairs at the office door, a display
# tower in the entry, an ice machine across room 1) were moved. Zero.
echo "── doorway_audit.py ── t+${SECONDS}s"
DWOUT="$(python3 doorway_audit.py 2>/dev/null)" || {
    echo "$DWOUT" | grep -E "^(BLOCKED|ADRIFT)" | head -20
    echo "REGRESSION  doorway_audit found a blocked or adrift door (ceiling 0)"; DEFERRED="$DEFERRED doorway_audit"; }
echo "$DWOUT" | tail -1
echo ""

echo "── light_direction_audit.py ── t+${SECONDS}s"
LOUT="$(python3 light_direction_audit.py 2>/dev/null)" || {
    echo "$LOUT" | grep -E "^(UPWARD|LEVEL)" || true; DEFERRED="$DEFERRED light_direction_audit"; }
echo "$LOUT" | tail -1
echo ""

echo "── fog_veil_audit.py ── t+${SECONDS}s"
FVOUT="$(python3 fog_veil_audit.py 2>/dev/null)" || {
    echo "$FVOUT" | grep -E "^(HEIGHT|NEAR)" || true; DEFERRED="$DEFERRED fog_veil_audit"; }
echo "$FVOUT" | tail -1
echo ""

echo "── blender_dryrun_audit.py ── t+${SECONDS}s"
DOUT="$(python3 blender_dryrun_audit.py 2>/dev/null)" || {
    echo "$DOUT" | grep "FAIL" || true; DEFERRED="$DEFERRED blender_dryrun_audit"; }
echo "$DOUT" | tail -1
echo ""

# ── Prop-overlap ZERO-REGRESSION gate (2026-08-11; baseline form 2026-09-22) ──
# Every locale's clip count is held at or under overlap_baseline.json.
# The grammar was tightened 2026-09-22 (user: "objects inside other
# objects") — embed 0.14 → 0.06, tuck 0.30 → 0.20, flex 0.30 → 0.15,
# contents 0.25 → 0.15 — which surfaced hundreds of real clips at
# once; the baseline holds them at their counts and each pass lowers
# it with `prop_overlap_audit.py --write-baseline`. Never raise a
# count to make the gate pass.
echo "── prop_overlap_audit.py (zero-regression gate) ── t+${SECONDS}s"
python3 - <<'PYGATE' || DEFERRED="$DEFERRED prop_overlap_audit"
import json
import os
import re
import subprocess
import sys

base = json.load(open("overlap_baseline.json")).get("counts", {}) if os.path.exists("overlap_baseline.json") else {}
out = subprocess.run(
    [sys.executable, "prop_overlap_audit.py", "--all"],
    capture_output=True, text=True, timeout=1800).stdout
bad = []
for m in re.finditer(r"^== (\S+) · \d+ objects · (\d+) clips", out, re.M):
    name, n = m.group(1), int(m.group(2))
    if n > base.get(name, 0):
        bad.append((name, n, base.get(name, 0)))
total = re.search(r"^(\d+) clip\(s\)", out, re.M)
print("total: %s clips across the repo" % (total.group(1) if total else "?"))
# A builder whose main() raises under the recorder falls back to running
# every build_* alone — coverage survives, but the Deck build is BROKEN
# (2026-09-23: a NameError in the riverboat's main() passed as "clean"
# with every part recorded twice). Any partial/ERR line fails the gate.
broken = re.findall(r"^(\S+)\s+(?:\(partial: |ERR )(.*?)\)?$", out, re.M)
for name, err in broken:
    print("BROKEN BUILDER  %-28s %s" % (name, err))
if broken:
    sys.exit(1)
if bad:
    for name, n, ceil in bad:
        print("REGRESSION  %-28s %d clips (baseline %d)" % (name, n, ceil))
    sys.exit(1)
print("0 regressions: no locale clips more than its baseline")
PYGATE

# ── Vantage-obstruction gate (2026-09-03) ──────────────────────
# A wall in the camera's face: the cabin's opening wide stood inside
# the bed alcove, Elicia's bungalow behind a closet. Every preset
# casts a ray fan; near-fills and single-surface fills fail. Nonzero
# exit fails the suite.
echo "── vantage_obstruction_audit.py ── t+${SECONDS}s"
OOUT="$(python3 vantage_obstruction_audit.py 2>/dev/null)" || {
    echo "$OOUT" | grep -v "^\[" || true; DEFERRED="$DEFERRED vantage_obstruction_audit"; }
echo "$OOUT" | grep -v "^\[" | tail -2
echo ""

# ── Marker-obstruction gate (2026-09-07) ───────────────────────
# The same ray fan over every vn_shot marker (the diner's clock
# insert faced the upper south wall: a yellow field with a door
# sliver). NEAR / WALL / EMPTY verdicts; nonzero exit fails.
# ZERO-REGRESSION CEILING: 17 after the 2026-09-07 reframe passes (128
# before them; harmony_terrain's five markers skipped as unmeasured): the
# eleven STUCK subjects are resolved; what remains is mostly cast closeups
# with a wall 2.4 m behind the subject and two sky-heavy exteriors subjects behind walls from every side, 12 sky
# frames, the rest non-subject markers with a surface in the lens.
# Drive it down; never raise it.
echo "── vantage_obstruction_audit.py --markers ── t+${SECONDS}s"
MARKER_CEILING=0
MOUT="$(python3 vantage_obstruction_audit.py --markers 2>/dev/null | grep -v "^\[")" || true
MCOUNT="$(echo "$MOUT" | grep -oE "^[0-9]+ obstructed marker" | grep -oE "^[0-9]+")"
echo "$MOUT" | tail -1
if [ "${MCOUNT:-999}" -gt "$MARKER_CEILING" ]; then
    # (2026-10-30) name them: the gate printed only its count, so a failure
    # sent the next session hunting through 169 locales for the culprit
    echo "$MOUT" | grep -E "^OBSTRUCTED|OBSTRUCTED " || true
    echo "REGRESSION  $MCOUNT obstructed markers (ceiling $MARKER_CEILING)"; DEFERRED="$DEFERRED vantage_markers"; fi
echo ""

# ── Furniture grammar (2026-09-07 · gated 2026-09-08) ──────────
# Intra-assembly clipping and floating props stay informational
# (draft 1 still carries noise). CHAIR (facing away from its
# table), DESK (off the wall) and LANE (a parked car in a travel
# lane) reached ZERO repo-wide on 2026-09-08 after the Deck's
# "cars in the middle of streets keeps happening" — those three
# are now gates. POKE (a post, leg or chair back passing clean through
# a solid part of its own assembly — the "exploded chair") joined them
# the same day at 0. Nonzero in any of them fails the suite.
echo "── furniture_grammar_audit.py ── t+${SECONDS}s"
GOUT="$(python3 furniture_grammar_audit.py 2>/dev/null | grep -v "^\[")" || true
GLINE="$(echo "$GOUT" | tail -1)"
echo "$GLINE"
for CLS in POKE CHAIR DESK LANE BED OUTSIDE; do
    N="$(echo "$GLINE" | grep -oE "$CLS [0-9]+" | grep -oE "[0-9]+$")"
    if [ "${N:-999}" -gt 0 ]; then
        echo "$GOUT" | grep "^   $CLS"
        echo "REGRESSION  $N $CLS grammar break(s) (ceiling 0)"; DEFERRED="$DEFERRED furniture_grammar_audit"; fi
done
# ── Expression-tint gate (2026-09-11) ─────────────────────────
# CharLayer's EXPR_TINTS (what the game multiplies a portrait by) and
# raster_substrate's EXPRESSION_TINTS (what the offline baker writes
# into a PNG) are the same table twice. The baker held six of the
# game's thirty-one, so every other expression baked FLAT. Zero.
echo "── expr_tint_audit.py ── t+${SECONDS}s"
TOUT="$(python3 expr_tint_audit.py 2>/dev/null)" || { echo "$TOUT"; DEFERRED="$DEFERRED expr_tint_audit"; }
echo "$TOUT" | tail -1
echo ""

# ── Space-map gate (2026-09-11) ───────────────────────────────
# A gauntlet space lives in three places: the location JSON (the
# board), the host's SPACE_MAP (world positions) and the gauntlet's
# hand-copied mirror (standalone). The mirror's own comment said "copy
# the change here too", and it had rotted: five Magician stations
# missing, D'Ambrosio's booth_1/booth_6 swapped against the builder's
# numbering, precipice_door absent. Zero.
echo "── space_map_audit.py ── t+${SECONDS}s"
SPOUT="$(python3 space_map_audit.py 2>/dev/null)" || { echo "$SPOUT"; DEFERRED="$DEFERRED space_map_audit"; }
echo "$SPOUT" | tail -1
echo ""

# ── Mood-vs-clock gate (2026-09-11) ───────────────────────────
# A mood is a claim about time and light. ch23_sleep ran five midnight
# bedrooms under dawn_warm for a month because the mood was placed once
# and never revisited when the chapter's clock moved. Light-against-dark
# only; deliberate choices are declared in the tool. Zero.
echo "── mood_clock_audit.py ── t+${SECONDS}s"
MOUT="$(python3 mood_clock_audit.py 2>/dev/null)" || true
echo "$MOUT" | tail -1
MN="$(echo "$MOUT" | tail -1 | grep -oE "[0-9]+ contradicted" | grep -oE "^[0-9]+")"
if [ "${MN:-999}" -gt 0 ]; then
    echo "$MOUT" | grep "^MOOD"
    echo "REGRESSION  $MN mood cue(s) the prose contradicts (ceiling 0)"; DEFERRED="$DEFERRED mood_clock_audit"; fi
echo ""

# ── Music-coverage gate (2026-09-11) ──────────────────────────
# A chapter whose catalog track list comes back EMPTY is scored by
# AudioMgr's fallback — the unlocked playlist — so it plays whatever
# came before it. That happened two ways: 234 scenes no entry named,
# and 36 entries chapters DID name whose file was never rendered. Six
# volumes played vol5's four beds. Both gate at zero.
# These three gates fail on what only the user makes (the music catalog,
# the audio files, the pages they write) and used to `exit 1` on the spot —
# so every gate after them (support, placement, window backing, buried
# decor, the furniture FLOAT ceiling …) never ran: 2026-10-30 found ~1,650
# floating parts across twenty vols 1-4 sets that way. They still fail
# the suite, at the END, after every geometry gate has had its say.
echo "── music_coverage_audit.py ── t+${SECONDS}s"
MUOUT="$(python3 music_coverage_audit.py 2>/dev/null)" || {
    echo "$MUOUT" | grep "^SILENT\|^NOFILE" | head -20
    echo "$MUOUT" | tail -1 || true; DEFERRED="$DEFERRED music_coverage"; }
echo "$MUOUT" | tail -1
echo ""

# ── The liner notes stay in step (2026-12-19, pass 781) ──────────
# The music player's notes (resources/music/liner_notes.json) are generated
# from the catalog, the Drive placements, the director and the scenes. A
# change to any of them without re-running the tool leaves the player
# quoting the old picture of the music. Fix: python3 godot/tools/music_liner_notes.py
echo "── music_liner_notes.py --check ── t+${SECONDS}s"
python3 ../music_liner_notes.py --check || DEFERRED="$DEFERRED liner_notes"
echo ""

# ── Audio-reference gate (2026-09-11) ─────────────────────────
# Everything the catalog does NOT cover: every assets/audio path in a
# .gd/.json/.tscn/.tres, and every SFXBank preset a *_BANK_KEYS table
# routes to. First run: 15 paths that had never existed — the
# gauntlet's twelve dead .ogg fallbacks, the Fool's two jukebox 45s
# (usable items that played nothing) and the file gating the Music
# Player's TAPE REEL skin, which was therefore unreachable. Zero.
echo "── audio_reference_audit.py ── t+${SECONDS}s"
AROUT="$(python3 audio_reference_audit.py 2>/dev/null)" || {
    echo "$AROUT" | grep "^NOFILE\|^NOPRESET" | head -20
    echo "$AROUT" | tail -1 || true; DEFERRED="$DEFERRED audio_reference"; }
echo "$AROUT" | tail -1
echo ""

# ── Finale-id gate (2026-09-11) ───────────────────────────────
# TarotGauntletGame branches on finale ids in three places (milestone
# unlocks, achievement triggers, ending stings). An arm naming an id
# no finale.json produces never runs and looks like working code: the
# Priestess block matched six ids from a staging where the board was a
# recording booth, so no priestess finale milestone could ever fire.
echo "── finale_id_audit.py ── t+${SECONDS}s"
FIOUT="$(python3 finale_id_audit.py 2>/dev/null)" || {
    echo "$FIOUT" | grep "^DEAD" | head -20
    echo "$FIOUT" | tail -1 || true; DEFERRED="$DEFERRED finale_id_audit"; }
echo "$FIOUT" | tail -1
echo ""

# ── Inside/out gate (2026-09-11) ──────────────────────────────
# The prose says where the camera is. The Magician opened on the
# cathedral interior under two paragraphs of the warehouse seen from
# the road; the Harmony Creek prelude walked into the Miller kitchen
# with the street still on screen. Strong place openers only; a
# window in the two lines before makes an exterior line a view.
echo "── inside_out_audit.py ── t+${SECONDS}s"
IOOUT="$(python3 inside_out_audit.py 2>/dev/null)" || {
    echo "$IOOUT" | grep -A1 "^PLACE" | head -30
    echo "$IOOUT" | tail -1 || true; DEFERRED="$DEFERRED inside_out_audit"; }
echo "$IOOUT" | tail -1
echo ""

# ── Driveway gate (pass 421, 2026-11-16, the user: "Curbs and driveways
# look broken or incomplete") — a drive sunk under the walk it crosses, a
# curb standing over a drive or across its mouth with no curb cut. Cuts
# come from _props.streets / make_view(drives=…). Judged ones are named in
# JUDGED with the reason. Zero.
echo "── driveway_audit.py ── t+${SECONDS}s"
DVOUT="$(python3 driveway_audit.py 2>/dev/null | grep -v "^\[")" || {
    echo "$DVOUT" | grep -E "SUNK|ACROSS|BLOCKED" | head -20
    echo "REGRESSION  driveway_audit found a drive the street does not meet (ceiling 0)"; DEFERRED="$DEFERRED driveway_audit"; }
echo "$DVOUT" | tail -1
echo ""

# ── Placement gate (2026-09-25, the user: "objects just hanging out in
# the middle of rooms, not against walls") — wall-class pieces off every
# wall, tall thin slabs reaching no wall, storage tight on a bed. The
# deliberate ones (a nurse station, a reception desk, a milk crate that
# is a seat, a wood stove's clearance) are named in DELIBERATE. Zero.
echo "── placement_audit.py ── t+${SECONDS}s"
PLOUT="$(python3 placement_audit.py 2>/dev/null)" || {
    echo "$PLOUT" | grep -E "^(OFF_WALL|FREE_SLAB|HALF_SLAB|TIGHT)" | head -20
    echo "REGRESSION  placement_audit found a piece standing free of its wall (ceiling 0)"; DEFERRED="$DEFERRED placement_audit"; }
echo "$PLOUT" | tail -1
echo ""

# ── Walkway gate (2026-10-07) ─────────────────────────────────
# "Looks like shelves blocking shelves and aisles too cramped for
# pedestrians" (the user). Every store fixture pair at least 0.90 m apart
# unless they touch as one fixture. Zero.
echo "── walkway_audit.py ── t+${SECONDS}s"
WKOUT="$(python3 walkway_audit.py 2>/dev/null)" || {
    echo "$WKOUT" | grep "^CRAMPED" | head -20
    echo "REGRESSION  walkway_audit found a lane too narrow to walk (ceiling 0)"; DEFERRED="$DEFERRED walkway_audit"; }
echo "$WKOUT" | tail -1
echo ""

# ── Case-access gate (2026-10-07) ─────────────────────────────
# "The glass case can't be opened by the island obstructing it" (the
# user). 0.90 m clear in front of every glass-front case's doors. Zero.
echo "── case_access_audit.py ── t+${SECONDS}s"
CAOUT="$(python3 case_access_audit.py 2>/dev/null)" || {
    echo "$CAOUT" | grep "^BLOCKED" | head -20
    echo "REGRESSION  case_access_audit found a case whose doors cannot open (ceiling 0)"; DEFERRED="$DEFERRED case_access_audit"; }
echo "$CAOUT" | tail -1
echo ""

# ── Window-backing gate (2026-10-07) ──────────────────────────
# Twenty-five rooms built their windows as panes on SOLID walls:
# LocaleGlass made the glass clear and behind it was plaster — every
# room read sealed. A pane whose wall is uncut behind it fails. Zero.
echo "── window_backing_audit.py ── t+${SECONDS}s"
WBOUT="$(python3 window_backing_audit.py 2>/dev/null)" || {
    echo "$WBOUT" | grep "✗" | head -20
    echo "REGRESSION  window_backing_audit found a window on a solid wall (ceiling 0)"; DEFERRED="$DEFERRED window_backing_audit"; }
echo "$WBOUT" | tail -1
echo ""

# ── Seat-clearance gate (2026-10-08) ──────────────────────────
# "Chairs facing each other with no room between seems a big problem"
# (the user, on the hospital waiting room: two rows built FACING, their
# seat fronts 14 cm apart). Facing seats need 0.75 m between their fronts
# unless a table stands between them. Zero.
echo "── seat_clearance_audit.py ── t+${SECONDS}s"
SCOUT="$(python3 seat_clearance_audit.py 2>/dev/null)" || {
    echo "$SCOUT" | grep "✗" | head -20
    echo "REGRESSION  seat_clearance_audit found facing seats with no room between (ceiling 0)"; DEFERRED="$DEFERRED seat_clearance_audit"; }
echo "$SCOUT" | tail -1
echo ""

# ── Buried-decor gate (2026-10-09) ──────────────────────────────
# The overnight run found jerseys, a flag, acoustic foam, a corkboard,
# commendations, a thermostat and a run of pegboards, mirrors, menu boards
# and neon backings 4-8 cm INSIDE their walls — placed from the wall's
# centre line instead of its face; invisible, and every other gate passed
# them. Wall decor must sit in front of its wall. Zero.
echo "── buried_decor_audit.py ── t+${SECONDS}s"
BDOUT="$(python3 buried_decor_audit.py 2>/dev/null)" || {
    echo "$BDOUT" | grep "✗" | head -20
    echo "REGRESSION  buried_decor_audit found wall decor inside a wall (ceiling 0)"; DEFERRED="$DEFERRED buried_decor_audit"; }
echo "$BDOUT" | tail -1
echo ""

# ── Scene-syntax gate (2026-09-25) ────────────────────────────
# highway_101 and small_wood_road were skipped on every contact sheet:
# `Color(r, g, b)` — Godot's parser wants four arguments — and the
# whole .tscn failed to load. Constructor arity, declared resource ids,
# ext_resource paths, node parents. Zero.
echo "── tscn_syntax_audit.py ── t+${SECONDS}s"
TSOUT="$(python3 tscn_syntax_audit.py 2>/dev/null)" || {
    echo "$TSOUT" | grep -E "^(ARITY|UNDECL|MISSING|NOPARENT)" | head -20
    echo "REGRESSION  tscn_syntax_audit found a scene Godot cannot parse (ceiling 0)"; DEFERRED="$DEFERRED tscn_syntax_audit"; }
echo "$TSOUT" | tail -1
echo ""

# ── Trip-fight gate (2026-09-12) ──────────────────────────────
# A [trip:>1] push on a mood that dialled itself under 0.85 is a scene
# arguing with itself — 85 of them from one mechanical pass, and the
# Lovers' "garish and weird" opening was one. Zero.
echo "── trip_fight_audit.py ── t+${SECONDS}s"
TFOUT="$(python3 trip_fight_audit.py 2>/dev/null)" || {
    echo "$TFOUT" | grep "^FIGHT" | head -20
    echo "$TFOUT" | tail -1 || true; DEFERRED="$DEFERRED trip_fight_audit"; }
echo "$TFOUT" | tail -1
echo ""

# ── Wrong-room gate (2026-09-12) ──────────────────────────────
# One .tscn serves several presets in different AREAS; a closeup
# resolved by name from the whole file cut a dock scene to a face at
# the shore, 15.7 m away — 70 cuts in 21 chapters. Per-preset markers
# (`<name>__<preset>`) fix it; this resolves every closeup cue the way
# the engine does and fails past 8 m from the preset camera. Zero.
# (pass 366) Inserts too: an `insert` / `wide` cue on a plain marker that
# stands in ANOTHER preset's area, or on another storey, is read by render
# and kept with a reason (KEPT_INSERT) or fixed — nine cut to the wrong room.
echo "── wrong_room_audit.py ── t+${SECONDS}s"
WROUT="$(python3 wrong_room_audit.py 2>/dev/null)" || {
    echo "$WROUT" | grep -E "^(ROOM|AREA|STALE)" | head -20
    echo "$WROUT" | tail -1 || true; DEFERRED="$DEFERRED wrong_room_audit"; }
echo "$WROUT" | tail -1
echo ""

# ── Orphan insert markers (pass 367, 2026-11-13) ──────────────
# An insert marker is half a shot; the cue on the line that names the
# object is the other half. 223 authored frames were reached by no cue
# (the motel pool, the motel television, the ice chest had markers and a
# wrong line elsewhere borrowed one). A ratchet: the count may only fall —
# a new marker ships with its cue, and the frame is read.
echo "── orphan_marker_audit.py --gate ── t+${SECONDS}s"
OMOUT="$(python3 orphan_marker_audit.py --gate 2>/dev/null)" || {
    echo "$OMOUT" | grep "^REGRESSION" || true; DEFERRED="$DEFERRED orphan_marker_audit"; }
echo "$OMOUT" | grep "orphan_marker_audit ·" | tail -1
echo ""

# ── View groups (pass 374, 2026-11-14) ─────────────────────────
# A part tagged with a VIEW GROUP (Background3D.VIEW_GROUPS) is in that
# group's views. A group that names a view that does not exist, or that
# shares a view's id, is a part in the wrong views.
echo "── view_tags.py ── t+${SECONDS}s"
VTOUT="$(python3 view_tags.py 2>/dev/null)" || {
    echo "$VTOUT" | grep "^UNKNOWN\|^CLASH" || true; DEFERRED="$DEFERRED view_tags"; }
echo "$VTOUT" | grep "view_tags ·" | tail -1
echo ""

# ── Painting spots (2026-11-08) ───────────────────────────────
# A painting has no markers; resources/vn/painting_spots.json names the
# parts of a picture an insert can point at. Every key a real picture,
# every spot on it, and no insert on a painting with spots naming one it
# lacks (it would fall back to a seeded glance). Zero.
# ── Trip direction (2026-11-08) ───────────────────────────────
# resources/vn/trip_direction.json gives every scene its trip level,
# register and beats (tools/trip_direction.py). Every id a chapter, every
# level and beat in range, every register TripSync's. Zero.
echo "── trip_direction_audit.py ── t+${SECONDS}s"
TDOUT="$(python3 trip_direction_audit.py 2>/dev/null)" || {
    echo "$TDOUT" | grep -E "^(SCENE|LEVEL|REG|BEAT)" | head -20
    echo "$TDOUT" | tail -1 || true; DEFERRED="$DEFERRED trip_direction_audit"; }
echo "$TDOUT" | tail -1
echo ""

echo "── painting_spot_audit.py ── t+${SECONDS}s"
PSOUT="$(python3 painting_spot_audit.py 2>/dev/null)" || {
    echo "$PSOUT" | grep -E "^(SPOTS|CUE)" | head -20
    echo "$PSOUT" | tail -1 || true; DEFERRED="$DEFERRED painting_spot_audit"; }
echo "$PSOUT" | tail -1
echo ""

# ── Signs out of roofs (2026-11-09) ────────────────────────────
# "sign text not visible, cutting through roof? this is like this all
# over." A sign / letter / neon part with a roof, parapet, eave or awning
# spanning its whole thickness over 15 % of its face is inside it (53 were,
# under the overlap audit's depth floors). Zero.
# ── Ceiling grid gate (2026-11-09, pass 316) ─────────────────
# The user: "the lights on the roof need to be arranged properly with the
# tiles on the roof, not haphazard." Every ceiling fixture under a tile
# grid sits in a tile (or on the bar between the tiles it spans).
echo "── ceiling_grid_audit.py ── t+${SECONDS}s"
CGOUT="$(python3 ceiling_grid_audit.py --gate 2>/dev/null)" || {
    echo "$CGOUT" | grep "^OFF" || true; DEFERRED="$DEFERRED ceiling_grid_audit"; }
echo "$CGOUT" | tail -1
echo ""

# wide_frame_audit (2026-11-09): a view cleared for the panorama on a wide
# screen (resources/vn/wide_views.json) must still pass — its 21:9 side bands
# open no void and no more sky than the composed frame. A set that changes
# under a cleared view fails here; re-run --write and look at it wide.
echo "── wide_frame_audit.py --gate ── t+${SECONDS}s"
WFOUT="$(python3 wide_frame_audit.py --gate 2>/dev/null)" || {
    echo "$WFOUT" | grep "^STALE" || true; DEFERRED="$DEFERRED wide_frame_audit"; }
echo "$WFOUT" | tail -1
echo ""

echo "── sign_roof_audit.py ── t+${SECONDS}s"
SROUT="$(python3 sign_roof_audit.py 2>/dev/null)" || {
    echo "$SROUT" | grep -E "^CUT" | head -20
    echo "$SROUT" | tail -1 || true; DEFERRED="$DEFERRED sign_roof_audit"; }
echo "$SROUT" | tail -1
echo ""

# ── Hero pictures on their surfaces (2026-11-09) ──────────────
# "texture art badly placed all over." Every roster art row against its
# set: on its stand-in's face, the stand-in's size, facing OUT of its
# object, no piece of its own stand-in left in front of it. Mechanical
# findings fail (tools/audit/hero_art_fix.py mends most); COVERED and
# DUPLICATE (two pictures for one surface: the user's pick) are read.
echo "── hero_art_placement_audit.py --gate ── t+${SECONDS}s"
HAOUT="$(python3 hero_art_placement_audit.py --gate 2>/dev/null)" || {
    echo "$HAOUT" | grep -E "^   (FACES-IN|OFF-FACE|MISFIT|FLOATING|NO-STANDIN|LEFTOVER|BADROW)" | head -20
    echo "$HAOUT" | tail -1 || true; DEFERRED="$DEFERRED hero_art_placement_audit"; }
echo "$HAOUT" | tail -2
echo ""

# ── Far-plane gate (2026-10-31) ───────────────────────────────
# The VN camera's far plane is 200 m unless a preset sets "far"; 80 open
# views had their hills, tree lines, cloud decks and mesas wholly past it
# (the Small Wood road ran flat to the horizon; the dust storm hid its
# mesas). Every view a chapter uses whose named far scenery stands past
# its far plane, inside the lens's cone, fails. Zero.
echo "── far_plane_audit.py ── t+${SECONDS}s"
FPOUT="$(python3 far_plane_audit.py 2>/dev/null)" || {
    echo "$FPOUT" | grep "^CUT" | head -20
    echo "$FPOUT" | tail -1 || true; DEFERRED="$DEFERRED far_plane_audit"; }
echo "$FPOUT" | tail -1
echo ""

# ── Winding gate (2026-11-01) ─────────────────────────────────
# No other gate sees a face. Closed meshes wound inside out draw their far
# inner faces, lit from behind (pass 244's roofless car, every X-parked
# car's wheels, half of each sagging wire). Each set is held at or under
# winding_baseline.json (lower it with --write-baseline; never raise it).
echo "── winding_audit.py ── t+${SECONDS}s"
WDOUT="$(python3 winding_audit.py 2>/dev/null)" || {
    echo "$WDOUT" | grep "^REGRESSION" | head -20
    echo "$WDOUT" | tail -1 || true; DEFERRED="$DEFERRED winding_audit"; }
echo "$WDOUT" | tail -1
echo ""

# ── Buried-flat gate (2026-11-15, pass 386) ───────────────────
# A flat thing lying INSIDE the slab it lies on (Dean's hundred 3 cm inside
# the dining table, a rug inside the floorboards) is never drawn; one whose
# top is IN the slab's top plane flickers. Exact shapes only.
echo "── buried_flat_audit.py ── t+${SECONDS}s"
BFOUT="$(python3 buried_flat_audit.py 2>/dev/null)" || {
    echo "$BFOUT" | grep "^BURIED" | head -20
    DEFERRED="$DEFERRED buried_flat_audit"; }
echo "$BFOUT" | tail -1
echo ""

# ── Figure-floor gate (2026-11-15, pass 394) ──────────────────
# A person (human_figure: legs, torso, head) standing with their feet
# inside the floor under them: set at the ground height where a slab lies
# over the ground (Harmony Creek's shop staff and customers, 6 - 10 cm down
# in their shop floors). Zero, no baseline.
echo "── figure_floor_audit.py ── t+${SECONDS}s"
FFOUT="$(python3 figure_floor_audit.py 2>/dev/null)" || {
    echo "$FFOUT" | grep "^SUNK" | head -20
    DEFERRED="$DEFERRED figure_floor_audit"; }
echo "$FFOUT" | tail -1
echo ""

# ── Sunk-thing gate (2026-11-15, pass 388) ────────────────────
# The THICK half of the question: a loose thing standing partly inside the
# furniture top it stands on (the Kwik Stop's hot case, 7 cm into the
# counter, with the phone through its side wall). Exact shapes only;
# furniture surfaces only (tops, counters, desks, tables, benches, shelves).
echo "── sunk_thing_audit.py ── t+${SECONDS}s"
SKOUT="$(python3 sunk_thing_audit.py 2>/dev/null)" || {
    echo "$SKOUT" | grep "^SUNK" | head -20
    DEFERRED="$DEFERRED sunk_thing_audit"; }
echo "$SKOUT" | tail -1
echo ""

# ── Rig-twin gate (2026-11-15, pass 399) ──────────────────────
# A view copied to carry chapter state (Finn's ch18 table with the stick)
# is a new view id: every light tagged to the view it was copied from was
# stripped from it, and ch18 ran with no key, fill, back or moon. Two vol 3
# Chau house views kept no light at all. Reads the .tscn and Background3D.
echo "── rig_twin_audit.py ── t+${SECONDS}s"
RTOUT="$(python3 rig_twin_audit.py 2>/dev/null)" || {
    echo "$RTOUT" | grep "^UNLIT" | head -20
    DEFERRED="$DEFERRED rig_twin_audit"; }
echo "$RTOUT" | tail -1
echo ""

# ── Overhang gate (2026-11-15, pass 384) ──────────────────────
# The user, of a napkin dispenser at booth six: "What's the thing sticking
# out from the end of the table, hovering in the air?" It touched the
# table, so support_audit held it; it clipped nothing. This asks whether a
# small thing is ON what it rests on (its centre over the surface).
echo "── overhang_audit.py ── t+${SECONDS}s"
OHOUT="$(python3 overhang_audit.py 2>/dev/null)" || {
    echo "$OHOUT" | grep "^OVERHANG" | head -20
    DEFERRED="$DEFERRED overhang_audit"; }
echo "$OHOUT" | tail -1
echo ""

# ── Shader modulate gate (2026-11-14, pass 381) ───────────────
# A canvas shader that writes COLOR outright throws away the node's
# modulate: the fade runs and the picture does not change. The 3D cast's
# portrait shader did (pass 380: the cast never faded or stepped back).
# Every such shader carries the vertex colour, or is listed as a screen
# pass with what it is drawn on.
echo "── shader_modulate_audit.py ── t+${SECONDS}s"
SMOUT="$(python3 shader_modulate_audit.py 2>/dev/null)" || {
    echo "$SMOUT" | grep "^DROPS MODULATE\|^STALE" | head -20
    DEFERRED="$DEFERRED shader_modulate_audit"; }
echo "$SMOUT" | tail -1
echo ""

# ── Page-length gate (2026-09-12) ─────────────────────────────
# DialogueBox keeps its full font to 260 visible characters and then
# shrinks toward half size to fit — "too much text on screen at once,
# too small and cramped." page_split turned 2,147 nodes into pages at
# sentence boundaries; nothing over 300 characters ships again.
# A skill check the reader cannot pass is a lie (2026-09-17): every
# check's diff against what its skill can have been EARNED before that
# scene in reading order; a volume that checks a skill it never trains.
# A practical is a claim about a fixture (2026-09-18): every named
# practical must have a fixture standing where the light is. Two rooms
# lit fluorescents in a kerosene cabin and a desk lamp nobody built.
echo "── orphan_practical_audit.py ── t+${SECONDS}s"
OPOUT="$(python3 orphan_practical_audit.py 2>/dev/null)" && OPRC=0 || OPRC=$?   # status before the filter (2026-09-24)
OPOUT="$(echo "$OPOUT" | grep -v "^\[build_")"   || true
if [ "$OPRC" -ne 0 ]; then
    echo "$OPOUT" | grep -E "^(ORPHAN|DRIFTED)" | head -20
    echo "REGRESSION  orphan_practical_audit found a light with no fixture (ceiling 0)"; DEFERRED="$DEFERRED orphan_practical_audit"; fi
echo "$OPOUT" | tail -1
echo ""

echo "── vn_skill_audit.py ── t+${SECONDS}s"
SKOUT="$(python3 vn_skill_audit.py 2>/dev/null)" || {
    echo "$SKOUT" | grep -vE "^\s*$" | head -20
    echo "REGRESSION  vn_skill_audit found a check the reader cannot pass (ceiling 0)"; DEFERRED="$DEFERRED vn_skill_audit"; }
echo "$SKOUT" | tail -1
echo ""

echo "── support_audit.py (zero-regression gate) ── t+${SECONDS}s"
SUOUT="$(python3 support_audit.py 2>/dev/null)" || {
    echo "$SUOUT" | grep -E "REGRESSION" | head -20
    echo "REGRESSION  support_audit found a locale floating more than its baseline"; DEFERRED="$DEFERRED support_audit"; }
echo "$SUOUT" | tail -2
echo ""

# (pass 800) parked cars a door's swing apart: "Parking spaces too tight"
echo "── stall_gap_audit.py ── t+${SECONDS}s"
SGOUT="$(python3 stall_gap_audit.py 2>/dev/null)" || {
    echo "$SGOUT" | grep "^TIGHT" | head -20
    echo "REGRESSION  stall_gap_audit found parked cars under 1.1 m apart (ceiling 0)"; DEFERRED="$DEFERRED stall_gap_audit"; }
echo "$SGOUT" | tail -1
echo ""

echo "── vn_target_audit.py ── t+${SECONDS}s"
TGOUT="$(python3 vn_target_audit.py 2>/dev/null)" || {
    echo "$TGOUT" | grep -vE "^\s*$" | head -20
    echo "REGRESSION  vn_target_audit found a choice branch that lands wrong (ceiling 0)"; DEFERRED="$DEFERRED vn_target_audit"; }
echo "$TGOUT" | tail -1
echo ""

echo "── page_length_audit.py ── t+${SECONDS}s"
PLOUT="$(python3 page_length_audit.py 2>/dev/null)" || {
    echo "$PLOUT" | grep "^LONG" | head -20
    echo "$PLOUT" | tail -1 || true; DEFERRED="$DEFERRED page_length"; }
echo "$PLOUT" | tail -1
echo ""

# ── Locale-ambient gate (2026-09-12) ──────────────────────────
# The world hum (locale_ambient.json) is the audible layer of a 3D
# scene — the Music Player ducks to 14% under it. It mapped 108 rooms
# to ten vol-5 files and left 42 rooms with no hum at all. Every
# preset a chapter uses must have a bed that exists and belongs to
# its volume (or is a generic room tone / a declared same-place bed).
echo "── locale_ambient_audit.py ── t+${SECONDS}s"
LAOUT="$(python3 locale_ambient_audit.py 2>/dev/null)" || {
    echo "$LAOUT" | grep -E "^(NOHUM|NOFILE|OTHER)" | head -20
    echo "$LAOUT" | tail -1 || true; DEFERRED="$DEFERRED locale_ambient_audit"; }
echo "$LAOUT" | tail -1
echo ""

# ── Phantom-surface gate (2026-09-10) ─────────────────────────
# A detail pass that hard-codes a desk/counter/bar origin the builder
# never put there (eighteen locales had one). Static: reads the x/y/z
# claims in every builder and checks a box top exists there. Zero.
echo "── phantom_surface_audit.py ── t+${SECONDS}s"
PHOUT="$(python3 phantom_surface_audit.py 2>/dev/null | grep -v "^\[")" || true
echo "$PHOUT" | tail -1
PHN="$(echo "$PHOUT" | tail -1 | grep -oE "[0-9]+ unbacked" | grep -oE "^[0-9]+")"
if [ "${PHN:-999}" -gt 0 ]; then
    echo "$PHOUT" | grep "^   L"
    echo "REGRESSION  $PHN unbacked surface claim(s) (ceiling 0)"; DEFERRED="$DEFERRED phantom_surface_audit"; fi
echo ""

# ── Prop budgets (2026-10-27) ─────────────────────────────────
# every placed hero prop has a roster entry, a tier that carries the size
# it is placed at, and a set's prop models together stay under two
# characters' video memory. Nonzero fails.
echo "── hero_prop_standin_audit.py ── t+${SECONDS}s"
python3 hero_prop_standin_audit.py 2>/dev/null || { echo "REGRESSION  hero_prop_standin_audit (ceiling 0)"; DEFERRED="$DEFERRED hero_prop_standin_audit"; }
echo ""

# partition_window_audit (pass 438): an inside wall that runs into the middle
# of a window (Elicia's bathroom partition through the living-room window).
echo "── partition_window_audit.py ── t+${SECONDS}s"
python3 partition_window_audit.py || { echo "REGRESSION  partition_window_audit (ceiling 0)"; DEFERRED="$DEFERRED partition_window_audit"; }
echo ""

# scene_open_bg_audit (pass 442): no chapter's first lines play before any
# bg without a "bg_in" (vol7 ch8 Roy opened on black from a load).
echo "── scene_open_bg_audit.py ── t+${SECONDS}s"
python3 scene_open_bg_audit.py || { echo "REGRESSION  scene_open_bg_audit (ceiling 0)"; DEFERRED="$DEFERRED scene_open_bg_audit"; }
echo ""

# speaker_field_audit (pass 697): a line's two speaker fields (`c` and the
# `char` the engine shows and the Voice Studio voices) name the same person
# (vol 5 ch19-20 had 38 lines shown and voiced as the wrong speaker).
echo "── speaker_field_audit.py ── t+${SECONDS}s"
python3 speaker_field_audit.py || { echo "REGRESSION  speaker_field_audit (ceiling 0)"; DEFERRED="$DEFERRED speaker_field_audit"; }
echo ""

# inline_view (pass 447): a line that changes the room itself ([view:preset])
# — the tag is FIRST in its text, names a real camera preset, and sits only
# on a line (a tag after a [shot:] would cut the room out from under it).
echo "── inline_view.py ── t+${SECONDS}s"
python3 inline_view.py || { echo "REGRESSION  inline_view (ceiling 0)"; DEFERRED="$DEFERRED inline_view"; }
echo ""

# dream_place_audit (pass 449): a dream that starts in the narration ("he
# dreams of the dock") changes the room there, or is judged (five of Diego's
# dreams played over the room he was asleep in).
echo "── dream_place_audit.py ── t+${SECONDS}s"
python3 dream_place_audit.py || { echo "REGRESSION  dream_place_audit (ceiling 0)"; DEFERRED="$DEFERRED dream_place_audit"; }
echo ""

echo "── prop_budget_audit.py ── t+${SECONDS}s"
python3 prop_budget_audit.py || { echo "REGRESSION  prop_budget_audit (ceiling 0)"; DEFERRED="$DEFERRED prop_budget_audit"; }

# (pass 602) a named vehicle is one vehicle in every set: Finn's Toyota was
# grey-green, red and beige across five sets; Tem's wagon a green sedan in one
# (pass 780) the surface kit's vocabulary, pinned: a fixed list of real part
# names and the surface each must get. One new word put grass on every poster
# ("field") and wood on a car (a scene tag read as a material) unseen.
echo "── surface_kit_names_audit.py ── t+${SECONDS}s"
python3 surface_kit_names_audit.py || { echo "REGRESSION  surface_kit_names_audit (ceiling 0)"; DEFERRED="$DEFERRED surface_kit_names_audit"; }
echo ""

# (pass 801) the surface kit's biggest bare parts by area — a REPORT, never
# a failure: the kit's next draft starts from the top of this list.
echo "── surface_gaps.py (report) ── t+${SECONDS}s"
python3 ../surface_gaps.py 15 || true
echo ""

echo "── angles_page_audit.py ── t+${SECONDS}s"
python3 angles_page_audit.py || { echo "REGRESSION  angles_page_audit (ceiling 0)"; DEFERRED="$DEFERRED angles_page_audit"; }
echo "── angle_edges_audit.py ── t+${SECONDS}s"
python3 angle_edges_audit.py || { echo "REGRESSION  angle_edges_audit (ceiling 0)"; DEFERRED="$DEFERRED angle_edges_audit"; }
echo ""

echo "── vehicle_paint_audit.py ── t+${SECONDS}s"
python3 vehicle_paint_audit.py || { echo "REGRESSION  vehicle_paint_audit (ceiling 0)"; DEFERRED="$DEFERRED vehicle_paint_audit"; }
echo ""

# FLOAT reached 2 on 2026-09-09 (two palmetto trunks on terrain samples)
# after 1408 → 713 → 353 → 102 → 2 across five class passes. ZERO-
# REGRESSION CEILING 2: drive it down; never raise it.
FLOAT_CEILING=0
N="$(echo "$GLINE" | grep -oE "FLOAT [0-9]+" | grep -oE "[0-9]+$")"
if [ "${N:-999}" -gt "$FLOAT_CEILING" ]; then
    echo "$GOUT" | grep "^   FLOAT"
    echo "REGRESSION  $N floating props (ceiling $FLOAT_CEILING)"; DEFERRED="$DEFERRED furniture_float"; fi
echo ""

if [ -n "$DEFERRED" ]; then
    echo "FAILED (deferred to the end so the gates after them ran):$DEFERRED"; exit 1; fi
