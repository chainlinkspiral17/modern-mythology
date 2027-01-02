# VN SCENE DIRECTION · the 3D comic

How the visual novel gets a camera. The target is NOT film — it is
a COMIC read in 3D space: hard cuts between held frames, the way a
page moves panel to panel. Motion is the exception, not the rule.

## The grammar · four shot types

1. **ESTABLISH** — the locale wide. Where the reader learns the
   room. Default shot; every scene opens here.
2. **CLOSEUP** — a speaker or a face. The bust/portrait moment.
3. **INSERT** — a prop, held close: the register, the tape, the
   note on the counter. The comic's "detail panel."
4. **PANEL** — a 2D info card OVER the scene: a receipt, a page,
   a diagram. Rendered flat (HeroImage JSON or text card) inside
   a comic border, on a CanvasLayer in the "ui" group (F4 rule).

Cuts by default. A shot may DRIFT (slow push-in, ~2%/sec) when the
text lingers — mark it explicitly. Never ease between shots like a
camera operator walked there; a comic does not pan between panels.

## Beats · [beat:x] · synchronized emphasis (2026-07)

The producer discipline at line level: one directive fires a sting
(haptic included, via SFXBank.RUMBLE_MAP), a camera breath, and a
letterbox pulse TOGETHER. Four house beats — keep the vocabulary
small; a beat that appears twice a chapter stays an event:

| beat | reads as | sting | camera |
|---|---|---|---|
| `[beat:still]` | a held hush | none | gentlest push (0.94) |
| `[beat:hit]`   | the hard beat | loss_thud | sharp push (0.88) |
| `[beat:chill]` | the uncanny | tier_crossing_close | slow push, longest hold |
| `[beat:lift]`  | wonder / relief | interlude_earned | pulls BACK (1.06) |

Rules: beats chain with other directives (`[beat:chill][shot:closeup
x]` fires both); they park until the locale loads like mood/stage; a
beat borrows the letterbox and returns it unless a shot claims the
bars during the hold; a beat cancels drift (the next shot restores
it). Camera breath eases home on its own — never author a beat as a
persistent state; that is what [mood:] is for.

First seeds: vol5_ch0_booth6 node 12 (`[beat:still]` on the bell) and
node 17 (`[beat:chill]` on "the walls are thin").

## Kinetic text (native BBCode · 2026-07)

`bbcode_enabled` is on in every dialogue variant and the typewriter's
tag-skipper passes bracketed runs through whole — so RichTextLabel's
effect tags work TODAY in narrate/say/think text:

- `[wave amp=8 freq=3]...[/wave]` — the words go soft/unstable (first
  seed: the stranger's "The walls are thin.")
- `[shake rate=12 level=4]...[/shake]` — fear, cold, interference
- `[fade start=4 length=14]...[/fade]` — trailing off

Restraint rules: one effect per line at most; amp/level low (the 34px
serif carries scale already); never on a whole passage — mark the
three or four words that turn. Pairs naturally with a beat on the
same line.

## Script syntax (parsed + stripped at line display)

Directives lead a VN script line, square-bracketed:

    [shot:establish]           cut to the locale wide
    [shot:closeup sam]         cut to marker shot_closeup_sam
    [shot:insert register~]    cut to shot_insert_register, drifting
    [panel:receipt_47]         overlay panels/receipt_47.json
    [panel:off]                dismiss the panel
    [stage:john counter_post]  place John's hero GLB at cast_counter_post
    [stage:john off]           remove John from the set
    [mood:dambrosios_3am]      apply a MoodCycler STYLE_PACK (or bare
                               mood) by name — lighting + post as one look

    [view:centro_dock_dream]   CHANGE THE ROOM on this line: a bg node
                               without a node (pass 447). FIRST in the
                               text; `[view:preset fade]` names the
                               transition (cut / fade / dissolve / flash)
                               — the music stays where it was (pass 451)

`~` suffix = drift. Unknown marker/panel/spot/model/mood = silent
no-op (fallback discipline — a script must never crash the reader).

`[view:]` is for a VOICED chapter, where a bg node cannot go in without
moving every node index after it (voice lines, saves, trip beats). Where
a node can go in, use the bg node. Rules: the tag comes first (the cut
plays before the line's other cues — a `[shot:]` before it would be
cleared by the new room); the line the story RETURNS on carries the old
room's own `[view:]` (nothing else ends the segment but the next bg);
`tools/audit/inline_view.py` gates both, and every tool that asks "which
room is this line in" walks nodes through `IV.walk()` — a new tool that
tracks bg nodes must too.

## Cast staging (v3)

- **Anchors**: `Marker3D` named `cast_<spot>` (group `"vn_cast"`) at
  FLOOR level; the marker's yaw is the direction the model faces.
- **Models**: `assets/3d/characters/heroes/*.glb` — STATIC standing
  meshes, no skeleton. They are blocking for wide/establish panels;
  FACES stay on the 2D portrait layer (CharLayer/Portrait3D). Never
  expect a seated pose — block "seated" characters standing beside
  the furniture or pick a beat where they'd stand.
- **Alignment table**: `Background3D.CAST_MODEL_ALIGN`. Audited
  2026-07-11: only john_frank + frasier_temple are Y-up; alberto,
  antonio, dante (1.08 m raw → scale 1.6), elicia, nicola are Z-up
  exports that need the rot_x -90° fix at stage time.
- Staged cast persists across scene jumps that keep the same locale
  preset (D'Ambrosio's chapter chains) and dies with the locale on
  a preset change. Re-stage idempotently at each scene top.
- Locales with a hidden `Hero<FirstName>` node (diner, bungalow,
  riverboat): stage_character reuses it instead of double-loading
  the GLB, and overwrites its transform (the hidden nodes' authored
  transforms predate the Z-up audit — do not trust them).

## The machinery

- **Markers in the locale**: every shot is a `Marker3D` in the
  locale scene, named `shot_<type>_<id>` (or `shot_establish`),
  in group `"vn_shot"`. The marker's transform IS the framing —
  authored in the editor, where framing belongs. Optional metadata
  `fov` (default 50; inserts want ~35).
- **VnDirector** (`godot/scripts/vn/VnDirector.gd`, built): owns
  the cut. `cut_to("closeup_sam", drift)` finds the marker, snaps
  the active Camera3D, starts the drift tween if asked. Also owns
  the **letterbox** — thin bars that appear on closeup/insert
  (comic panel crop) and leave on establish. `panel(id)` /
  `panel_off()` for info cards.
- **Restore**: the director remembers the camera's original
  transform; `release()` puts it back (scene end, ESC menu).

## Wiring (BUILT — v1)

1. `GameEngine.gd` — `_dispatch` routes narrate/say/think through
   `_directed(n)`: regex `^\[(shot|panel):([^\]\r\n]+)\]\s*` strips
   stacked directives off the text front and dispatches each to
   `_director` before display. Zero directives = old behavior; the
   scene-data dict is never mutated (SceneDataDB caches it).
2. `VnDirector` (`godot/scripts/vn/VnDirector.gd`) is created once
   in `_build_layers` and drives the Background3D SubViewport
   camera via new hooks on `Background3D.gd`: `get_camera()`,
   `find_shot_marker(name)`, `has_locale_loaded()`,
   `restore_preset_vantage()`. A shot arriving before the deferred
   `load_location` finishes parks and retries up to 60 frames.
3. `[shot:establish]` falls back to the locale's CAMERA_PRESETS
   vantage when no `shot_establish` marker exists — every existing
   locale supports it with zero markup. closeup/insert with no
   marker = silent no-op (hold the current frame).
4. Letterbox: two ColorRects (z 95) inside GameEngine's own tree —
   NOT a CanvasLayer, so the F4 HUD sweep can't hide the picture.
   On for closeup/insert, off for establish. Panels are a bordered
   card (z 101) in the upper field; dialog owns the bottom.
5. Drift = FOV tighten at 2%/sec, floored at 86% of the shot's
   starting FOV. Cuts snap; nothing eases.
6. First directed locale: `kwik_stop.tscn` — five markers
   (insert_register / insert_door / insert_coffee / closeup_sam /
   closeup_customer). First directed scene:
   `vol6_ch1_shift_change.json` (five directives).
7. MoodCycler untouched — lights are the mood's job; the camera
   is the page's.
8. Panels dir: `godot/resources/vn/panels/*.json` (HeroImage
   schema). Missing file → bordered text card with the id.

## Portrait direction · the 3D heroes' shots (draft 1 · 2026-10-01)

The user, once the recovered heroes were in: "facial/bust close-ups
for dialogue, director precedence for best shots and psychology of the
shots and visual design." Until then every hero stood in one frame — a
3/4 thigh-up at a heroic upward angle, the generated models' A-pose
arms filling half of it (the Deck screenshot of John in the diner).

**Sizes** (`Portrait3D.SHOT_FRAMES`, framed from the figure, each with
its own lens — longer for closer, the 85-135 mm portrait lens):
wide (thigh-up) · medium (waist) · **mcu** (chest-up, the dialogue
single) · **cu** (head and shoulders) · **ecu** (the face). Cuts, not
moves — the comic grammar above holds for portraits too.

**Who picks** — `PortraitDirector.choose()` on every line, via
`CharLayer.direct_line()` (GameEngine calls it on narrate/say/think):

| situation | shot | precedent |
|---|---|---|
| a line of dialogue | mcu, eye level | the coverage single; Ozu's level lens |
| a charged line (angry/surprised, !, "…", the short hard line) | cu → ecu | Hitchcock: size = importance |
| sorrow, exhaustion | cu, high angle | the high angle takes power away |
| an authority speaking level or hard | low angle | Welles shooting Kane from the floor |
| nerves, demons | dutch 6° | The Third Man |
| the same speaker at the same pitch | hold | the jump-cut rule, applied to size |
| after a peak | one size back per line | let the shot breathe |
| a listener | a size wider than the speaker | coverage: weight on whoever talks |
| narration | mcu for all | the bust; nothing automatic goes wider |

Nothing automatic goes wider than the mcu: the models stand in A-pose
and the arms are not a shot. A writer can still order any frame:
`[portrait:medium]`, `[portrait:ecu low]`, `[portrait:cu dutch]` —
line-scoped, the speaker's shot only.

**Takes within ranges, lit by the room** (same day, the user: "the
camera doesn't have to be set for every shot, it can be randomly
allowed within a set area, same with lighting and shader effects and
post-processing on the portraits. contrast and work within the
scene"). Each new shot rolls a TAKE inside `Portrait3D.VARY` — yaw
±0.10 rad round the 3/4, elevation ±0.04, the subject ±4 % off-centre,
lens ±1.5°, dutch 4-8° either way, the key swung ±16° round the head,
energies ±10 %, contrast 1.02-1.16, saturation 0.90-1.08; a held shot
keeps its take (no twitch line to line). `Background3D.get_scene_light()`
reports the locale's strongest light, ambient and level; the portrait's
key and fill lean 55 % toward them, the RIM goes the other way (cool in
a warm room, warm in a cool one) so the figure separates, and dim rooms
get a dimmer face and a stronger rim. Each portrait has its own grade
(the Environment is local to the scene).

**2D portraits retired** (same day: "2D portraits should be on the way
out for now, except in special occasions, not with existing 2D
assets"): `CharLayer.PORTRAITS_2D = false` — a character without a
hero GLB gets no portrait (the dialogue box names them). A show node's
`"portrait_2d": "res://…"` opts ONE character into a special-occasion
image for the scene; the retired busts, compositions and placeholders
are never used.

**Sheet 41 verdict — the close sizes on 51 heroes.** mcu and cu landed
on nearly every face. The ecu missed on about a third: every model is
scaled to 1.8 m INCLUDING hair and hats, so a frame placed as a
fraction of height drops below big hair — Frasier's locs, Aria's hair,
the Frog's hat, the Stranger's hood filled the frame; Jimmy and Diego
cropped. `Portrait3D._measure_neck()` now finds each model's neck at
load (the narrowest slice of the mesh, 74-90 % of the height, slices
with ≥ 12 samples and ≥ 5 cm wide) and the cu and ecu frame from it
(`FACE_FRAMES`: ecu = neck −0.01 … +0.20 m, eyes on the upper third).
Measured headless: necks 1.50-1.54 m, 8-11 cm wide.

**Sheet 42 verdict — the face-anchored close sizes.** The ecu now lands
on the face for ~45 of 51 (Frasier's eyes behind his glasses, Aria under
her hair, Diego, Jimmy, the women with long hair). Two follow-ups:
short-haired men whose neck reads high (Jimmy, Thomas) sat low in the cu
under a band of empty headroom — the cu's top is capped 6 cm over the
figure, the ecu's at the crown, and the frame slides down instead; and
the Frog (all eye) and the Stranger (all hood) never get an automatic
ecu (`PortraitDirector.NO_ECU`; a writer's [portrait:ecu] still can).

**Sheet 43 verdict — the sizes did not step.** Seen at the true 300×320
aspect (a 16:9 montage squashes the faces — judge portraits square):
the mcu (0.62 m, a fraction of height) and the cu (0.53 m, neck-anchored)
were the same picture on all 51 heroes, so a push-in read as nothing;
the ecu found faces but sat low on some (Alice: eyes at the top edge).
Fixed: all three close sizes hang off the measured neck, 0.64 → 0.38 →
0.18 m, each top a set margin over the crown but never so high over the
neck that the chin leaves frame; and the camera aims at the measured
head (Meshy heads sit 0-5 cm forward of the figure's axis — small, but a
19° lens magnifies it). The Frog and the Stranger ecu frames on the
sheet are expected: the sheet forces every size; play caps them at cu.
The three `*_gnm` GLBs are not in the roster and are skipped by the sheet.

**The Deck, same day — four notes, four fixes.**
1. *"Need better positioning on Frasier"* — his locs count toward the
   1.80 m, so a frame cut as a fraction of height put his face behind
   the dialogue text. The close sizes are now EYE-ANCHORED: the eyes at
   30 % (mcu) / 36 % (cu) / 40 % (ecu) from the top, the top never more
   than a margin over the crown. The eye line per hero was read off
   sheet 43's ecu frames (`Portrait3D.SHEET43_ECU_EYE`; the frame's
   geometry and seed-7 take are known, so the height follows from the
   same neck reading). Typical eyes sit 10 cm over the narrowest slice;
   where that slice is the jaw (Aria, Tanya, Alice, Graciela, Sam,
   Coach, Gloria) 14-18 cm. Regenerate the table when a model changes.
2. *"Less motion" / "super shaky, motion sickness"* — the mood motion
   table was tuned for the old 34° thigh-up in a small box; heroes now
   fill half the screen on 19-26° lenses, and sway/drift were never
   scaled to the frame. Everything runs at `MOTION_GAIN` 0.3, angular
   motion scaled by the lens, and a tremor is a STARTLE that dies in
   ~1.5 s (the demon alone keeps shaking). CharLayer's idle bob, breath
   and parallax were cut to a whisper too (3D locales don't sway).
   "worried" → nervous was the vol 6 opening's constant tremor.
3. *"The models look kinda lame without post-processing and effects
   and mood direction"* — the locale renders through its own post
   stack; the hero was clean CG on top. A hero LOOK on the portrait's
   container (`portrait_demon_static.gdshader`, `look` path): lens
   fringe, grade, bloom, grain, an inner + outer rim glow in the room's
   key colour (the locale's neon edges, echoed), vignette, a fade at
   the base. `MOOD_LOOK` steers it (sad cools and greys, angry hardens
   and fringes, happy blooms warm); the room sets temperature, rim and
   shadow tint; eased, never cut. `tools/PortraitLookTest.tscn`
   renders it over a frame (needs a display: xvfb-run).
4. *"Character not in scene is present"* — see GameEngine: a bg in a
   DIFFERENT place clears the stage.

**Sheet 44 verdict (2026-10-02).** The eye-anchored sizes hold across
the cast: three distinct steps, eyes near the upper third, the ecu on
the face. The per-hero eye table is the thing to keep current —
regenerate it from an ecu sheet whenever a model is replaced.

NEXT (draft 2): the Deck verdict on the sizes per model (Meshy faces
sit at different heights — a per-model face offset table if the ecu
misses eyes); a catchlight for cu/ecu; matching the portrait's key to
the locale's (the diner is warm, the portrait key is cool); an
over-the-shoulder two-shot when two heroes trade lines.

## The art in the room · noticing + stillness (draft 1 · 2026-10-14)

The user: "since we have all this 2D art now, the visual novel director
needs to feature it but subtly. Building out quiet moments of stillness
using the game mechanics would be preferable." 532 hero-art pictures hang
in the rooms (HeroArt.gd). Two uses, both marker-free — the director
frames any placed picture from its quad (`_art_pose`: stand-off for
ART_FILL of the frame, a few degrees off square, slow ART_DRIFT push):

1. **NOTICING** (automatic, subtle). A NARRATION line with no `[shot:]`
   of its own that names a picture in the room by an object word
   (calendar, photo, mural, menu, poster, sign … — nouns only, never
   "face"/"table"/"board") holds on that picture for the line; the next
   line returns the frame it left. Once per picture per room visit,
   ART_COOLDOWN (6) lines between, never on dialogue, the author's cue
   always wins. With the text up the picture is framed small and HIGH
   (ART_FILL_TEXT 0.40, centre at 33 % of the screen) — clear of the box.
   ~120 lines across the story qualify before cooldowns.
2. **STILLNESS** (the player's). On a waiting line in a room with
   close-up pieces (roster `inspect`: meta-texts, art pieces, what the
   prose describes) a faint "◇ look · J" sits by the AUTO chip. J / pad
   Y (GamepadMgr's Y→J synth — one path) lets the text go; the camera
   settles on the nearest piece, nearest-first, centred, drifting; an
   italic caption names it; ◂ ▸ browse; J / advance / back return to
   EXACTLY the frame left (a noticing shot stays one). The music dips
   under the audio director's stillness bed (AudioMgr.enter_stillness:
   catalog tracks tagged `"moments": ["stillness"]`). Each piece seen is
   marked `art:<slug>` in SaveSystem's seen set. Auto-advance holds.

Not a cut grammar violation: noticing is a held frame like any insert;
stillness is the player's own camera.

## Voice rules for directing scripts

- Establish once per location change; do not re-establish on
  every beat.
- Insert BEFORE the text names the prop, not after — the comic
  shows, then the caption speaks.
- Closeups for decisions and reveals; hold them across the whole
  exchange, don't ping-pong between speakers.
- Drift is for dread and patience only. If everything drifts,
  nothing does.

## Recent lessons

### 2027-01-01 · no title cards: the title stands over the opening, and the opening has time

Andy, after playing: "let's lose the title cards, put the title text over the opening. some chapters need more room to breathe at the begining, like
high priestess. they jump straight in, Elicia stuck in the middle of furniture, etc."

- **A staged chapter opens on its own picture, never on a card.** `GameEngine.gd`, "The title over the opening": out of the black onto the stage, the
  title lettered over it (`TitleOver.gd`), some seconds with nobody speaking, then the first line. Place names inside a staged chapter (`interlude`
  nodes) come the same way, small, over the place they name. Chapters with no staged picture still have their card.
- **The first shot of a chapter is not the first line's shot.** Seven chapters began on the picture of their first sentence, so the reader was in somebody's
  face before knowing where they were. Give the place first: outside or the room with nobody in it (8 to 22 s, every shot moving), then let the person
  walk in, and the line with them. In the stage file: `"open": {"shots": [...], "title_s", "side", "high"}`; in a way in (PlaceOpening): `"room"`.
- **Letter the title where the picture is empty.** Centred, it lay on Frasier's face, on D'Ambrosio's own neon and on the Kwik Stop's sign. Look at each
  one and move it into the sky, the floor or the dark side (`side`, `high`).
- **A press never skips a title nobody has seen.** It brings it in at once; the next one goes on. Mouse, pad and keys are one path. Test it
  (`tools/OpeningPlay.tscn --press 1:mouse,3:pad,5:key`), and click through the whole chapter (`--through 0.5`): every place name is a place to get stuck.
- **"Stuck in the furniture" is measured, not looked for.** Two poses files and the room as voxels (`tools/figure/in_furniture.py`) found four walks of
  Elicia's through the table and the arm of the chair that no still had shown, 5 to 13 cm deep. A walk is two points and a straight line: route it
  round by a point in the aisle.
- **Somebody who was in the picture a cut ago is still there.** A shot with a person put away (`"here": false`) from an angle that sees where they stand
  makes them vanish. Show them, or turn the camera.
- **Open on the strongest place you have, not on the idea of one.** The first drafts of The High Priestess and The Empress opened on the river and on
  D'Ambrosio's from across the water. At 3440x1440 the river was a flat smear with posts for trees, and the riverfront is a painted relief: half a metre
  of camera and it tears (move the camera a metre and look). Andy the same evening: "chapters 0/1 exteriors still very 2D, not 3D enough". Both open
  inside their built rooms now. An outside goes first only where it stands up to a camera that travels metres (St. Jude's, the Kwik Stop, Harmony Creek).
- **Two shots that are one camera move: the first must arrive.** With "over" longer than the shot is shown, the next one starts somewhere else and the
  soft cut doubles every lamp.
- **The stage's clock is not the wall's.** Under 20 pictures a second the stage slows so that nobody jumps. Whatever waits for its shots has to count by
  its step (`most_step`), or the last shot is cut off on a slow machine.

### 2026-12-20 · a voice on the line is marked on the line (pass 802)

**What happened.** 37 lines of Carlos calling from Houston, five of Tem's
from the cabin, five of Marina's from Eugene and four of a dispatcher's
played as if the caller stood in the room. Nothing marked them `"via"`.
That meant no phone futz, a speaker turn toward someone not there, and a
generic closeup booked to the caller's name. One remote line carried the
face frame of a person in the cabin.

**The rules.**
- Every line spoken from somewhere else carries `"via": "call"` (or
  `"text"`, `"letter"`). The scan: a say line by a character the scene
  never shows, within a few lines of "phone / called / picked up / rang /
  answered / hung up". Read each one. The caller who later walks in
  (vol 5 ch 7 Jimmy, vol 7 ch 8 Tem) drops `via` at the door.
- A closeup cue on a `via` line frames the LISTENER. GameEngine no longer
  books the generic face to the caller. Never cue a face frame of someone
  else in the room for a remote voice.

### 2026-12-19 · a line that leaves the building needs a set, and a thought does not turn the camera (pass 797)

**What happened.** Vol 5 ch 11 ends on six lines in "the lobby of the
high-rise three blocks back": Dean smoking outside the no smoking sign,
the desk clerk, the elevator to nine-fifteen. They played on Anna's
studio upstairs because no such set existed. A scan for narration that
opens on a place ("In the parking lot, ...", "In the Civic ...") with no
cut found two more: vol 6 ch 10's 38 lines in the Centro lot at 7 AM ran
on the dock apron before dawn, and vol 6 ch 13's "In the Civic he sits"
ran in the kitchen he had just left.

**The rules.**
- A line that names where it is ("In the X, ...", "Outside, on the
  porch rail", "In the Civic") is a cut. Find the view (`grep` the presets
  for the place) and cue `[view:]` on that line. When the place has no set,
  build one. A missing set is the defect, not the cue.
- A new set that serves two areas (the plaza and the lobby) names the
  second area's wide `shot_establish__<preset>`, not `shot_establish_b`.
  A plain `_b` joins the first area's establishing rotation
  (`VnDirector._rotation_marker`), and ch 11's "[shot:establish]" on the
  plaza view rotated to the lobby's wide.
- Run `wrong_room_audit.py` after a `[view:]`. It flagged the elevator
  insert under the plaza preset (32 m off, in the lobby's area). The fix
  was a `[view:houston_tower_lobby]` on that line.
- A thought is a point of view. Turning to the thinker on `think`
  lines was tried and reverted. In vol 6 ch 3 n25, Sam's log of her
  father's first sip ("his first sip of coffee. He makes a small grunt")
  holds on HIM, and turning to her face would lose what she is watching.
  Spoken lines turn the camera. Thoughts hold it on what the thinker sees.

### 2026-12-07 · a scene's mood carries across its cuts — and renders are resumes (pass 611)

**What happened.** Every set has its own MoodCycler. A cut to another set
started that set at its default look; the `[mood:]` cued earlier in the
scene did not follow. The review renders never showed it: VnLineShot
starts the engine at a line through the save resume, which re-asserts the
last mood. Fifty cuts made in passes 605-606 were checked that way.

**The rules.**
- `GameEngine._live_mood` re-applies the scene's last mood to every set it
  loads. A new chapter starts clear; cue `[mood:]` on its first line.
- To change the grade on a cut, cue `[mood:]` on the cut's line (after the
  `[view:]`): it is applied after the carried one.
- When a fix concerns state that lives across lines (mood, shot holds,
  panels, trip level), verify it with `VnLineShot --next k` from a line
  before the change. The default render only proves the resume.

### 2026-12-07 · an insert lasts three lines unless the lines name it (pass 609)

**What happened.** An eight-line description of one bowl cut back to the
room at line four: `VnDirector.INSERT_HOLD` is 3 (the cue's line and two
more), extended only while a line contains the cue's word; a `say` ends it
at once; and a trailing `~` is a camera drift, not a hold.

**The rules.**
- For a description longer than three lines, repeat the cue every third
  line — or cue a word the lines keep using.
- Do NOT fill every gap between two cues of the same object: read it. Of
  37 such gaps, 35 were the text looking away (a party's arrivals between
  two looks at the cake) and the room was the right frame.
- A dialogue line after an insert returns to the room by design; put the
  object's cue on the narration line, not before a `say`.

### 2026-12-07 · a sweep of the town is a cut per house, and each house needs its night (pass 605)

**What happened.** A chapter's closing paragraph — "In Maya's grandmother's
house ... In a hospital recovery room ... In the Henderson house ..." — is
written as a montage and played as nineteen lines in the room the scene
before it ended in. The two lines that did carry a cue (`insert couch`)
resolved to that room's couch: the wrong family's, unlit.

**The rules.**
- A line that opens "In <another place>," or names a household the scene
  is not in, is a CUT: give it `[view:<that place>]` (an inline view is
  allowed in a voiced chapter). Read the last twenty lines of every chapter
  for this — the sweep is a habit of the text's (vol6 ch7, ch22_sunday).
- Before cutting to a set, render it at the hour the line gives. Most sets
  have one daytime rig; a night twin is `env` (a night sky) + `strip` of
  every directional + one motivated practical left on. Four of seven here
  needed one.
- An object cue in a montage line resolves in the CURRENT view. If the
  place has no set, cut to its exterior and drop the cue rather than let a
  like-named prop in the wrong house stand in.

### 2026-12-07 · a wrapped thing is wrapped until the line that opens it (pass 599)

**What happened.** Finn's wax-paper package was built OPEN, its three
charred pieces laid out, for the chapter it arrives in. He opens it at line
97 of 139; two of the three pieces are in his coat pocket until then; and at
108 he pockets all of it. Three earlier `insert package` cues showed the
reveal.

**The rules.**
- For anything that arrives closed — a package, a box, an envelope, a bag,
  a case — find the line that opens it and the line that puts it away. The
  set needs the CLOSED state first; the open state is a twin from the
  opening line; "away" is a third if the story clears the table.
- Check an `insert X` cue EARLIER than the reveal against what the frame
  shows at that moment, not at the chapter's end.
- A cue tried on a marker with the right NAME can still be the wrong
  thing (a crow on a traffic signal for a crow on a car roof). Render one
  frame before keeping any cue added from an orphan-marker list.

### 2026-12-07 · a set's stations are frames; walk the chapter's nouns against the marker list (pass 594)

**What happened.** Kestrel Mountain was built with a hut, a stream with a
plank, a stone bench and a hedge — the chapter's four stations — and had
frames for the bowl and the hedge only. The diner's two counter mugs were
modelled for two lines and had no frame. Each was found by a random render
that showed the establishing frame under a line about something else.

**The rules.**
- After building a set from a chapter, list the chapter's PLACES and THINGS
  in order ("the first station was a stone hut") and check each has a
  marker and a cue. `grep shot_insert <scene>.tscn` against the builder's
  docstring is ten minutes.
- A closeup in a set with one generic closeup frame goes to that frame,
  wherever the speaker is. A speaker who is somewhere particular (on the
  bench in the hut) needs a named closeup there.
- When a line names the object and the NEXT line has the cue, move or
  repeat the cue: the long line is the one being read.
- `insert X~` holds across the lines that keep looking at X.

### 2026-12-06 · a vehicle view is ONE vehicle; check whose it is in every scene that uses it (pass 590)

**What happened.** `cabin_road_truck` was Finn's truck, dressed for the one
chapter it was built for (his crow on the dash, his duffel on the seat). The
view's name says "truck", so three later drives were pointed at it — two of
them in Kai's truck, one at night. Per's whole confession played beside
Finn's crow.

**The rules.**
- For each `bg` that is a vehicle interior, read the line that puts the
  characters in it ("They went down to Kai's truck"). Whose vehicle, who is
  in which seat, what is on the seat between them, what hour.
- Dress belongs to the owner and the scene, not the view: a second owner is
  a second set of parts on the same spot (`KaiTruck_*__ct_kai`, the presets
  strip the first owner's prefix), not the first one with a few things hidden.
- A passenger means the passenger seat is empty of luggage.
- A night drive needs its own preset: env, headlights, a gauge glow. The
  mood stack will not make a daylit cab into ten at night.

### 2026-12-06 · an empty box in a render is a finding (pass 578)
- A verification frame for a line I had just prefixed with `[view:]` came
  back with an EMPTY text box. The easy reading was "my prefix broke the
  line" or "the capture was early". Rendering an UNTOUCHED sibling (another
  bracketed slug line in the same interlude) showed the same empty box: the
  typewriter counted every `[...]` as markup, so a line written in brackets
  had zero characters to reveal and the game showed nothing until a click.
- When a frame shows something wrong that the change should not have
  caused, render a line the change did not touch before explaining it away.
  If the sibling is wrong too, it is the game's bug, and older than the
  pass.
- Text the engine measures in two places (the label's own parser, and a
  hand counter beside it) must agree on what is markup. The label prints an
  unknown tag as text; the counter now skips only the tags the label knows.

### 2026-12-06 · a table that serves several chapters is laid for ONE of them at a time (pass 574)
- Bianca's four-thirty kitchen carried Monday's French toast, Friday's
  kolaches, Sunday's cereal and stationery all at once, in every chapter
  that used the room: each line's insert was right and the table behind it
  was a week deep. When a set's props come from more than one chapter, list
  the chapters that play in it (bg and `[view:]` segments), read each
  segment for what is on the table THAT morning, and give each a view:
  `tools/view_twin.py` for the view, a view tag on each prop, a
  VIEW_GROUPS group for what several views share (the night yard, the
  lights that are on). Light is state too: "She does not, this morning,
  turn on the lamp" is a view with the lamp's light out of it.
- Before writing "the set has no X", grep the builder for X. Pass 573's
  note said D'Ambrosio's had no hundred and no folded note; it had both
  and a frame for them — the two lines were simply uncued.

### 2026-12-04 · check who is on screen in reading order, not by jumping to the line (pass 513)
- VnLineShot's plain mode fast-forwards to a line (the save resume): it
  re-asserts the shows, the place and the last shot, but it does not run the
  per-line rules — the cast's idle step-out among them. A figure the text
  has left reads as still standing there. When the question is "who is on
  screen here", render from a few lines before with `--next k`, which
  advances as a reader does.
- A phone call's far party has no exit in many scenes. Do not guess an exit
  from "hung up" (the one who hangs up is often in the room); put the lines
  after the call on the near party's things — the inserts step the portraits
  back, and the idle rule takes the caller out before the wide returns.

### 2026-12-04 · check an eye line against the pupils, not against itself (pass 495)
- A frame that PUTS a computed point on a guide line will always show the
  point on the line. The pair sheets drew each hero's computed eye line and
  it sat at 35 % for every face, while the faces' real eyes were 2 cm apart:
  the guide checked the arithmetic, not the face. Check a reading against
  something it did not produce — here the pupils, front-on, with 1 cm ticks
  (`bash godot/tools/portrait_review.sh --eyes`).
- A table read by eye from one take goes stale as models are regenerated; a
  measure re-reads each model. Let the measure lead and keep the table for
  what the measure cannot read (shades, a hood).
- Anything that scales or zooms a portrait must do it ABOUT THE EYES: the
  CharLayer step-in grew about 0.26 of the slot (eyes at 0.35), the mood
  zoom about the frame's centre — each moved one face off the line the
  others held. A move along the lens→eyes ray (a dolly for a zoom) keeps the
  eyes exactly where they are.

### 2026-11-27 · what vol 7's close-ups taught (passes 471-474)
- A cue's WORD is matched against part NAMES: name the parts by what the
  prose calls them, and name the neighbours so they do not steal the word
  (the annex window was "Kitchenette_Window" and the counter
  "Kitch_Counter", so "kitchenette" framed the window; the shut drawers
  were "Dresser_Drawer_*" beside the open one the line meant).
- When a line says a thing is somewhere and the builder never put it
  there, build it — and check the line's numbers first ("Two other
  vehicles" meant his own truck was the third; the lot had only two).
- In a map-like set (the Estuary 7 template) a build the line says
  "rendered" must render: a glyph cube and a label are not a cove or an
  office building.
- The director lifts an insert's aim point toward the top of the frame;
  a tall subject above its aim gets cut. Put the aim on the part the line
  quotes (the sign's words, the stencil's top line) or pull the camera
  back until the whole subject fits at the gate's aim.

### 2026-11-27 · words a line quotes, and scenes nobody plays (pass 471)
- When a line QUOTES the words on a thing ("The door said, in stenciled
  letters: NO ENTRY ..."), the close-up must let the player read them. Bars
  standing in for letters fail the stranger test every time; the words go
  on the surface as a Label3D (shaded, discard for paint/chalk/stencil),
  and the camera faces that surface — check which face the line's viewer
  sees, not which face the builder happened to dress.
- When a line says several things look at ONE point ("The four crows were
  looking at Roy's chair"), build them looking at that point — each gets
  its own direction to the target, not a shared "forward" — and give the
  frame the target too.
- Before rendering a band, check each row's scene is in
  resources/scenes/index.json. Five vol 7 scene files are not; their lines
  never play, and three of 44 frames came back "no scene".

### 2026-11-26 · what vol 6's 231 one-line close-ups taught (pass 470)
- Across passes 466-470, about one cue in six was on a line with nothing to
  frame: a body part, a memory, a person, a speech line, a place named only
  as a location. The text-focus pass that authored them matched NOUNS; the
  test that catches them is "can a camera point at this, in this room, now?"
- About one in eight framed a real object that did not read: a slab, a box,
  a colour lost on its ground (navy on a dark floor, beige on a beige wall).
  The fix is almost always the object's parts and its contrast, rarely the
  camera.
- About one in twenty showed the right object from the wrong side (a pack
  facing the wall, a guitar facing away): turn the prop, not the camera.

### 2026-11-26 · read the band's lines before its frames (pass 469)
- Printing every cued line of a band (cue word + text) while it renders
  finds most failures before a frame comes back: speech lines with insert
  cues, body parts ("hand on her hand"), lists of things not in the room
  (Jesse's notes on Diego's phone), places named only as a location ("above
  the nook"). About half of a band's failures are of this kind.
- A cue tag in JSON may sit before an escaped quote (`[shot:insert x]\"She`):
  edit by loading the node's text and replacing its JSON-encoded form, never
  by a hand-typed literal.
- A pack, a book, a bag: give it a FACE and turn the face to the camera. The
  backpack's first rebuild faced the door; from the room it was a red box
  with a black stripe.

### 2026-11-26 · a cue needs an object the camera can find (pass 468)
- Before cueing an insert, ask whether the line's object exists in the set
  as a THING at that moment. Hands, a held toy, a watcher, an inner state,
  a passing car seat — none can be framed; a closeup of the person or no
  cue serves the line better than the nearest part with the same word.
- A "beat" cutaway (a pause line: "Another beat.", "She thinks for a beat.")
  works only when the cut lands on something the scene has already placed
  in the viewer's mind (the porch light she is sitting under). A random
  street object reads as an error.
- `marker_reaim.py --tight` re-aims to whatever its cue word matches: a part
  named `Sort_Stack` captured the `sort` marker. When the reaim names a
  subject you did not expect, the cue word is the problem, not the aim.
- A big appliance's cluster centre is its BODY: "on the stove, the kettle"
  aimed at the stove frames the oven door, and the director's lift (the aim
  point placed 36 % from the top) pushes the stovetop off the top edge. Cue
  the small thing on the big one (`kettle`), not the big one.

### 2026-11-25 · read the sentence before building its subject (pass 458)

- **"hand" is not always a hand.** "The cut was the hand Kai had seen in the
  lid of the box" — the carver's hand, his style. A frame on a carved hand in
  the lid was half built before the lines around it were read. Before adding
  geometry for a cue, read three lines either side and grep the object's
  first description (ch10 says the lid has a spiral).
- **Order of events decides the state.** "His phone pings" precedes "He puts
  the phone face-down on the carpet": the prop named Phone_Facedown was built
  for the later line and played black under the earlier one.
- **One marker cannot serve two doors.** `shot_insert_door` at the strip mall
  faced the Foxhole; ch14's door is the unit's, behind it. A view-specific
  marker (`shot_insert_door__<view>`) keeps both.
- **A material and a container:** iced tea needs the glass to be glass (alpha)
  and the tea to be tea (amber) or the pair reads as wood.

### 2026-11-25 · the cue word can name the wrong thing in the right room (pass 457)

- **"kerosene" is the lamp, not the can.** Three lines about kerosene LIGHT
  framed the fuel can by the door because the can was the only part with the
  word in its name. When a cue is a material or a quality (kerosene, cedar,
  coffee), ask which object the sentence is lit by, drunk from or made of.
- **A notebook in a vision is not the notebook in the room.** "the boy's
  notebook" was in the basement Kai had just been seeing; the cabin has
  another. Cues on remembered, dreamed or reported objects come off.
- **A frame can stand in the right place and face the wrong way.** The
  rotary phone's dial faced the wall; the desk phone's keys faced away. Build
  the prop toward the marker that will read it, and render it once.
- **The same object in the next room.** The cabin's bowls, the bakery's
  bowls; every phone; the loaf at Lena's and the loaf at Board Lords. When a
  prop is rebuilt, grep the other builders for its twins before closing.

### 2026-11-25 · the second 48: boxes and word matches (pass 456)

- **One fault, every room.** Six of 48 failures were the same dark slab
  called a phone. Fix the class (a shared prop, swapped in by script, the
  gates run after) rather than the six frames.
- **Numbers and memories make false cues.** "insert twenty" sat on "six
  twenty-two" and "twenty-two customers"; "insert phone" on a remembered
  call; "insert door" on a door Jesse is thinking about in another building.
  Read the line: the cue must be a thing in THIS room, NOW.
- **A view is a time as well as a place.** `jesse_bedroom_late` is the room
  after "He turns off the lamp"; nine lines before it (he plays, he writes)
  were in it. Put the lamp-lit view on the bg and cut to the dark one on the
  line that turns the lamp off.
- **A panel and a close-up share the top of the frame.** The director puts an
  insert's subject at 36 % from the top, where an open panel sits. The panel
  now hides while the insert shows something it does not name.

### 2026-11-25 · small things need macro frames; two doors need two cues (pass 455)

- **Frame at the object's real size.** The bell-piece is "the size of his
  thumb": a 0.6 m insert shows a dot however well it is carved. Build it true
  and stand the lens 0.3 m off at fov 22. The rule of thumb: the subject
  should fill a third of the frame's height.
- **One cue word, two objects, is two cues.** "insert door" in the portal
  chapter was the landing door AND "a door on the room's far side": the far
  door is `insert far_door` with its own marker. Same for "coffee" that is
  the pot on the counter (`insert pot`) and the cup on the table.
- **A dark subject wants a light ground, and the camera can find one.** Finn's
  crow was lost against the bed; dropping the lens to the chair back's height
  and looking level put the wall behind it. Try the frame before adding a
  light the text does not give.
- **A moved part takes its markers with it.** The tower door's window moved to
  above the handle (the text) and `shot_insert_window` was 32 degrees off: run
  the aim gate after every builder change, not only for the cue being fixed.

### 2026-11-25 · the stranger test, run on the frames that matter most (pass 454)

- **Rank the close-ups by lines, read from the top.** 48 (set, cue) pairs
  carry about 450 lines. Rendering one line of each and asking "would a
  stranger name the object?" found ten failures the aim / obstruction gates
  all pass: the gates prove the lens points at the part, not that the part is
  the thing.
- **When the frame fails, look for what the TEXT has that the set lacks.**
  The dock close-up framed a floor stripe because the set had no dock door;
  the text names it nine times (goes out, opens, closes, unlocked, keys,
  pushed open). The coffee close-up framed a tube because there was no pot;
  the text pours from one. Grep the verbs around the cue before touching the
  camera.
- **A cue is a word; check it means the object.** "insert dock" sat on four
  lines about the dock as a place, "insert cedar" on "the cedar roof" and
  "how cedar held what it had to hold". Dropped — the wide is the right frame.
- **An insert holds until something releases it.** The line after "goes out
  the dock door" is "The dock is empty": it needs `[shot:establish]` or the
  door stays on screen over the empty apron.
- **A thing that is only there for some lines is a twin view** (Kai's crow on
  the bowl, n76–87): `view_twin.py FROM TO --scenes file:<line>`, the return
  `[view:FROM]` by hand on the line the story returns on, the builder parts
  tagged to the twin, parts both views share moved to a VIEW_GROUP.
- **Lit screens are bright vertex colour**, not emission: a phone reads when
  its screen is the brightest thing on the desk and carries the shapes of
  what the line says (call buttons, message bubbles).

### 2026-11-25 · the cue names the thing; the frame must find its face (pass 453)

- **What happened:** three inserts passed every gate and framed the wrong
  part of the right object: a counter's trim strip for "the till", a
  door's push bar for "the bell over the diner door", a truck's tail
  corner and one wheel for "her father pulls into the lot".
- **Why:** the aim gate's subject is "the matching part nearest the lens",
  and a thing's nearest part is its edge. A marker placed close gets trim.
- **And the object has to be the object.** The first re-frame of the till
  was reported as reading; the user: "That doesn't read as a register."
  The frame was right and the prop was four dark boxes. A close-up's
  subject is judged by one question — would a stranger name it from this
  frame? — and when the answer is no, the fix is the builder (here a shared
  helper, nine rooms), not the camera. Do not report "reads as X" for a
  silhouette that only its part names identify.
- **Rule:** cue the NOUN THE LINE IS ABOUT (the bell, not the door it hangs
  over), and stand far enough back that the whole thing is the frame —
  for a machine or a vehicle, on the side its face is on (a register's
  display and drawer face the shop; from the cashier's side it is a dark
  box).

### 2026-11-21 · a dream is a place: the line changes the room (pass 447)

- **What happened:** Diego dreams of the grocery's loading dock twice (vol
  6 ch10, ch16) — eleven and nine lines of "the dock is the dock ... the
  haze is, in the dream, only a few miles out" — and both played over his
  bed. Every gate passed: no line carried a cue the bedroom lacked. The
  chapters are voiced, so the fix "add a bg node" was closed.
- **Why:** the room a line plays in was only ever set by a node, and a
  voiced chapter's node list is frozen. The gap had been on the roadmap for
  three passes as "NEXT" while each playtest batch worked around it.
- **Rule:** when the prose says where we are and the picture is somewhere
  else, that is a missing place change — a dream, a memory, a phone call's
  other end, "meanwhile". Read for "dreams of", "remembers", "is back in",
  "across town". In a voiced chapter cut with `[view:preset]` on the line,
  and put the old room's `[view:]` on the line that returns. A mood set
  inside the segment (`dream_blur`) ends with the return cut, because the
  room's own look loads with it — without the cut it runs on to the next
  mood cue (ch10's blur covered eight waking lines).
- **Gate (pass 449):** `dream_place_audit.py` — a dream that starts in
  present-tense narration changes the room within two lines or is judged.
  Reading the rule back over the corpus found three more (the stockroom,
  the kitchen, the Gas & Go at night); a rule found by one frame is a
  search to run before the pass closes.
- **Montage (pass 451):** a run of lines that goes round the town a line
  at a time ("Sam, at the Kwik Stop, is on shift. Ben is at football.") is
  a montage: `[view:preset dissolve]` on each line, the room's own view on
  the line that returns. Check each target view for another chapter's
  dressing before using it (the Caldwell yard view carries a birthday
  cake). The music does not follow an inline view: it is a cut of the
  picture, not a change of place.
- **Rule (tools):** one meaning, one reader. The tag went into the engine
  and 28 tools in the same pass, through one helper, with the reports
  compared before and after — a tag only the engine understood would have
  left every room-tracking gate judging the dream lines against the bedroom.

### 2026-11-15 · a cue word can be a verb: "register" (pass 388)

- **What happened:** "Mark and Lucy, at the table, *register* Stan's
  comment" and "she *registers* the shape of a person's situation" both
  cut to the Kwik Stop's cash register. Of fourteen `insert register`
  cues, eight framed the till on a line about something else: a man
  coming in, Sam taking out her phone, Sam not crying at the counter.
- **Why:** the cues were placed from the noun's presence in the room, not
  from what the line is ABOUT. The same trap waits for "watch", "check",
  "file", "case", "box", "light", "plant", "stand", "table" (to table a
  motion), "set".
- **Rule:** before cueing an insert, say the line's subject in one word.
  If it is a person, the frame is that person (or the room); if it is a
  thing, it is the thing the line handles ("her phone, on the counter
  beside the register" is the phone). A thing named in passing is the
  set, not the shot.

### 2026-11-15 · cut to a thing when the text has it in the room (pass 387)

- **What happened:** vol 6 ch14 cued `insert flyer` on "The kid coming up
  the driveway is… with a stack of paper flyers held against his chest"
  — seven lines before the kid hands Jesse one — and the set kept the
  flyer pinned by the door, where the text never puts it ("He sets the
  flyer on the workbench"). The cut showed an object the scene did not
  have yet, in a place it never is.
- **Rule:** a cue's object word is not enough; ask WHO HOLDS IT on that
  line. Before the hand-over the picture is the kid and the driveway;
  after it, the flyer. And the prop stands where the text last leaves it.
- **Same pass:** "The garage door is open because…" framed a jamb and a
  shelf (a marker written from the word "door", aimed at the nearest
  part named Door_*). The line's picture is the open garage; it is taken
  from the driveway now. A sentence about a whole thing wants the whole
  thing in the frame.

### 2026-11-14 · a frame's name is not its picture: read what it frames, then read the frame (pass 380)
- Before giving a line an unused insert, ask the aim gate what the marker
  frames (`subject` of the part it resolves to) and read the builder's
  comment for the line it was made for. "bag" was a paper bag from ch18,
  not the duffel; "crow" in the Subaru set was the crow on the gas
  station's light, a line played in another set; "five" was a
  five-dollar bill; "hands" is the worn patch on a table.
- Then render it. Of 28 cued, 3 were too dark to read and 3 framed the
  wrong part of the right thing (a bed leg; a scoreboard from 3 m). A
  cue to a murky frame is worse than no cue.
- Do not cue a prop the text does not have (a sandwich on the table of a
  man who has forgotten to eat) or one that contradicts it (a crow on
  the roof for "on the dashboard"). List them; they are set notes.
- An insert holds while the following lines keep naming its subject. When
  the subject LEAVES in the text ("Then it took off"), cut back wide on
  that line or it sits there for three more.
- (pass 383) The whole cast steps OUT for an insert — a translucent face
  over a tabletop is worse than in or out — and a spoken line that does
  not name the object ends the look: the speaker stands in the room.
  **The user, 2026-11-15: "No ghosts on objects."** Settled: nothing
  translucent of a person is ever laid over an object the camera has
  cut to. Do not bring back a partial step-back.
  Read a rule as a RUN of lines (room · object · room · object · room),
  not as one frame.

### 2026-11-14 · a group needs a middle; a child's line wants a child's lens (passes 377-378)
- An `insert` of several people is judged like any insert: the nearest
  one's cluster must be on the axis. Four ladies spread over five metres
  have no middle — stand them in one knot (within a metre and a half) and
  aim at it. People named in a line stand TOGETHER in the set.
- Vol 5 ch5 §I is told by a seven-year-old: the frames of the grown-ups
  are from 1.15 to 1.2 m, looking up. Take the lens's height from who is
  looking.
- A face frame for someone who ENTERS looks at where they enter from (the
  church's doors), not at the room behind the speaker: "Mr. Quentin Paul"
  had been a parked car.
- When every person in a stretch of lines is walking, the view of it has
  their things and not them (the arrival at the wall).

### 2026-11-14 · look for the crowd the text names; change a view in place when the chapter already cuts there (pass 375)
- A scan found the Foxhole: every line with crowd words ("a room of about
  a hundred and ten people") against the figures in that line's view. Run
  it after any pass that adds a view; read the hits, the word list is
  noisy ("packed a bag").
- If the chapter already has a `bg` node where the state changes, change
  that node's view and add nothing: voice files, trip beats and saves are
  keyed to node indexes. Insert a node only when the change falls inside
  a run of lines.
- A room of a hundred needs LANES before it needs people: mark where each
  lens stands and the line it looks along, and generate the crowd around
  them. Over-the-heads frames want the lens at 2.1 m or more and no raised
  arm within a metre.
- A club from the back wall is silhouettes against the stage. Give the
  dark side of a room its own practical (a neon over the high-tops) before
  cutting to someone standing there.
- Do not name a figure for a cast member unless a `closeup <name>` frame
  in that view is meant for it: a part called Chess became the subject of
  the room's `closeup chess` frame, 164 degrees behind it.

### 2026-11-14 · a morning is several views; say who is in which with one letter each (pass 374)
- The vigil's morning is five views of one alley (6:59, 7:15, 10:45,
  11:00, 11:30). The builder's table gives every figure and prop the
  letters of the views it is in ("gvab"); a helper turns that into the
  view's tag or a view group's. Reading the table against the text is the
  staging check: who has arrived, who has gone, what is in whose hands.
- Before a `bg` node goes into a chapter, check what is keyed to its node
  indexes: VOICE FILES (`assets/audio/voice/<scene>/<NNN>`), trip beats,
  jumps and choices. None for ch20 and ch21; a chapter with voice lines
  needs its files renumbered with it.
- When a cue is removed, look at what it leaves: the alley's `seat` frame
  had one cue, on "the passenger seat" of a wagon. The frame went with it.
- A person who stands in the line of sight of their own prop hides it:
  the crow on Finn's right shoulder was behind his head from every frame
  on the alley's side. Put the thing on the camera's side of the person.

### 2026-11-14 · a crowd is a VIEW with its own frames, staged by the clock (pass 373)
- When the text fills a place ("perhaps thirty-five people in the
  alley"), build the people as a view of the set (`<set>_<state>`, parts
  tagged for it) and switch with a `bg` node at the line. Check first
  what is keyed to node indexes (trip beats, jumps, choices) — two
  inserted nodes moved a trip beat.
- The plain view's frames are authored for the empty place: a crowd view
  takes its own closeup pair (over the heads, from a wall), its own wides
  (pin them: `[shot:establish b]`, a bare `[shot:establish]` picks ONE
  variant per chapter by hash), and its own inserts. Leave the ground in
  front of the subject open — nobody stands with their back to the
  picture — and put the lenses there.
- Stage by the clock. A figure standing at the crate from the first line
  of the view is there before the line that walks her down the alley. If
  one view must cover the arrivals, leave out the person the lines are
  still bringing in; her portrait is the picture of her.
- A frame of forearms from the side reads as nothing. The object the
  hands hold, or the place it left (the row on the crate with a gap), is
  the frame.
- Read EVERY cue of the chapter, not only the new ones: the pass found
  the face's eyes cropped at the line where they open, a wall insert that
  looked at the wrong wall, and a coffee cue on another coffee.

### 2026-11-13 · a resume must replay the director's STATE, not the last cue (pass 369)

- **What happened.** `_fast_forward_to` remembered "the last [shot:] seen"
  and applied it. That is right for a close-up (held until the next cue)
  and wrong for an insert, which play leaves after INSERT_HOLD lines. A
  save loaded eight lines after an insert opened on the insert.
- **How it was found.** VnLineShot jumps to a line the way a load does, so
  every set-reading render since pass 347 has been a RESUME render. A
  frame that looks wrong for its line is either a wrong cut or a replay
  that differs from play — check which before touching the marker.
- **The rule.** Anything the director decides line by line (an insert's
  hold, a long-hold cut-away, a noticing shot) is state. The replay either
  simulates it from the lines it skipped, with the director's own counting
  function, or the resume shows a frame play never did.
- **A removed prop has dependents.** Deleting the Pit Stop's indoor prints
  broke two roster pictures that hid them; hero_art_placement_audit said
  so (NO-STANDIN). Grep the roster (`"hide"`), the .tscn markers and the
  audits' kept-lists for a part's name before deleting it.

### 2026-11-13 · cueing by the word is a proposal; one in four fails when read (pass 367)

- **What happened.** 52 uncued lines named the object of an orphan insert
  marker. Every one passed shot_marker_audit, wrong_room_audit and
  marker_aim. Rendered and read, 13 were wrong: six too dark to read, four
  where the WORD matched and the object did not (`lids` = eyelids, not can
  lids; `paint` = the painted face, not the cans; the crow on a car roof,
  not the crow on the traffic light; the dog "at Bill's feet" shown on the
  couch), a blank elevator wall, an abstract top-down bed, and two frames
  so tight they were unreadable (fixed by re-aiming).
- **The rule.** A word match is a candidate list. The cut exists when the
  frame has been rendered ON ITS LINE and read against the sentence: is it
  this object, at this moment of the scene, lit enough to see? Keep a
  count of what was tried and dropped; it is the honest measure of the
  pass.
- **Order of objects in a scene matters.** A prop is modelled in ONE state
  (the packet already on the seat; the dog already on the couch). An
  insert may only be cued from the line where the text puts the object in
  that state — earlier lines show the future.
- **After moving a prop for a gate, re-render the whole set.** Pass 364
  moved a truck out of the travel lane and into another insert's
  foreground; marker_aim and vantage_obstruction stayed green (the
  subject was still on axis, the camera still clear) while the frame
  became a black flank. Found a day later by the dark-frame sweep.

### 2026-11-13 · an insert can land in the wrong room too; a marker with no cue is a frame nobody sees (pass 366)

- **What happened.** wrong_room_audit checked closeups and exempted
  inserts: "an insert IS a cut to wherever the object is." Nine inserts
  cut to the wrong room for months with every gate green: a bathroom line
  ("razors found behind the mirror") to another room's dresser mirror, an
  upstairs bedroom to the living room's television a floor down, a
  parking-lot van to a different van 275 m away, a tower's ground doors
  to its fourth-floor landing.
- **Why.** One .tscn holds several rooms; a cue resolves by marker NAME.
  The first pass to need "a mirror" authors the plain `shot_insert_mirror`
  in ITS room; a later chapter in another room of the same file cues
  `insert mirror`, shot_marker_audit finds a marker (not blind), and the
  cut goes to the first room.
- **The rule.** In a .tscn that serves more than one preset, an object
  marker is authored for its preset: `shot_insert_<id>__<preset>`. A
  plain marker is for an object every preset of the file can honestly cut
  to. wrong_room_audit now reports a plain-marker insert that stands in
  another preset's area or on another storey; each is read by render and
  either fixed or recorded in KEPT_INSERT with the reason.
- **Found the same way: frames nobody sees.** The motel pool ("Red silt
  settles on the skin of the water"), the motel television and the gas
  station's ice chest each had a marker, authored for a line, and no cue
  on that line — while a WRONG line elsewhere cued the pool. 223 insert
  markers in 86 scenes are reached by no cue. Authoring a marker is half
  the job: cue the line in the same pass, and read the frame.
- **How the sweep found it.** The dark-frame sweep listed a TV in a dark
  room under a bedroom preset. The frame was dark because it was the
  wrong room. A dark frame is a question about the cut before it is a
  question about the light.

### 2026-11-10 · a probe that calls the function has not pressed the button (pass 327)

- **What happened.** "making choices in the menu still breaks the game."
  Pass 326 found two real breaks (the choice list off the bottom, TEXT SIZE
  emptying the box) and neither was it. The options panel opened UNDER the
  pause menu while taking its clicks, and Escape left it over a running
  story. The probe written for pass 326 opened the panel by calling
  `_open_settings()` and pressed options by emitting `pressed`: layering,
  hit-testing and Escape never ran.
- **Rules.**
  1. A UI probe moves the pointer and clicks (`push_input`, canvas
     coordinates), asks what is under the pointer before it clicks
     (`gui_get_hovered_control`), and presses the keys a reader presses.
     Calling the handler tests the handler.
  2. A panel opened from another panel rises over it when it opens and
     takes Escape first. z_index decides what is SEEN, tree order decides
     what is CLICKED: when they disagree, one panel is visible and another
     is live.
  3. When a fix tests right and the user still sees the fault, the next
     question is "is the fix on that machine?" — and the game must be able
     to answer it on its own screen (the build line), not the user.
  4. A pixel test must first be made deaf to everything that is not the
     subject: five of five first findings in `VnRevealTest` were its own.
  5. What worked before is the first candidate for the fix. The riverboat
     "used to be a functional model": restore the path that made it, before
     inventing a new one.
  6. Which flank a lone figure takes is direction, per view
     (`resources/vn/portrait_sides.json`): the text sits opposite, so name
     the views whose lower left is the picture.

### 2026-11-10 · the text box is laid out ONCE, before the first character (pass 326)

- **What happened.** A half-typed word ran past the plate's right edge and
  then dropped a line; a four-line passage lost its last line off the bottom
  of the screen; TEXT SIZE in the options emptied the box; auto-play stopped
  at every title card and waited up to 12 s after a long line.
- **Rules.**
  1. The body holds the WHOLE line and reveals it (`visible_characters`,
     after shaping). Never set a label to a growing substring: wrapping is
     decided by what is in the label.
  2. Nothing that decides the layout may still be moving when the fit is
     measured. The column snaps; only the plate glides. A tween on a
     label's width is a re-wrap on every frame.
  3. The box grows before the type shrinks; the fit is measured on the
     hidden twin, never on the body.
  4. A rebuilt text box takes its line back (`_rebuild_keeping_line`).
  5. Timing follows the clock: characters per frame, not one a frame.
  6. AUTO has one pause, counted once (`_auto_hold`), and every state that
     waits for a key needs an AUTO way out (the title card had none).
  6b. A list is fitted to the screen it is on. A Control placed with
     PRESET_CENTER and no height grows DOWN from the centre
     (`grow_vertical` defaults to END): set GROW_DIRECTION_BOTH, and give a
     list of unknown length a fit ladder and a scroll of last resort. The
     choice column ran off the bottom for any hub over five options.
  7. Test what the reader sees happen (`VnChoiceProbe` clicks the first and
     last option of every choice in the game): `VnTypeTest` checks every FRAME of
     the typing, `VnAutoPlayProbe` reads a scene on the clock,
     `VnOptionsProbe` presses every option over a line. A rested-line
     screenshot (VnLineShot) cannot see any of these.
  8. A headless run's delta is capped and its audio and frame-post-draw
     never finish: time by the game's own clock, and do not read a stall
     behind a voice or a dissolve there as a bug.

### 2026-11-09 · a portrait that moves is the same portrait; hide where the show stood (pass 312)

- **What happened:** the user kept seeing portraits "cutting out and not
  transitioning smoothly", after a pass that retired 76 flickering staging
  nodes. Two faults sat under the scripts. A character re-shown at another
  slot became a NEW portrait (fade out at one edge, fade in at the other).
  And over a 3D set a "center" show is placed at an edge slot, so `hide
  center` hid nothing: the portrait lingered until something replaced it.
- **Rule:** staging changes are MOTION, not cuts. A portrait leaving a slot is
  held a couple of lines; if the script brings the character back, the same
  node slides from where it stood. Any remap of a script's slot (centre →
  edge) must also remap the script's hide (slot "asked").
- **Gate:** `tools/audit/portrait_motion_audit.py` simulates the stage the way
  CharLayer plays it (report); the unit test drives CharLayer alone with
  special-2D stand-ins, since this container has no hero models.

### 2026-11-08 · a painting has parts; name them so a line can point (pass 308)

**What happened:** on a 2D painting, `[shot:insert X]` pushed in on a spot
seeded from the id's hash, so no line could aim at what it names, and the
paintings' long holds (a 140-line classroom, an 80-line pool) had only the
painting's own drift. resources/vn/painting_spots.json now names a
picture's parts (`{"<bg src>": {"<id>": [u, v(, zoom)]}}`); an insert
whose id the picture names pushes in on it.

**Rule:** read the picture on a 10x10 grid, name each spot for the word
the line uses (the clock, the raven, "sky smoke"), and cue it only on a
line that names it. Give the spot's REAL place: the engine brings it to
centre across and 0.38 down (above the text box), clamped to the margin
the zoom opens — so a spot in the bottom fifth (a bottle in the gutter)
can't climb clear of the box; cue something else on that line.
Zoom 1.5 by default, 2.0 at most (past it the picture blurs). Engine-test
with VnLineShot `--next 1 --wait 200` and read the frame; FRAME2D in the
log shows the push. painting_spot_audit holds the file and the cues to
each other.

### 2026-11-08 · sweep the frames the cues use; a gate must resolve the way the engine does (pass 306)

**What happened:** every gate was at zero, yet a sweep of every cue frame
(rendered, luminance measured, darkest first) found frames no one could
read: a fridge insert on a black couch, a crow under a dark roof, a door
4.9 m from any lamp, a window 198 m down the road. And four sets rendered
NO frames: the marker audit had counted a marker suffixed for another
area of the same geometry as cover, while the director skips such a
marker and borrows a substitute. Two "glass" walls were slabs: a pane
built at alpha 1.0 never becomes glass, so the Pacific behind the monitor
room and the drinks in the Dabney fridges could never show.

**Rule:** existence gates ask the engine's question (`<name>__<this
preset>`, else the plain name), never "does any marker with this stem
exist". Brightness is not a gate: rank by luminance, then read by eye.
Darkness the text names ("in the dark", a darkroom's safelight) stays.
Fix the rest in this order: (1) re-aim to where the light is, (2) cut to
another object the same line names, (3) light it from a fixture that is
already in the set (a porch bulb, the moon in the window). Glass is
written below alpha 0.98, and something is modelled behind it. The sweep is `tools/audit/dark_frame_sweep.py` (pass 307): run it in
the background after any lighting or framing pass, and read the top of
its list by eye.

### 2026-11-07 · a planner may place cuts; only read frames may be in its list (pass 303)

**What happened:** about a hundred chapters of essay-like narration held
one frame for 12–44 lines. Hand-placing every cut would take passes; a
planner placed them (a cut about every five lines, at a line naming a
frame's object, else rotation). Its mistakes all came from its INPUT, not
its placement: a frame name typed wrong (blind), a frame from another
area of the same scene (237 m off), a run on a second set in the same
chapter.

**Rule:** the planner's frame list is only frames rendered under that
preset and read by eye; it runs pinned to one preset; closeups go on
narration only. shot_marker and wrong_room both at zero before any
commit — read their output, don't just run them. Dialogue scenes stay
hand-cut (shot / reverse on the speakers' own lines).

### 2026-11-06 · measure what the engine plays, not what the file says (pass 300)

**What happened:** two hold scans read each `bg` node's `src` as
written. Most of vols 1–4 name a painting that `bg_places.json` swaps
for a 3D set at load, so 98 chapters that play on sets were counted as
paintings and never measured; a pass reported "none over 12" while the
river turn held one frame for 62 lines.

**Rule:** any scan of what the player sees resolves the data the way
the engine does (`resolve_bg` → `bg_places.json`, `by_scene` first)
before it counts. The engine's resolver is the definition; a scan's
own reading of the file is a guess.

**And the floor under direction:** a picture with no camera and a set
with no cues both hold for ever. Both now ease on by themselves at a
turn in the text after 6 (painting) / 8 (set) lines, to frames that
were read by eye, slowly. That is a floor; the hand cue at the line
that turns is still the bar.

### 2026-11-06 · the gates pass a black face — read a new people's frame before cueing it (pass 299)

**What happened:** the lighthouse base got a new `closeup person` pair
for V's memory of the place (vol2 ch4). marker_aim passed it (the
marker sees its subject, the column) and so did wrong_room (it is
under 12 m from the preset camera). Rendered under the preset, the
frame was near-black: dark columns against a dark sky, and nothing
for a portrait to stand in front of.

**Rule:** a new people's frame is rendered and read before any cue
uses it, as inserts already are (2026-10-24). When the frame does not
read and the room cannot light it without inventing a practical the
text doesn't name, drop the frame and cut the hold on the objects the
prose names (the padlock, the column) and the wide. A dark closeup is
worse than the hold it breaks.

### 2026-11-05 · a change of place is a transition the text chooses; a hide fades

- **The user:** "I want a portrait fade in and out, the hard cuts and
  disappearances feel weird in spots. Fades, stylized transitions, also
  possible. Fade in and out into scenes. Director can use the text for
  context."
- **What was hard:** a scene FILE change already fades through the veil, but
  a `bg` node inside a scene swapped the picture in one frame and
  `hide_all` deleted every portrait in the same frame; a script's own
  bare `hide` deleted them too.
- **Now:** a `bg` node that changes the view (another place, or another
  view of one set — the porch → the cabin's table) plays a transition and
  holds the story until it is done. `"transition"` on the node wins
  (`dissolve` | `fade` | `flash` | `cut`); else GameEngine reads the line
  before and the lines after: a dream / memory / vision → a pale FLASH;
  time passing (later, the next morning, a clock time, a weekday, a "—"
  break) → a FADE through black; the action carrying on (went into, came
  out, followed, inside, through the door) → a DISSOLVE of the last frame
  into the new one; otherwise a fade. Portraits clear under the cover. A
  bare `hide` fades its portraits out. The save-resume fast-forward stays
  instant.
- **Watch for:** flash words that are only facts ("bypassed thirty years
  ago" fired the first draft); keep the flash list to dreams, memories and
  visions. Check in the engine: `VnLineShot --shots <scene>:<node> --next 4`
  and grep `[GameEngine] TRANSITION`.


### 2026-11-05 · move to a near frame, cut to a far one; faces always cut (pass 296)

- **The user:** "Background is always cutting when other options may be
  better. Pans for nearby views, etc."
- **What changed:** VnDirector reaches a frame NEAR the one on screen (≤ 3.2 m
  between lenses, ≤ ~55° between view axes) by moving there — an eased
  pan/dolly of 0.55–1.5 s, timed by the distance and the turn — and the return
  to the room's own wide moves the same way (`Background3D.preset_vantage_
  transform`; a preset with a `camera_track` keeps its hard restore).
- **What stays a cut:** closeup → closeup (two speakers' frames at one table
  are often under a metre apart; a swing on every line read as seasick in the
  first test — shot / reverse-shot is a cut), any jump past the limits, and the
  first frame after a page turn. The same frame cued again is a no-op.
- **Check it in the engine:** `tools/VnLineShot.tscn --shots <scene>:<node>
  --next 14` and grep the log for `[VnDirector] MOVE`.


### 2026-11-05 · a hold is local; cut the stretch, not the chapter (pass 296)

- **What happened:** a scan of vols 5–7 for the longest run of lines on one
  frame found 64 of 207 chapters holding twelve lines or more, the worst for
  24 (Kai's ride, Hans's family history, Tem's instructions before the stick).
  `shot_seed --light` helped four of the first six and none of the rest: its
  budget is chapter-wide (cues ≤ nodes / 6), and these chapters are dense with
  cues overall while one stretch sits uncut. 334 cues placed by hand brought
  the longest hold to 12; 0 lines changed but the cues.
- **Rules that held:**
  - A two-hander cuts on the speaker's line, to the speaker. A monologue cuts
    at its turns: to the room (`establish_b/_c`) at a change of subject, back
    to the speaker at a reveal, to an object only when the line names one on
    THIS set (the bread Hans names, the cap Tem names, the cordless Carlos is
    on).
  - Never cut to a listener's closeup on a line someone else says: the
    speaker's portrait would stand on the listener's side of the room (two
    of these slipped in and were moved to the wide).
  - wrong_room catches a closeup that lands far off: a ride (Maya home at
    dusk) has no conversation spot, so its frames are the road's inserts and
    wide, not a closeup.
- **Also:** a closeup that resolves to NO person frame borrows any closeup in
  the area's pool — in the Salty Tome's shop and kitchenette that pool was the
  cat, the counter and the wall face, so 31 people's closeups cut to objects.
  A per-preset pair (`marker_author.py --closeup[-b] --preset <id> <locale>`)
  fixes it; check `find_cast_closeup` / `shot_markers_of_type`, not marker
  names, when asking whether a room has a person frame (a pair suffixed for
  ANOTHER area does not count).


### 2026-10-27 · text never crosses a face; a phone stands where no one does (pass 201)

**Context:** once the eyes moved to mid-screen, the 44 % reading box ran its text across chins. The column also leaned toward the speaker, onto them. Diego's thread stood on Maya's portrait, and the message printed twice.

**Rule:**
- The box starts below the chin line (~31 % of the screen).
- The text column takes the side without a portrait, centred when there is none or both.
- Anything else standing on screen (the phone) claims its side the same way.
- A text message reads in the phone only; never repeat it in the box.
- Check a layout change on a VnLineShot replay of a line with a portrait AND a phone, not on an empty frame.

### 2026-10-27 · an insert is a glance; close-ups move with the vantage (pass 190)

**Context:** "that insert never leaves the scene once it is shown." A replay
of vol6 ch12 (`VnLineShot`) showed `[panel:off]` working. The camera was the
problem: the Speak & Spell insert held for eight lines, through the drawer,
the lights and the deposit slip. Separately, moving the football field's
preset camera to the home sideline left its close-up pair 54 m away, back by
the old south-gate vantage. That was 38 cues cutting across the stadium.

**Rule:** an insert holds its own line plus two (`INSERT_HOLD`). It holds
longer only while lines name its subject or an open panel shows the same
thing; then the director returns to the room's wide. When a preset's camera
moves, author `shot_closeup_person[_b]__<preset>` at the new conversation
spot and RENDER them. `marker_author --closeup` satisfies the audit, but its
first picks had a down-marker pole through the face and a railing behind it.

### 2026-10-27 · a voice by phone is not a person in the room; the eyes sit at the centre

**Context:** Deck screenshots: Diego standing in the Kwik Stop because his
texts were `say` lines (a say from someone absent auto-spawns them); eyes
~30 % down the screen with crowns at the top bar; the lens below the eye line
looking up at every face.

**Rule:** a line that arrives by phone carries `"via": "text"` or `"call"`.
It shows as the phone (PhoneThread), and the sender is never staged. Faces
sit with the eyes at the screen's centre or just above, the camera at their
eye height. Framing caps must never pull the eyes back up. Check a framing
change on the cast sheet's `_eyes.json`, not by eye.

### 2026-10-27 · a generic face cue on a speaker's line belongs on the speaker's own frame (pass 181)

**Context:** The scripts cue faces two ways: a NAMED closeup (`[shot:closeup
tem]`) and the generic pair (`[shot:closeup person]` / `person_b`) that
alternates for shot / reverse-shot. The generic pair resolves to two fixed
frames whoever speaks, so in a four-hander (Lena's apartment: Lena, Tem,
Finn, Kai) every speaker sat in front of the same two backdrops — while
the room already had a frame authored at each of their seats. Survey: 1,067
generic face cues on SAY lines, 497 of them by a speaker who has a named
frame in that room.

**Rule:** the director takes the speaker of a `say` line (GameEngine hands
`char` over before the line's directives) and cuts a generic person /
person_b cue to `shot_closeup_<speaker>` when the room has it IN THE SAME
AREA: the `__<preset>` override, or the plain marker only when the preset
also uses the plain pair (a preset that overrides its pair — the cabin's
porch, the Tome's alley — lives in a second area, and the plain named
frames stand in the first). Names normalise ("Mr. Henderson" →
`mr_henderson`). Narration and unnamed speakers keep the pair. The fix is
one rule in code, not 497 cue edits, and new chapters get it for free;
`wrong_room_audit` resolves the same way. Before routing hundreds of cues
to frames that were authored for a handful, montage those frames.

### 2026-10-25 · a `bg` cut inserted before a choice moves every goto after it (pass 176)

**Context:** The directing passes (170–171) added `{"t":"bg","src":"3d:…"}`
nodes to nineteen chapters so a room cuts to the preset the prose is in.
A choice's `opts[].goto` is a NODE INDEX. Each insert shifted every later
node by one and the gotos stayed: seven branches in five chapters landed
at or before their own choice (the choice re-opened forever), and the rest
of the gotos after an insert landed one line early without any audit
noticing. `vn_target_audit` caught the seven — at the END of the full
suite, which the directing passes had never run; they ran the marker gates
only.

**Rule:** inserting ANY node into a chapter is a story edit, not a camera
edit. After it: (1) remap every `goto` / `check.pass` / `check.fail` at or
after the insertion point by +1 per inserted node (align the old and new
node lists and move each target to its node's new index — as text edits,
never a json.dump); (2) run `vn_target_audit.py` and `wrong_room_audit.py`
before the commit. `run_changed_audits.sh` already sends any
`resources/scenes` change to the full suite; let it. Cue text added inside
an existing line (`[shot:insert x]`) moves nothing and needs none of this.

### 2026-10-24 · the audits pass a black frame — a night room's inserts need the night's practicals

- **Context:** pass 174, vol 5 by montage. Natalie's night (ch12 Hanged,
  ch18 Moon, 62 cues) had passed every marker audit: aim, obstruction,
  wrong-room. Rendered, its four inserts were black — the card, the deck,
  the desk, the door — because the night preset's practicals (the scarf
  lamp, the bedside, a 0.45 rug candle) never reached the low table or
  the front door, and the card marker stood at the window 4.5 m from the
  table it cued.
- **Rule:** a marker is finished when it has been RENDERED under the
  preset its chapter loads (`TripPaintTest --preset <night preset>
  --marker shot_x`), not when the audits pass; the audits see geometry,
  not light. A night preset carries a practical for every insert its
  chapters cue (suffixed `__<night preset>` so the day stays as lit),
  and an insert's camera sits 0.6–1.0 m from the object the cue names —
  the card where the cards are laid, not across the room.
- **Montage per room, not per pass.** Houston's seven and Graustark's
  thirty-three read as authored; Natalie's four did not. The failures
  cluster by room and by hour, so render a whole room's markers at once
  and read the sheet before trusting any of them.


### 2026-10-24 · a set that got its finish gets its cuts — the directing program follows the drafting program

- **The user: "Start directing the visual novel to match the improved
  locations."** The drafting program had carried the Chau house to draft
  4 (pass 164–166) while its two chapters still played three held wides
  off 2D keys. The direction is the second half of every set pass.
- **The room's new things need a camera before they need a cue.** Mrs.
  Chau's room existed since draft 1 (a bed, a dresser, a mirror) but no
  preset stood in it; "pulls at her bangs in the mirror" had nowhere to
  cut. A new preset is cheap (ten lines in Background3D); author it from
  the chapter's line, then the insert.
- **Name the geometry for the cue.** `marker_aim_audit` finds a marker's
  subject by name: `shot_insert_computer` was a MISAIM with the CRT's
  parts called Steven_CRT_*. The fix is in the builder (Steven_Computer_
  Screen), not a looser cue — the prose says computer.
- **Aim by two points.** `pitch = atan2(dy, hypot(dx, dz))`,
  `yaw = atan2(-dx, -dz)` from a camera point 0.6–1.0 m off the object to
  a target on it; the hand-guessed rotations of the first three markers
  happened to pass, the fourth (the mirror, re-aimed to take in the
  dresser top) was computed. Render the marker montage (TripPaintTest
  --preset X --marker shot_x) and look before trusting the numbers.
- **One insert, then come back.** An insert holds until the next cue, so
  the line after it carries `[shot:establish]` unless the next line is
  a `bg` cut.


### 2026-10-14 · a local variable hid a new static; Godot caught it, the linters did not

- `HeroArt.apply()` counts with a local `var placed: int`; a new
  `static var placed: Array` was invisible inside it and
  `placed.append(...)` compiled against the int — Godot: "append() not
  found in base int". gdparse and gdinfer_check both passed it. Run the
  change in the engine (a SceneTree test script, xvfb + opengl3) before
  shipping anything the VN loads; name statics so they cannot collide
  (`placed_art`).

### 2026-10-12 · the camera follows the narrator's inventory

- **The user: "The director should be focusing on the items in Diego's
  room as they are being called out by the narrator."** The prologue
  walks his empty room object by object — the duffel, the three shirts
  and the boots, the water glass and the textbook, Sam's photograph in
  the mirror — and the camera held one wide shot (only the bed was cued).
  The director cuts only on `[shot:...]` cues; a line that names an
  object with no cue leaves the frame where it was.
- **Rule: a narrated line that names a thing in the room cuts to it.**
  One `[shot:insert <x>]` per line, a `shot_insert_<x>` marker per
  object, the marker aimed so the object FILLS the frame (a mirror with
  the photo as a corner square is a mirror shot; aim at the photo).
  Repeated mentions within three lines do not re-cut. A line that
  gathers several objects back into the room ("The photograph is still
  there. The duffel bag is still there ... Diego Ramos is not.") is a
  WIDE, not an insert.
- **Not every noun is a cut.** Objects inside a dream, inside a quoted
  letter, or in another place being remembered stay uncued.
- **`tools/audit/narrated_object_audit.py [locale]`** lists every uncued
  narrate line that names an object the room already has an insert for
  (repeat mentions suppressed). It is a report: read each line. Run it
  before and after a room's pass; repo-wide it lists ~1,500 lines.
- **The same report finds wrong rooms.** Bianca's bedtime lines in ch23
  matched Diego's `window` — they were playing over his room because the
  chapter never cut the background. A narrated object that matches the
  WRONG room's markers is a missing `bg` node.

### 2026-10-04 · a montage staged on one background shows one face — switch rooms per vignette

- Judgement (vol 5 ch 20) is a montage: Erica in Houston, John in
  Montreal, Dante at the helm, Jimmy in the empty room, Natalie, Doug
  at the Iron Crow, the Roberts, Elicia, Nicola in the car. It was
  staged on the wreck preset, so every `[shot:closeup X]` fell to the
  director's substitute pool — and the pool held ONE closeup: the
  Child by the river. Ten characters, one picture. A chapter that
  travels gets a `{"t":"bg"}` node at each vignette's first line
  (ch 5 already did it for four rooms); each switch is cheap (the
  PackedScene is cached), and the cues inside are re-pointed at what
  THAT room has (`closeup douglas`, not `doug`; `insert phone`, not a
  stray `insert smoke_ring`).
- **Stage a chapter on the preset where its establishes happen.** The
  Star ran on the cottage preset while five of its seven `[shot:
  establish]` lines are at the wall; every establish cut to the
  cottage. Count where the establishes are before choosing `bg`.
- **A place visited inside a chapter is a `wide <id>` marker, not an
  establish.** "At the threshold of her makeshift shelter" and "She
  closed the door of the shotgun house" are scenes in a second place;
  `[shot:wide threshold]` / `[shot:wide house]` cut there and leave
  the chapter's establish (the wall) for the lines that are at the
  wall. `wrong_room_audit` checks only RESOLVED closeups — a blind
  closeup's substitute is unaudited, so author the closeups a chapter
  asks for (`shot_closeup_joanna`, per-preset overrides) rather than
  trusting the pool.
- **A passenger's camera sits at SEATED eye height** — cushion top +
  ~0.72 m — and the cabin must have the car's real headroom. Miriam's
  Subaru first put Natalie's eye 0.52 m over the cushion under a roof
  0.89 m up: two seatbacks filled the frame and the road was a sliver.
  Raised to 1.36 under a 1.62 roof, the frame looks over the seats and
  through the gap — the shot the prose describes.

### 2026-10-02 · re-aim a marker from the PROSE: a camera point and a target point, never a rotation by hand

- The Deck: "direction still isn't strong at all, vol 5. camera and
  director attention not where they should be." Rendering every
  `[shot:]` marker of a locale into one montage (`TripPaintTest
  --preset X --marker shot_x`, one PNG each, tiled) showed why: markers
  were authored as position + a guessed rotation, and the subject was
  often not in frame at all — Natalie's `insert card` framed a plant
  and a stool, `closeup natalie` a bare wall at arm's length, the
  riverboat's `insert window` sat BETWEEN DECKS looking up at a table's
  underside, Houston's `insert monitor` looked at the monitor's back.
- The fix is per shot, from the chapter's cue line: pick the camera
  point and the TARGET point in godot coordinates (blender (x, y, z) →
  godot (x, z, −y)), and let `aim()` make the rotation:
  `pitch = atan2(dy, hypot(dx, dz))`, `yaw = atan2(−dx, −dz)`. Write
  the tscn block by regex on `position`/`transform`, `rotation`,
  `metadata/fov`; find the block's END as the next `[node` or EOF (a
  blank-line search raised on the last block and silently wrote
  nothing — the render then showed the OLD aims and nearly passed as
  the new ones).
- An insert's camera sits 0.6–1.0 m from the object, 30–50° down,
  fov 34–42, oblique along the surface (never plan-view). A close-up's
  marker is a BACKDROP for the overlaid portrait: the room behind the
  speaker 3–5 m deep (Dante: his father's clock; Erica: her office's
  second monitor and files; Natalie: the sofa, the window, the door),
  not the wall at arm's length.
- Then `marker_aim_audit` and `vantage_obstruction_audit --markers X`
  must both be clean: the aim audit found `Natalies_Phone` claiming the
  `closeup natalie` cue (renamed `Her_Phone`); the obstruction audit
  casts the new aims.
- PER-PRESET OVERRIDES WIN. A marker named `<shot>__<preset_id>` is
  the one used while that preset is loaded, and the plain `<shot>`
  only the fallback — so re-aiming the plain marker changes nothing
  for that preset. The diner's Empress room had
  `shot_closeup_dean__dambrosios_formal` standing past the port wall
  (copied from the auto person frames) overriding a plain Dean marker
  I had carefully re-aimed; two renders of "the same" marker were
  identical before I found it. `grep -c "<shot>"` the tscn first: a
  count of 2 means an override exists.
- The obstruction audit is the LAST gate, after the render looks right:
  Houston's contract insert read well three times and was wrong three
  times — the lens inside the south wall (a blank frame), then the
  chair back across the line, then the banker's box, then the lens
  INSIDE a filing cabinet (a dark bar at frame-left that looked like a
  door jamb). Each move came from the audit's named obstructor, not
  from the picture.
- What a render shows that the numbers do not: the thing you aimed at
  may be INSIDE another part (Natalie's phone in the counter slab), or
  the glass you aimed through may be a wall (see _SHADER_VISUALS
  2026-10-02 (vi)). Judge the montage before the audit.

### 2026-09-19 · a check's pass must land somewhere the fail does not; a flag set by every path remembers nothing

- **Decorative checks.** Two empathy checks had pass and fail pointing
  at the same node: the plate promised a test and the game could not
  tell. The fix is one node — a `think` beat the pass alone reaches
  before the shared line — spliced in by raw text with every
  goto/pass/fail after it bumped. `vn_skill_audit` counts these as
  DECORATIVE; keep it at zero.
- **Unconditional flags.** `vol7_ch7_apology_heard` was a `flag` node
  at the end of a scene every player passes through: set on every
  path, so any `when_flag` callback would fire for everyone. A flag
  is a memory only when a CHOICE sets it — put `"flag"` on the option
  (the engine applies opt flags), remove the node, and read it with a
  when_flag line AND its when_not_flag twin so both players get a
  sentence that knows what they did. Roy's scene is the model: Finn
  clears the bowls two ways.
- **THE INVENTORY is flags with a prefix.** `item:<name>` in `_flags`
  — no new save shape, no new node type. `"item"` on an option picks
  up (TAKEN toast, HUD strip), `"drop_item"` uses up, `"needs_item"`
  hides the option until held. A pick-up verb belongs on a coin (it
  hides itself like any verb); the use belongs on a LATER choice with
  `needs_item`, and the use should set a flag a later line reads, or
  the item vanished for nothing. The capacitor is the model: pocketed
  at the bench, fitted under the river, remembered at the scene's end.
- **A coin is a contiguous block, and a helper builds it.** Place
  narrate (optional) · the coin · (branch narrate, `jump goto` back)
  per verb; the exit's goto is the old node the block displaced. In a
  scene with no index references the splice needs no bumping; the
  target gate confirms every goto lands on a line. Three shipped this
  way in one pass (jukebox, workbench, stove).
- **Indices nobody checked.** vol1_ch1_s2 sent two of its three
  branches to `jump vol1_end` (the volume ended before the replies);
  vol2_graveyard's first option pointed two nodes back and re-opened
  itself. Seventy-one hand-typed targets and no gate — until
  `vn_target_audit.py`: BACKWARD, OOB, ONTO_END and SELF at zero,
  ONTO_JUMP as info (a silence option may jump). When you splice a
  node in, this is the gate that catches the goto you forgot to bump.
- **Splicing a scene.** Insert at the file's own indentation (the
  vol 7 files use one-space and four-space styles both), bump
  `"goto"/"pass"/"fail"` ≥ the index, re-point the check's pass,
  validate with json.loads and compare every old node's text to its
  shifted twin before writing. Never re-serialize the file.

### 2026-09-17 · SKILLS EARN — the check nobody could pass

- **Draw the game layer before designing it.** `consequence_map.py`
  lists every choice, flag and check in reading order; the first
  drawing found that the five skills had no source. They started at
  zero, loaded from the save, filled dots on the HUD, and were read by
  five checks — and no node type raised one. Every "[EMPATHY] …"
  option in the game was a fail branch with a label on it.
- **The choice is the practice.** An option with `"skill"` trains it
  by one when taken; the label shows the skill the way a check shows
  its ask, minus the number. Tagging rule across the 28 choices:
  listening and waiting are empathy, looking and asking-why are
  logic, restraint and leaving-it are composure, the reply and the
  ask are rhetoric, the uncanny is signal. About one option in three
  carries a skill; a choice with every option tagged is a stat screen.
- **Once per option per playthrough.** The vol 1 diner hub loops back
  to its seven explorations; without the guard "Read the laminated
  menu" is a logic mill. The spent keys ride in `_flags` so they save.
- **A check's difficulty is the earnable, not a number that sounded
  right.** `logic 9` in the second scene of the game; `empathy 6` with
  three earnable. Re-sized to two-thirds of what the reader can have
  before the scene; `vn_skill_audit.py` gates CANNOT_PASS at zero so a
  new check is sized by the same arithmetic.
- **Forty-three flags are set and never read.** A choice the game
  never remembers is a choice that did not happen. The map lists them
  as loose; paying them off — one `when_flag` line later in the volume
  that knows what the reader did — is the next design draft, vol 7
  first.

### 2026-09-15 · THE LENS — a rig, not more discipline

- **Every framing was math-verified and none had been seen.** 871
  markers aim- and obstruction-audited to half a degree, and the two
  Deck screenshots that existed each found a defect in minutes (a
  directive on a title card; a room the prose had left). The fix is
  `tools/VnContactSheet.tscn`: it renders `qa/contact_manifest.json`
  through the SAME nodes the VN uses — Background3D for the rooms,
  Portrait3D for the cast — one frame per preset × mood (the
  establish), one per marker the preset owns under the chapter's
  primary mood, one per hero GLB × expression. 1,559 frames; JPEG at
  0.82 for rooms, PNG for the transparent portraits.
- **The manifest is generated, and committed.** `contact_manifest.py`
  reads the presets' own scene paths (the orphan-tscn lesson), the
  moods the chapters actually cue under each preset (top two, so a
  room is seen the way its chapter lights it), and the markers each
  preset OWNS with the per-preset suffix rule. The Deck run needs no
  Python.
- **Frames travel on an orphan branch.** A sheet is a few hundred MB;
  `contact_push.sh` writes a throwaway index + orphan commit to
  `qa/contact` and force-pushes it, so the working branch carries
  nothing and there is no history to bloat. Claude reads them with
  `git show origin/qa/contact:…`.
- **What a frame is not.** The SubViewport's texture: room, lights,
  the locale's own PostProcess. Not THE TRIP, not the box, not the
  busts — the sheet is the set and the framing, and the window's
  layers stay the user's screenshots' job.
- **NEXT:** the first run will find a settle count wrong somewhere;
  a per-frame sidecar with the camera pose; THE TRIP as an optional
  second pass.

### 2026-09-12 · ONE PAGE AT A TIME — the box was shrinking the font

Deck read: "some sections have too much text on screen at once and it
gets too small and cramped. Those may need to be made into multiple."

- **The box was already doing the cramping.** `DialogueBox` keeps its
  full 34 px body up to 260 visible characters and then AUTO-FITS —
  steps the font toward half size until the whole passage fits the
  box. 2,219 narrate / say / think nodes were over 260; the longest,
  the Judgement's New Orleans paragraph, was 1,566 characters — a
  17 px wall of type over the picture. The engine's fallback is what
  the Deck saw; the data was asking it to.
- **The fix is pages, not a smaller floor.** `page_split.py` packs
  sentences greedily to 230 characters, breaking a sentence past 300
  at the em dash / semicolon / comma nearest its middle, then at a
  conjunction, then at any space (a page turn mid-list reads; a wall
  does not). 2,155 nodes in 226 files became 3,306 extra pages.
  Directives stay on the first page (a cut fires once), `voice` stays
  on the first page, `char` / `expr` / `when_flag` copy to every page.
- **Node indices are load-bearing.** Choice `goto`, choice
  `check.pass` / `.fail` and jump `goto` reference node INDICES; every
  one was re-pointed to the first page of the node it named and the
  story audit's range checks confirmed them. A save file's node index
  lands a few lines off inside a split chapter, once.
- **Splice by span, never re-serialise.** 211 of 313 scene files do
  not round-trip byte-for-byte through json.dumps. Each node's exact
  span comes from `json.JSONDecoder.raw_decode`; only those spans are
  replaced, pages are dumped in the node's own key order and the
  file's own indent, and the result is parsed before it is written.
- **Two audits measured in nodes, and a page is not a node.** The
  inside/out audit's "a window in the last two lines" look-back and
  the mood audit's three-node opening window both shifted after the
  split without a word of prose changing. Both now measure in what
  they mean: four pages, and 450 characters.
- New gate `page_length_audit.py`: no narrate / say / think page over
  300 visible characters (the two `[fade]` passages excused). 19,054
  pages, zero.
- **A voiced passage now spans pages, and `_advance` stopped the
  voice on every page.** The recording is the whole passage and
  lives on the first page; after the split, page two silenced it.
  `_advance` now keeps the voice playing while the NEXT node is an
  unvoiced text page — a node with its own voice, anything that is
  not text, a choice and the scene end still stop it. (Cutting a
  recording mid-sentence on advance was the worse behaviour anyway.)
- **The author's blank line is a page.** 93 of the long nodes carried
  `\n\n` paragraph breaks inside them — the Moon's 1,221-character
  opening had eight — and the first split packed those paragraphs
  together by sentence count, losing the rhythm the author had set
  ("He settled in." was meant to stand alone). Redone from the
  pre-split state: a blank line inside a node is a HARD page
  boundary, and a `[fade …]…[/fade]` span is one unit rather than a
  reason not to split at all. 2,155 nodes → 3,460 extra pages (up
  from 3,306), the World's finale now nine pages of one line each.
- **The seeder's units are pages now, and that is right.** HOLD_MAX
  and the run measure count nodes; a three-page paragraph is three
  nodes. Re-seeded vols 5–7 in light mode: 450 cues, chapters with a
  run over 20 PAGES 11 → 4 — cuts land at speaker changes and
  anchors as before, just measured against what is on screen. If the
  Deck says it cuts too often, HOLD_MAX is one constant.


### 2026-09-12 · PER-PRESET MARKERS — one .tscn, several rooms

- **A marker resolved by name from the whole .tscn does not know
  which room the scene is in.** salty_tome_interior.tscn is the shop,
  the kitchenette AND the alley; the diner is the counter and the
  formal room; lake_palestine is the shore and the dock; vehicle_cab
  is inside the cab and beside it. The 2026-09-10 pass gave every
  room ONE person/person_b pair at the first preset's look-point, and
  VnDirector borrowed it for every cast closeup in the file — so a
  scene on the dock cut to a face at the shore 15.7 m away, the
  formal room's `closeup nicola` cut to the counter 23 m away, the
  World's `closeup child` at the ruins cut 272 m across graustark.
  **70 wrong-room closeups in 21 chapters**, every one placed by a
  pass declared done.
- **The convention: `<marker>__<preset_id>`.** `Background3D.find_
  shot_marker(name)` tries `name__<loaded preset>` first, then the
  plain name; `shot_markers_of_type` builds the borrow pool the same
  way (a marker suffixed for ANOTHER preset is not in this room's
  pool; one suffixed for THIS preset replaces its plain namesake).
  Node names cannot carry `@`, hence the double underscore.
  `marker_author --closeup [-b] --preset <id> <tscn>` authors a pair
  at that preset's look-point under the suffixed names;
  `marker_aim_audit` and `shot_marker_audit` strip the suffix before
  matching subjects and cues.
- **A face frame must SEE THE ROOM.** The lake dock's first pair
  passed the fill verdict — exteriors are allowed to be empty — with
  `distinct 0`: a closeup of open water. The closeup planner now
  requires ≥ 3 distinct surfaces in frame, the way `--establish-b`
  requires 4. Five pairs were re-authored under that gate.
- **12 m is "the same room".** The diner's own named closeups sit
  8.4–11 m from its preset camera (the booth alcove vs the door) and
  are right; the formal room's sit 21–23 m away and are not. New gate
  `wrong_room_audit.py`: every closeup cue resolved the engine's way,
  fails past 12 m from the preset camera. Inserts are exempt — an
  insert IS a cut to wherever the object is.
- **Named closeups in a second room are clones of that room's pair.**
  `shot_closeup_nicola__dambrosios_formal` is the formal room's
  person frame under Nicola's name, `dean` its reverse; the ruins'
  `child` is the ruins' person frame. A named frame is a face at the
  conversation spot; where the spot is, is the preset's business.
  (`marker_aim_audit` scopes a suffixed marker's subject search to
  30 m — graustark's only geometry called "child" is a crawdad-hole
  figure 272 m from the ruins, and it is not the World's child.)


### 2026-09-12 · the model chapter with a 43-line uncut dialogue

Measured the longest uncut run per chapter (text lines between two
`[shot:]` cues). The kwik stop — a MODEL chapter, 291 lines, 47 cuts —
had a 43-line dialogue between Lucy, Mark and Jen with no cut at all.
Three separate causes, each its own lesson:

- **A named closeup is not a pair.** `marker_author --closeup` skipped
  any room that already had *a* closeup marker, because VnDirector
  borrows one for a missing one. The kwik stop had `shot_closeup_sam`
  — one face — and twelve speakers. The person / person_b PAIR is what
  lets the director alternate sides; a named frame does not. Skip only
  when the generic frame exists.
- **A diagnostic vantage is not the room.** The planner took the FIRST
  preset that referenced the room's scene; the kwik stop's first is
  `kwik_stop_godseye`, a straight-down camera at `-PI / 2.0`, which
  failed to parse and returned 0 without a word. Skip `godseye|diag|
  debug` presets, evaluate expressions with `preset_vantage_audit._ev`,
  and on a bad preset try the next one rather than giving up.
- **The seeder's budget went to the front of the file.** "Keep the
  earliest cuts" spent the whole allowance on act one and never reached
  the run. Now a candidate that breaks a run of 2 × HOLD_MAX is kept
  regardless, the rest fill by order; and a hold ON the wide re-cuts to
  the room's next establish at 2 × HOLD_MAX when the room has one.
  Result: 15 chapters with a run over 20 lines → 5; the kwik stop 43
  → 10; 80 cues across vols 5–7, every one resolving.
- **A `bg` change IS a cut — measure it as one.** The first run table
  counted only `[shot:]` cues, so "dawn" read as a 25-line run that
  was really three short holds across three locale changes. The
  seeder already treats a `bg` as a fresh wide; the measurement now
  does too. (`SHOT_SEED_TRACE=1` prints every candidate before the
  budget trim — use it before theorising.)
- **What was left needed geometry, not cues — and got it.** The
  courthouse (24 lines of narration on one wide) got a second wide
  from `marker_author --establish-b`: searched from the far side of
  the room's look-point, ≥ 90° round it, 3.5–9 m, ≤ 22° down, fill
  verdict, ≥ 4 distinct surfaces. (`candidates()` only opens its wide
  rings for a subject size ABOVE 3.0 — at 3.0 exactly the search never
  left 2.8 m and every room was "stuck".) The dumpster night (Ben ×12
  / Jesse ×11) and the Pit Stop's four other chapters got the
  person / person_b pair — the room had three NAMED closeups, all of
  objects. Chapters with a run over 20 lines: 15 → 1.
- **The one that remains is a per-preset problem.** The painting
  (lena ×12 / cale ×9, 23 lines) plays in `salty_tome_alley`, whose
  markers live in `salty_tome_interior.tscn` beside the shop's and the
  kitchenette's. A generic pair is placed at the FIRST preset's
  look-point — the shop — and VnDirector borrows by name from the
  tscn regardless of preset, so a pair authored there would cut a
  scene in the alley to a face in the shop. That wants a per-preset
  pair (`shot_closeup_person@alley`, or a `--preset` on the planner)
  before the seeder can help — and got it the same day (per-preset
  markers, below; the alley needed `--relax`, it is 2.8 m across).
  Chapters with a run over 20 lines: 15 → 0. `vol1_introduction` has
  no background at all (a monologue over black) and is not a
  direction gap.


### 2026-09-11 · two Deck reads: a directive on screen, and a room the prose had left

- **A directive only fires on a node type the engine hands to
  `_directed()`.** On any other node it RENDERS. The Magician's title
  card read "[mood:arcana_warehouse]Chapter I — The Magician" on
  screen, because `interlude` was not in that list — and putting the
  mood on the title card is the RIGHT authorial instinct (the grade
  should land with the card, not on the line after it), so the fix was
  to make `interlude` a consumer, not to move the cue. `vn_story_audit`
  now fails on a leading directive in any field the engine does not
  consume — `sub` and `caption` are the same trap.
- **The prose says where the camera is. Read it before choosing a
  vantage.** Chapter I opened on the cathedral INTERIOR and narrated
  two paragraphs of the building seen from the road: "The warehouse did
  not stand. The warehouse slumped — a great rusting beast at the
  industrial edge of Graustark ... Outside, kudzu vines thick as wrists
  throttled the chain-link fence." The prose then turns inside on its
  own, one line later ("Inside, the air was thick and still"), which
  means the fix is A CUT, not a reframe: a new `cathedral_exterior`
  vantage into the graustark megabuild for the two exterior beats, a
  `bg` node back to the interior on the word "Inside", and an
  `[shot:establish]` to open the room. **When narration names a place
  the current locale cannot show, the answer is usually a second
  locale, not a different marker inside the first.** Gated:
  `godot/tools/audit/inside_out_audit.py` reads every narrate line for
  a strong place opener and compares it with the background's kind;
  a window in the two lines before makes an exterior opener a VIEW.
  It found the second one the same hour (the Harmony Creek prelude
  walking into the Miller kitchen with the street still on screen).
- **A register is a kind of ROOM as much as a kind of pillar.** See
  `_PSYCHEDELIC_DESIGN_BIBLE.md` — `[register:domestic]` exists now for
  a warm chapter inside a cold volume, and locale name is NOT a
  reliable signal for which chapters want it (the Star is a cottage and
  is not remotely cozy). Read the chapter.


### 2026-08-31 · the full direction pass · vols 1-2, panels, CGs

- **Vols 1-2 are directed end to end now** (they had zero grammar).
  Working method that held: read the whole scene, seed ONE beat at
  the line it turns on, mood only where the fiction's clock is
  unambiguous, and leave comic/texture scenes bare. Vol1's banter
  suite took three beats across six scenes; that restraint IS the
  direction.
- **Vols 3-4 cannot take direction yet**: their scenes have no bg
  nodes, and every directive parks until a locale loads — seeding
  them would be silent no-ops. When those volumes grow up they
  need a locale first, grammar second.
- **Mood-clock audits generalize.** Sweep every single-mood chapter
  and read its fiction's own clock: found lunch-at-dusk, a 2 PM
  dusk, a night warehouse under day_bright, a 4:11 AM wake under
  morning_bright. The scan is cheap; the misgrade is exactly the
  kind of wrongness a player feels without naming.
- **Panels want documents the prose already stares at**: the bill's
  pencil note, Brandon's three instructions, Diego's letter. On
  when the text starts reading the document, [panel:off] when a
  character moves on or the page folds. Content comes from the
  scene's own words, never invented.
- **Procedural CG discipline (the Fool's eight):** compose from the
  ending's prose; check the render VISUALLY before shipping — the
  precipice door's first draft put two reels and a figure on the
  door's centerline and produced a perfect accidental cartoon
  face (pareidolia is the 2D twin of the stump hunt: symmetric
  circles + a vertical + a horizontal WILL become a face). Offset,
  rescale to machine-scale, depth-stack.
- **Stage grammar stays gated**: cast_<spot> markers exist only in
  the diner, and casting needs character GLBs (gate 2). Don't
  seed [stage:] outside vol5 ch0 until models land.

### 2026-09-09 · the latter-half arcana pass · cut at the prose anchors

- **User: "real bad shot direction all throughout the latter half of
  major arcana, just poor."** The density scan said what "poor" was:
  8–12 cues over 100–137 nodes, holds of fifteen and twenty lines on
  one frame, dialogue runs with no shot/reverse-shot, and the
  locales' insert markers (teacup, eviction notice, contract, crow,
  sinkhole, record player…) authored but never cut to.
- **`godot/tools/audit/shot_seed.py` cuts the comic by the grammar
  above using ONLY markers the locale has**: a `say` from a
  character with a closeup marker on a speaker change (≥ 3 nodes
  since the last cue); a `narrate` that NAMES an insert's object
  (marker id words + shot_marker_audit SYNONYMS of ≥ 5 letters —
  "note" is not a notebook); back to a wide after 6 nodes held on a
  closeup/insert, rotating establish_b/_c when the locale has them;
  budget nodes/4; the first eight nodes and any authored [shot:] are
  never touched; a mid-chapter `bg` swaps the vocabulary (ch11 moves
  office → design studio). Edits are raw text splices — the JSON is
  never re-serialized. `--dry` first, always; read the anchors it
  picks (the teacup line, "It felt mostly like eviction.") before
  writing.
- **First run: vol5 ch10–21, +109 cues** (ch12 The Hanged Man's phone
  call became a proper shot/reverse-shot; ch16 The Tower cuts to the
  teacup, the eviction notice, the camera; ch17 The Star to the wall,
  the crow, the sinkhole). vn_story_audit 0 problems, blind cues
  unchanged at 10. NEXT: the same pass on vols 6–7 tails, then the
  early arcana (ch1–9) which carry authored grammar and need a lighter
  hand (raise MIN_GAP, or seed inserts only).
- **A `bg` mid-chapter swaps the vocabulary even to NOTHING.** El
  Rancho and Kai's apartment carry no shot markers; a seeder that
  kept the previous room's inserts cut to phones and packets that
  are not there. The blind-cue audit caught it in the same run —
  run it after every seeding, before commit.
- **A mood is a claim about time and light, and `mood_clock_audit.py`
  now holds you to it.** Each cue governs until the next; its opening
  lines are the evidence. Past-tense narration is not the clock (a
  night chapter says "morning" constantly), a time after "since" is a
  span, and 4 AM is dark. When a chapter's clock moves, the mood moves
  with it — the bug is always a mood placed once and never revisited.
- **A cue must name a thing that is there, and a character by the id
  the scripts use.** `[shot:closeup douglas]` when every `say` node
  says `doug` is a blind cue forever — the audit can only skip cast
  cues whose id appears in some `char` field. When the object truly is
  not in the room, retarget to the one the line is really about: a
  knock "at the window" of a cell with no window is a knock on the
  WALL, and that is the better frame anyway.
- **A closeup of a PERSON almost never has a marker of its own** —
  561 such cues across 112 presets. Every room now carries a generic
  pair (`shot_closeup_person` + `_b`, a bust frame of the conversation
  spot and its reverse), and VnDirector gives each speaker a SIDE in
  first-seen order for as long as the locale holds. Hashing the
  character id onto the pair put two speakers on the same frame half
  the time; a side each is the film rule. Author a real
  `shot_closeup_<char>` when a room's cast matters and it takes over.
- **A room with no markers is a room where every cue is silent.**
  21 scenes had none; the director's substitution needs at least
  one same-type marker to have anything to cut to. `marker_author.py`
  gives a marker-less room its first four inserts (prose-anchored
  hero objects, positioned by the reframe search, resolved by the
  gates' matcher). Run it on any NEW locale before its first chapter
  ships; run the seeder after.
- **Name a marker so the matcher can read it.** `shot_insert_stormheap`
  resolves to nothing — the matcher splits CamelCase names into
  words and matches words. `shot_insert_storm_heap` does. Multi-word
  cues match the flattened name; single words must equal a part.
- **Scene JSON is spliced, never re-serialized — and never opened
  for write in the serializer's expression.** `open(P, "w").write(
  json.dumps(d, indent=IND))` with an undefined IND truncated ch14 to
  zero bytes before the NameError surfaced (2026-09-10; git restored
  it). Build the text first, validate it with json.loads, then write.
- **A seeded cut is a draft, not direction.** The tool cannot know
  the line a chapter turns on; it knows where the teacup is named.
  The Deck read is what decides whether a cut lands; expect to
  delete a third of them by hand.

### 2026-08-30 · the back-to-front pass · direction density is newest-last

- **User direction: "start from the back and work to the front, as
  the start of each volume has the most work done already."** The
  density scan proved it precisely: vol5 ch0 carries stage/panel/
  beat grammar; the vol6/7 tails had 0-1 beats per 150-260-node
  chapter and ONE mood held across whole night sequences; vols 1-4
  had ZERO direction grammar of any kind (they predate it).
- **A mood is a claim about time and light — audit it against the
  fiction.** ch23_sleep (five bedrooms, cicadas, midnight) ran
  under dawn_warm end to end; the 1:15 AM porch vigil too. When
  one mood serves a whole chapter, check what the chapter's clock
  says before accepting it.
- **Seeding beats = find the line the chapter turns on**, not the
  loudest line: "He dreams of the kitchen." · "I think about her
  on Saturdays too." · "The face said one word." One or two per
  chapter; the vocabulary note in the beats section holds.
- **Two static-audit classes this pass created tools for:** every
  directive must RESOLVE (vn_story_audit.py, now a suite gate —
  ten chapters had opened in silence on bgm files that never
  existed), and index.json is RUNTIME TRUTH (a scene on disk but
  unindexed is unreachable; a TEST scene indexed is a shipping
  debug screen — vol5 shipped one after The World for months).
- **VnSweep.gd traverses the whole book headless** (back to
  front). Driver gotchas that cost a run each: the input map binds
  "advance" by PHYSICAL keycode so InputEventKey with only
  `keycode` never matches (use InputEventAction); a scene ending
  the flow emits game_ended and must not read as a stall; and
  never `pkill -f` a pattern contained in your own launch command.
- **"— End of Demo —" shipped in four volume closers** long after
  the volumes stopped being demos. Grep for dev-language in
  player-facing closers when a volume graduates.

### 2026-08-12 · a missing marker was manufacturing "solid color scenes"

- **User: "the cabin scenes in land of milk and honey need much
  better direction and background art passes. mostly just solid
  color scenes."** The direction was NOT the problem — those 46
  chapters carry dozens of closeup/insert cues each. The problem
  was the FALLBACK: a cue with no matching Marker3D punched the fov
  to 35 on the same establishing vantage, filling the frame with
  whatever flat vertex-colored surface sat in the middle of the
  wide. A new audit (`godot/tools/audit/shot_marker_audit.py`)
  measured it repo-wide: **453 blind object cues across 79 camera
  presets.**
- **Worse, the most-cued insert in vol 7 pointed at nothing.**
  `[shot:insert bowls]` fires 13× (plus `insert bowl` 8×) on the
  cabin interior — Olaf's two carved cedar bowls, the volume's
  central image — and they had never been modeled. Twenty-one
  inserts zooming an empty table. **Rule: before authoring a cue
  for an object, confirm the object EXISTS in the builder.** The
  audit now catches the inverse (marker missing); only reading the
  builder catches this one.
- **The fallback is now what a director would do**: borrow a
  same-type marker from the same locale (chosen deterministically
  from the cue id, so a given line always frames the same object),
  and if the locale has no pool at all, HOLD THE WIDE. An honest
  establishing frame beats a zoom into a wall. `_punch_in()` is
  retired as a fallback but kept for a future explicit `[shot:push]`.
- Authoring a **marker pool** (3-4 real inserts) is now the cheapest
  possible win for any locale: it upgrades every unauthored cue in
  every chapter that uses it. Coverage went 453 → 64 cues holding
  the wide by adding pools to five locales.



### 2026-08-11 · a preset vantage must be checked against BUILDER COORDINATES, not vibes

- **Four chapters (Hermit/Star/Judgement/World) rendered "the same
  plain brown background" through two independent failures that
  masked each other**: the Deck's graustark.glb was a month stale
  (the batch rebuild silently skipped it — check `ls -l` TIMESTAMPS
  when a rebuild "didn't take"), AND the `graustark_ruins` camera
  preset stood at the riverfront origin looking west while the ruin
  quarter is at blender (−12..66, −300..−390) — 350m from every
  staging mark. The second failure would have survived the rebuild:
  fixing only the obvious cause (stale GLB) leaves the scene brown
  and burns another Deck round-trip.
- **The rule: when authoring or auditing a CAMERA_PRESETS entry,
  grep the builder for the hero objects the chapter stages on and
  put their blender coordinates in the preset comment** (the
  graustark_ruins entry is the model). A vantage that can't name
  what it's looking at is a vantage nobody verified.
- **Diagnosis order for "scene renders flat/empty": (1) GLB
  timestamp on the Deck, (2) preset origin vs builder coordinates
  of the staging, (3) only then the shot markers.**

### 2026-08-09 · the arcana were well-directed all along — the CAMERA was lying

- **User: "major arcana scenes still need a lot of work, outside the
  first two. just poorly directed, produced and made." The
  investigation flipped the verdict: the SCRIPTS are good.** Death
  uses the rose/chair/empty-chair reveal like a short film; the
  Lovers hits all six roberts_kitchen markers plus memory_warm on
  the Polaroid; the Emperor holds its bourbon/card/window grammar.
  What was broken: (1) the Emperor's locale GLB never existed
  (riverboat builder crash — fixed), and (2) EVERY closeup/insert
  cue in every chapter whose locale lacks markers rendered through
  the punch-in fallback, which DOLLIED the camera 1.2-1.8m forward
  blind — into walls, into shelving, into the dark interior of
  whatever stood in front of the preset. Dozens of chapters, every
  emotional beat, a camera inside a prop.
- **The punch-in is a ZOOM now (fov 30/24, position fixed) and a
  wide with no marker restores the preset vantage instead of
  zooming IN.** A lens can never enter geometry. This one change
  re-renders every [shot:] cue in the corpus correctly.
- **Judge direction by reading the scene, not by counting cues.**
  ch13_death: 9 shots/82 nodes looked sparse in the stats and is
  perfectly placed. The stats flagged the wrong chapters; reading
  found the real fault in the renderer.
- **Remaining production lever for the arcana: the SETS + marker
  vocabulary.** hospice_room, natalie_apartment, houston_office,
  the new_orleans rooms — draft-1 template boxes with no authored
  markers. Their cues (insert rose, insert chair) deserve composed
  framings: run the landmark-extraction marker pipeline on the
  arcana locales next, and give the weakest sets a detail pass.


### 2026-08-08 · tscn Transform3D is ROW-major · every matrix marker was transposed

- **THE BUG: 49 markers across three sessions serialized the basis
  column-major; Godot's tscn format is ROW-major.** The stored matrix
  was the transpose of the intent: mirrored aim, inverted pitch, and
  a dutch roll. Every matrix-form vn_shot marker ever authored
  (harmony_terrain and the four shop interiors from the original
  shot-grammar session, the 8 road setups of pass 1, the 12 interior
  setups of pass 2) carried it. Fixed by transposing the 9 basis
  floats in place — stored = intendedᵀ, so the transpose restores the
  intent exactly.
- **The proof is structural and worth memorizing: row1 of
  Ry(yaw)·Rx(pitch) is (0, cos p, −sin p) — the serialized zero sits
  at FLOAT INDEX 3.** Editor-authored matrices (the classic default
  light `Transform3D(0.707107, -0.5, 0.5, 0, 0.707107, ...)`, the
  salty_tome Key) all have f3 = 0. The broken markers had f1 = 0.
  Correct serialization: `(cy, sy·sp, sy·cp, 0, cp, −sp, −sy, cy·sp,
  cy·cp, ox, oy, oz)`.
- **A validation against your own earlier output is not a
  validation.** The 08-04 lesson claimed the column convention was
  "validated against harmony_terrain's hand-tuned markers" — but those
  came from the same generator lineage. The independent referent that
  broke the loop was an editor-authored matrix. Always test
  serialization conventions against something the ENGINE wrote.
- **Orthonormality checks can't catch a transpose** — the transpose
  of a rotation is a rotation. The checks that do: f3 == 0 (no roll),
  f4 > 0 (never upside down), and re-deriving forward = −(f2, f5, f8)
  and confirming it points camera→target (< 0.5°). All three are now
  in the pass-3 validator and should run on any future marker wave.
- **The model chapters were immune because they use `position` +
  `rotation` euler properties, not matrices.** That form has no
  convention trap and reads better in diffs — prefer it for
  hand-authored markers; keep matrices only for generator output
  (where the validator runs).

### 2026-08-08 · pass 4 · the 7-9-use tier + everything goes euler

- **All 81 matrix-form markers converted to `position` + `rotation`
  euler in place** (pitch = atan2(−f5, f4), yaw = atan2(−f6, f0) from
  the row-major floats; rotation = Vector3(pitch, yaw, 0), YXZ
  order). The generator now emits euler directly. There is no longer
  ANY matrix-form vn_shot marker in the repo — the convention trap
  from the lesson above cannot recur.
- **Pass-4 decks (34 markers)**: kwik_stop (B/C only — its
  model-chapter inserts already existed), missing_link_exterior,
  grandmother_kitchen_morning, kowalski_kitchen, henderson_kitchen
  (insert = THE BASEMENT DOOR), caldwell_porch_night (inserts = iced
  tea + Maya's bike), hans_bakery_back_kitchen, finn_apartment
  (insert = the packed duffel), board_lords_interior. 22 locales
  carry decks; 86 authored setups.
- **A deck is shared by every preset that lives in the scene.**
  missing_link_exterior.tscn hosts two presets (missing_link_exterior
  + shuttle_bench); one deck serves both, so design its B/C to read
  as the LOCATION, not as one preset's reverse. Check
  Background3D for co-tenant presets before designing a deck.
- **Hand-rolled early builders are invisible to the landmark
  extractor** (kwik_stop vendors its own make_box, never touches
  _props) — the audit records nothing, so collision-checks silently
  pass. When the extractor returns no boxes, say so in the check
  output and place cameras from the builder's layout comments
  instead of trusting the empty result.

### 2026-08-08 · directing pass 3 · the next eight get their decks

- miller_kitchen, cosmic_comics ×2, missing_link_interior, maya/sam
  bedrooms, school_field_evening, centro_grocery_aisle: 4 setups each
  (B/C rotation + two inserts), 32 markers, all aimed at
  builder-extracted landmarks (the loose floorboard, the one-way
  mirror, the pie case, the scoreboard). 13 locales now carry
  rotation decks — 52 authored setups total.
- **Give the inserts to the PLOT objects, not the pretty ones.**
  maya_bedroom's insert is the loose floorboard cavity;
  cosmic_comics' is the one-way mirror. When a scene cue says
  [shot:insert x] the director already falls back gracefully, so an
  insert marker is only worth authoring where the object carries
  story weight.

### 2026-08-04 · coverage rotation + the roads get real setups

- **A locale used 37 times through one photograph is not directed.**
  The usage/coverage table (scene bg refs vs presets) found
  louisiana_road at 37 uses / 1 angle and cabin_road at 36 / 1 —
  73 appearances from two frames. Track this ratio; it is the
  production number that matters.
- **Coverage rotation**: when a locale authors shot_establish_b/_c
  (…_e) markers, VnDirector picks ONE per chapter (hash of the
  scene id set by GameEngine._load_scene). A chapter holds its
  angle; across a volume the same road is seen from different
  setups. Zero scene-JSON edits — locales opt in by carrying
  markers. Variant 0 is always the default view (authored
  shot_establish, else the preset vantage): alternates extend the
  deck, never evict the original.
- **Compute framings from the builder's coordinates, not by eye.**
  Camera positions/targets in blender frame; yaw = atan2(-dx, dy),
  pitch = atan2(dz, ground distance); blender→godot origin is
  (x, z, -y). (CORRECTION 2026-08-08: this pass serialized the basis
  column-major; tscn is ROW-major — see the lesson above. The
  framings' intent was right; the serialization was transposed.)
- **The setups are drafts until screenshotted.** Eight markers
  authored blind from geometry (verge, long-lens approach, sedan
  insert, swamp wide; the bend reverse, creekside, mile-marker and
  creek-stone inserts). The framing MATH is verified; the framing
  TASTE needs the Deck.



### 2026-07-22 · choice plates · the turning points get the register

- **Eight choices across vols 5-7 — each one a chapter-grade moment
  that looked like a debug menu** (stock 13px buttons at the top of a
  near-opaque 70%x80% slab). Rebuilt ChoiceMenu in the plate register:
  translucent scrim (the scene stays visible, dimmed, alpha capped
  0.78), centered column with rule-diamond-rule ornaments, IM Fell
  italic 22 prompt, centered chrome-less option lines (StyleBoxEmpty at
  rest, thin gold underline + gold text on hover/focus), skill checks
  as "· logic 3 ·" annotations. Font floor for options raised to 19
  while keeping each volume's skin font. Hover tick + select SFX from
  the shared bank. Public API (setup/present/visible), pad focus,
  number keys, staggered entrance all preserved.
- **Options are TEXT, the way the dialogue is.** The chrome-less
  July-12 philosophy extends to choices: rest state is pure type;
  interaction state is an underline, not a box.

### 2026-07-22 · the PRODUCER · departments on one clock

User: the project has a director module; it needs a producer to bring
the departments together and get the work in sync. Built
`scripts/vn/VnProducer.gd`, owned by GameEngine beside the VnDirector.

- **Director stages shots; producer runs the clock.** Three desyncs
  existed the moment scene fades were added: the first line typed away
  UNDER the chapter card (typewriter moment spent before the curtain
  was up), BGM hard-cut while the picture faded, and the camera
  released (snap) while the old scene was still visible.
- **The curtain gate.** `_load_scene` dispatches its first node through
  `producer.when_curtain_up()`. Across a real transition the node
  waits; mid-story jumps (choice targets, gotos) never hold the curtain
  and pass straight through. The veil's own lifecycle holds/raises the
  curtain — no second state machine.
- **Audio rides existing machinery.** scene_out_begin = AudioMgr.duck()
  (music dips with the 0.3s fade); scene_out_black = stop_scene_bgm +
  director release at full black; reveal_begin = unduck (the NEW
  scene's bed, requested under duck while the veil was up, rises with
  the light). The chapter plate sits in hush; music and the first line
  arrive together as it clears. No new audio paths.
- **The settle beat.** curtain_up waits 0.25s before flushing the held
  node — the establishing shot lands as a picture before it becomes a
  page.
- **Ordering is what makes one duck flag safe.** Dialogue ducking and
  transition ducking share AudioMgr's single flag; the curtain gate
  guarantees no say-node can duck until after reveal_begin's unduck.
  Sequencing beats flags.
- LightController is CP-only (appears in zero VN locale scenes) — the
  producer deliberately does NOT bridge mood→lights; VN mood authority
  stays VnDirector→MoodCycler. Bridging would have driven nothing.
- Future departments hook the producer: painted art plates, portrait
  relighting on mood, per-scene ambience choreography.

### 2026-07-27 · Deck playtest batch · five live bugs from one chapter

- **Speaker-blip ≠ speaker-pop.** show_narrate deliberately clears
  `_last_speaker` so the visual name-pop re-fires after narration —
  but the SFX tick was keyed on the same variable, so alternating
  narration/dialogue beeped constantly ("hearing a beeping through
  ch0"). Sound now gates on `_last_named_speaker` (survives
  narration): the tick fires only on genuine character→character
  handoff. When one variable serves a visual and an audio behavior,
  split it the moment their reset rules differ.
- **Panel cards must live UNDER the dialogue z.** The `[panel:]`
  image band (was z 101, rows 40–480) sat over the text zone; prose
  is the product — art yields. Now capped 700×300 in a 36–370 band
  at z 99 with a 0.25s fade-in.
- **Never mirror composition portraits.** Facing flip (`flip_x`
  meta) mirrored THE DEMON's ASCII art — baked banner text rendered
  backwards. Gate at the single read site in CharLayer._process:
  `kind == "composition"` → flip 1.0. Compositions bake TEXT; text
  has a correct orientation, facing doesn't.
- **`as Object` on a freed instance IS the error.** The ch2→3 crash:
  `_bust_blinkers[i] as Control` threw "Trying to cast a freed
  object" BEFORE the `is_instance_valid` guard on the next line
  could run. Validity-check the raw Variant first, cast second —
  now applied to the blinker list AND the slot table in _process.
- **A shot directive is a prop contract.** `[shot:insert phone]`
  fired in the diner for two ch0 scenes but Frasier's phone mesh
  existed only in the cathedral build (ch1). The insert marker was
  even aimed at empty formica. When authoring `[shot:insert X]`,
  grep the locale's build_*.py for X before shipping the line. The
  diner phone now sits exactly where the existing marker's
  center-ray meets the counter (ray-trace the marker: pos, pitch,
  yaw → surface point; place the prop there, zero marker edits).

### 2026-07-22 · presentation wave 1 · the book finally has chapter breaks

- **The scene JSON carried `title` for 177 scenes and nobody displayed
  it.** GameEngine now presents a ChapterCard (InterludePanel register:
  ornaments, Cinzel kicker VOLUME N · CHAPTER X, IM Fell title) at every
  (vol, chapter) boundary — 71 boundaries across vols 5-7 — plus on
  fresh session start. Data that ships unread is a presentation bug.
- **Every scene change now breathes.** A fade veil (z UI+40) carries
  scene→scene: 0.3s to black, build the next scene under it, then the
  chapter plate or a 0.45s reveal. `_transition_lock` gates
  GameEngine._input so a click mid-fade cannot advance the story
  underneath; the ChapterCard handles its own advance and releases the
  lock in its dismiss callback. Same-frame hard cuts are gone.
- **The typewriter now reads with the prose.** Punctuation-aware pacing
  in DialogueBox._process: sentence stops hold 7x the char delay,
  em-dash/ellipsis 5x, colon/semicolon 4x, comma 2.6x — all scaled off
  the user's char-delay setting, so faster settings stay faster.
- **Tween against the writer, not the property.** CharLayer._process
  writes wrapper.position absolutely every frame (idle bob), so the new
  portrait entrance rise rides an `entrance_y` meta the bob math
  composes in — never tween a property something else owns per-frame.
- **CgPanel fades (0.5s in with a 1.03→1.0 settle-zoom, 0.35s out) and
  DEBUG_BG_OVERLAY is finally false.** A debug label had been shipping
  in the corner of every scene.
- Deck-verify: card typography, fade durations, pacing multipliers, the
  entrance rise amount — all feel numbers.


### 2026-07-13 · v5 · game-wide render fixes + the ~220-scene direction sweep

A long playtest surfaced three CLASSES of bug that read as "black"
or "flat/unreal," plus a full mood-direction sweep of vol5/6/7.

- **"Black scene" almost always = the mood, not a missing GLB.**
  MoodCycler booted to `current_index` = the edges-only `linework`
  mood; any scene without an explicit `[mood:]` AND a locale with an
  empty `default_style_pack` (69 of 80 shipped empty) rendered as a
  wireframe on black. Fix: boot to a CLEAN grade (`raw`). Rule: a
  no-direction scene must fall back to a color grade, never an
  edge/ascii mood. (MoodCycler.gd `_ready`.)
- **"Flat / no geometry / just a fill + character" = the camera is
  aimed OUT of the room.** 48 CAMERA_PRESETS shipped a placeholder
  camera — origin `(0, 2.3, +0.5)` (or a `-0.5` variant) yawed 180°,
  i.e. standing at/behind the door wall facing +Z into the void,
  while interior rooms sit at NEGATIVE godot Z (door/S wall at z=0,
  room extends to z=−ROOM_D). The character (a Portrait3D overlay)
  still drew, so it read as "flat fill + person." Fix + method for a
  real establishing camera from geometry:
  - Read the build script for ROOM_W/ROOM_D + the hero prop; convert
    blender→godot `(bx, bz, −by)`.
  - Camera INSIDE the room, eye height (godot y 1.55–1.8; ~2.0 for
    big retail/venue rooms), aimed on a 3/4 DIAGONAL at the hero prop
    (bar/bed/desk/counter) — head-on wall stares read flat.
  - `yaw = atan2(cam_x − target_x, cam_z − target_z)` (Godot −Z
    forward). VERIFY the sign against a known-good preset
    (roberts_kitchen, new_orleans_bar) before trusting it.
  - Pitch −0.04…−0.12, fov 50–66. Keep the camera WITHIN the walls.
  - Outdoor sets (porches, road, field, the +Z riverboat/cathedral)
    do NOT follow the −Z convention — read each one's real geometry
    sign; some legitimately keep yaw 180 (riverboat helm faces the
    +Z desk; louisiana_road looks down the N–S road).
- **"Wireframe nightmare" = a neon-1.0 mood used as direction.** Any
  MOOD with `neon` 1.0 runs the neon-edge shader (outlines every
  edge). `noir`, `bar_pendant_amber`, `chillwave`, `lithograph`,
  `ink_*`, `sunset`, `blueprint*`, `cel_shaded`, `linework*`,
  `substrate*`, `ice`, `debug_purple`, `anime_motion`, and ascii
  moods are ALL banned as scene direction — AND so is any STYLE_PACK
  that resolves to one (`bungalow_late`→`noir` bit us). Author only
  from the neon-0/ascii-0 grade set (raw, day_bright, morning_bright,
  dawn_warm, dusk, night, lunch, studio, macro_haze, dream_blur,
  candlelight_low, kitchen_practical, fluorescent_corridor,
  tv_glow_blue, silent_film_*, liminal_interior, rain_interior, and
  the rebuilt subtle arcana/arcana_cool/arcana_warm). Mechanical
  check: `[mood:X]` is safe iff MOODS[X] (or its pack's mood) has
  neon<1 AND ascii<0.5. Full list in `_SHADER_VISUALS_PLAYBOOK.md`.
- **Warm-dim beats: use `candlelight_low` (a MOOD), never
  `memory_warm` / `bar_pendant_amber` (STYLE_PACKs).** The packs swap
  in the `candlelight` LIGHTING preset (dir_mult 0.15) which BLACKS
  OUT dim sets. `candlelight_low` only grades colour — no Light3D
  change, no black.
- **Direction discipline the sweep converged on:** one established
  base mood on the FIRST text node; only add another `[mood:]` on a
  line that ALSO cuts the camera (`[shot:insert]`/`[shot:closeup]`)
  AND when the grade genuinely changes; plain narration carries NO
  mood (it inherits). ~2–6 mood tokens per chapter, not one per
  click. Shared locales must differ by time-of-day/beat (e.g. one
  apartment across 9 scenes; graustark across Hermit/Judgement/
  World/Star). Text time-stamps ("3:47 AM", "Sunday morning") are
  the truth for the grade, not the parent guess.

### 2026-07-11 · v0 · grammar + director core

- **A comic, not a film.** The user's brief: "almost a 3D comic
  moving between close-ups, establishing shots, insert shots and
  prop/info/panels." Cuts are the default; that single decision
  removes all camera-path authoring and makes every shot an
  editor-placed Marker3D.
- **Framing lives in the editor, not in code.** Markers carry the
  whole shot. Code only cuts, drifts, letterboxes, restores.

### 2026-07-11 · v1 · director built + Kwik Stop pilot

- **Markers in .tscn are just position + rotation lines.** No
  hand-computed Transform3D basis: `position = Vector3(...)` and
  `rotation = Vector3(pitch, yaw, 0)` are valid tscn properties
  and read like a shot list. Yaw cheat-sheet for locale space
  (Blender→Godot: gx=bx, gy=bz, gz=-by): look WEST(-X) = +π/2,
  EAST(+X) = -π/2, SOUTH(+Z, toward the y=0 wall) = π.
- **Establish-with-no-marker must restore the preset.** The
  Background3D CAMERA_PRESETS vantage IS the authored wide; the
  director treats it as the implicit shot_establish so directing
  can roll out scene-by-scene with zero locale edits.
- **Deferred locale loads race the first directive.** GameEngine
  defers `load_location`; a `[shot:]` on the scene's first line
  lands before the locale instance exists. The director parks the
  spec and retries per-frame (60-frame cap) instead of dropping it.
- **The letterbox must not be a CanvasLayer.** F4's clean-screen
  sweep hides every CanvasLayer; the comic crop is part of the
  PICTURE, not HUD. Plain ColorRects in GameEngine's control tree
  at z 95 (under portraits/dialog at z 100).
- **Hold the closeup across the exchange.** In the pilot scene the
  camera cuts to Jen once at "Diego come by today?" and stays
  through Sam's answers — the no-ping-pong rule immediately felt
  right in markup; re-cutting per speaker read as noise.

### 2026-07-11 · v2 · full-catalog sweep — every 3d scene directed

- **The whole VN is directed.** All 194 scenes with 3D backgrounds
  across vols 5-7 carry direction: vol5 26 scenes/264 shots, vol6
  96/714, vol7 72/554 — 1532 directives total, ~2.5 drifts per
  scene (the dread budget held). Scenes with 2D backgrounds have
  no camera and were correctly left untouched.
- **Marker-free punch-in unlocked the sweep.** closeup/insert with
  no authored Marker3D now cut to a punch derived from the locale's
  CAMERA_PRESETS vantage (forward 1.2/1.8m, FOV 44/34, always from
  the PRESET so repeats can't compound into a wall). Direction no
  longer waits on hand-placed markers; markers refine framing when
  a locale earns them. Only kwik_stop has real markers so far.
- **Direct from a condensed dump, tag by node index.** Workflow
  that held for ~135 hand-directed scenes: `peek.py` prints
  `idx type speaker first-120-chars` per text node plus bg/choice
  markers; decide the shot list from that; `tag.py file idx:spec`
  prefixes the text and validates node type + grammar + JSON in
  one shot. Index-tagging beats prefix-matching (no quoting bugs);
  the validator caught the one mis-aimed tag (a `show` node) before
  it could write.
- **Montage pages break the density budget on purpose.** Ensemble
  scenes (vol5 Judgement, vol6 prelude/ch23) read as one panel per
  character — 13-16 cuts is correct there where 12 would be too
  many in a two-hander. The budget is per-beat, not per-node-count.
- **Repeat-insert = motif.** Cutting back to the same prop id
  (Devil's microwave reflection, Strength's bar TV, the bowls at
  the cabin) builds a refrain across a scene; the second cut lands
  differently because the first one taught the reader the image.

### 2026-07-11 · v3 · set audit + cast staging + per-scene looks (ch0 pilot)

- **The user's brief escalated from framing to set-truth.** "Understand
  what is in the scene, where objects go, where character models go,
  what props need to be there." The answer is an AUDIT loop per
  chapter: read the prose → read the locale build script (the GLB's
  source of truth — locale GLBs aren't in the repo) → place cast
  anchors + shot markers at REAL prop coordinates → retag the scene.
- **build_*.py is the coordinate oracle.** The Fool's diner props all
  had authored Blender coords (booth 6 by=+3.75, register x=-3.6,
  clock north wall, jukebox (-10.5,+5), mug (-1.15,-3.68)); markers
  are placed by conversion (gz=-by), not by eyeballing renders.
- **Five of seven hero GLBs were lying on their backs.** The character
  uploads are Z-up exports; only john/frasier are Y-up. Nobody noticed
  because they'd only ever been used by Portrait3D. CAST_MODEL_ALIGN
  fixes them at stage time. Rule: bbox-audit any new GLB before
  trusting it (python struct read of the glb JSON chunk, 10 lines).
- **The establish should contain the cast.** The diner wide moved from
  John's POV (behind the counter) to a third-person NE dining-floor
  vantage once [stage:] existed — a comic panel SHOWS the protagonist
  in the room. POV vantages belong to the gauntlet's FP mode, not the
  VN's establish.
- **[mood:] rides the existing STYLE_PACKS.** Lighting + post-process
  per scene is one directive (apply_style_or_mood); no new lighting
  machinery. Locale default_style_pack still sets the opening look;
  [mood:] is for mid-chapter shifts (dawn arriving, a threat beat).
- **Floor heights come from the build script, never a vantage table.**
  The riverboat's decks are 0.00/2.50/5.10 (RiverboatGauntletHost
  constants match the builder) but the gauntlet's standalone vantage
  table carried stale 3.2/0.0/-2.8 — every camera keyed to it sat in
  the inter-deck void (Dante's black chapter). Both fixed; when a
  chapter renders black, suspect (1) requires_glb path vs builder
  OUTPUT_DIR, (2) camera below/inside the floor slab.
- **A scene's establish must be in the chapter's ROOM, not just its
  building.** The Empress works Friday-night service in the formal
  annex + vestibule; the diner_interior preset frames the lunch
  counter. One building, two presets (diner_interior /
  dambrosios_formal) — same .tscn, different camera + different
  cast anchors.

### 2026-07-11 · v4 · first staged playtest — five lessons from live frames

- **survey.py is the layout oracle.** Scratchpad tool: runs any
  build_*.py with a stubbed bpy, captures every mesh AABB, prints a
  top-down occupancy map (--map --crop) or spatial queries (--box,
  --find). It caught: the bungalow establish staring into the
  storage closet's south wall from 0.5m, cast_living placing Elicia
  INSIDE the closet, two shot markers embedded in walls, and the
  cathedral chair semicircle. Never place a marker without a survey.
- **Release an authored insert within ~2 nodes.** The marker-free
  punch-ins were mild; real markers pitch down 0.5 rad at a counter
  top, and holding one through a dialogue exchange reads as "why is
  this focused down here." Rule: after [shot:insert x], the next
  beat that isn't ABOUT the prop gets [shot:establish] (or a
  closeup).
- **Edge-only moods render an establish as black.** linework /
  substrate_press show silhouette edges only — great as strata,
  fatal as a chapter's default look. VN chapters get legible packs:
  warehouse_nave + bungalow_packing (naturalistic mood + the
  practical rig). The diner's raw+midnight is the reference recipe.
- **Portraits flank when the bg is 3D.** The center slot (x 490,
  300px wide) parks a card exactly over what the camera is framing.
  CharLayer.bg_is_3d (set by GameEngine on every bg change) remaps
  "center" to a free corner slot; flat 2D bgs keep center.
- **Stale GLBs lie.** The tscn markers ship by git pull; the GLBs
  do NOT (Deck-built artifacts). A shot aimed with current
  build-script coordinates against a months-old GLB frames the OLD
  building (the diner "wall" report). After any marker pass tell
  the user which builders to re-run.

## TEMPLATE — new lesson entry

```
### YYYY-MM-DD · short session title

- **Punchy lesson, present tense.** Two-to-four sentences.
- **Next lesson.** Same shape.
```

### 2026-07-28 · reading furniture · the backlog + photo mode

- **A VN without a backlog loses lines forever.** DialogueBox now
  records every say/think/narrate (cap 300); H or wheel-up opens
  the overlay — speaker names in their portrait accents, thoughts
  italicized, opened at the freshest line, wheel-down past the
  bottom rolls back to the story. The overlay joins
  `vn_input_blocker` so reading history can never advance the
  story underneath.
- **Photo mode is F6, and it is deliberately NOT F4.** F4 hides
  HUD; F6 composes: dialogue + HUD + choices off, cinematic bars
  on, cursor gone, and every other input swallowed so framing a
  shot can't advance the page. The bars intentionally bypass the
  F4 sweep — in photo mode the bars ARE the picture.
- Verified-non-gaps this pass: portrait exits already fade with an
  ASCII ghost; letterbox grammar is already correct (bars on tight
  shots, clear on establishes) — the roadmap's "letterbox on
  establish~" idea is superseded by that reading.

### 2026-07-28 · the chapter card gets a sheet · endpaper plates

- **The most-seen page deserved more than a black field.** 71
  chapter boundaries across vols 5-7 rendered ornaments + type on
  flat near-black. Now each volume has a dyed ENDPAPER behind the
  type — laid paper (wire lines + chain lines), a marbler's comb
  raked in the volume's own ink, sparse foxing, and a deckle
  vignette. Vol 5 warm brass, vol 6 slate blue, vol 7 deep green;
  three variants per volume keyed off chapter number so
  consecutive cards never repeat the sheet.
- **Procedural texture beats painted illustration for backdrops
  behind type.** Same lesson as the gauntlet floor plates: art
  with no depicted SUBJECT can't misalign, can't date, and can't
  fight the words. Reserve the painted-art gate for art that is
  the subject.
- **Two render bugs worth remembering:** ellipse OUTLINES at
  increasing alpha draw RINGS, not a radial gradient (build the
  falloff as a real distance ramp at low res and scale it up);
  and per-channel color jitter reads as rainbow noise — jitter
  LUMINANCE with one shared delta so a material stays one
  substance.
- The plate fades in over 1.0s against the type's 0.7s so the page
  reads as laid down, not switched on.

### 2026-07-28 · the dialogue box is SILENT on advance (hard rule)

- **A per-line tick cannot be saved by gating it.** A speaker-change
  blip was added, then gated to genuine character→character handoffs
  after the first "beeping as I progress" report — and was reported
  again as "super annoying." The reason is structural: in
  back-and-forth dialogue EVERY line IS a speaker change, so any
  handoff-gated sound fires on nearly every advance. There is no
  gate that fixes this; the sound itself was the mistake.
- **The handoff is carried visually and that is enough** — the
  nameplate pops from 1.14 scale and the accent underline wipes in
  from the left. That was always the design intent; the tick was
  redundant reinforcement.
- The rule now lives as a comment block at the top of DialogueBox so
  a later pass doesn't helpfully re-add it. Sound in the VN belongs
  to BEATS (authored, a few per chapter) and to scene `sfx` nodes —
  never to the act of turning a page.

### 2026-09-07 · the verb coin (SCUMM grammar, game grammar row 3)

- **A verb coin is a choice that comes back.** `{"t":"choice",
  "style":"verb_coin","hotspot":"Per's box","opts":[...]}` — each verb
  option sets a flag and hides itself with `hide_if_flag`; its branch
  (a narrate or two) ends in `{"t":"jump","goto":<coin index>}` so the
  coin re-presents with the verbs left; the last option is the exit.
  Author the block as a contiguous run right after the beat that
  places the object, and check the chapter has no other `goto`
  indices before inserting (index shift).
- **Verbs are two words, caps, no numbers.** LOOK AT · ASK PER ·
  LEAVE IT. The hotspot line names the object in small caps. The
  branch text is the zine-length observation, not a paragraph.
