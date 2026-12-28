# Lighting Playbook · Modern Mythology

How to light a scene like a film/TV/game production team would,
within the Godot 4 + screen-post-process constraints of this
project. Companion to `_3D_MODELING_PLAYBOOK.md` (which covers
geometry) and `_SHADER_VISUALS_PLAYBOOK.md` (which covers post).

## How to use it

Read the Core rules before touching any `riverfront.tscn` (or any
locale scene) lighting block. Add dated entries to "Recent lessons"
after every session that changes lighting.

## Core rules

### One single sun-spot is not a film look

The cardinal sin is a scene lit by ONE directional light + maybe
one fill omni. That reads as "phone-flashlight on stage" because
real productions use **layered light** — key + fill + back + every
practical fixture visible in frame is also a Light3D. Even a 90-second
short film typically uses 6–10 lighting units.

Our economical budget for an exterior locale:
**~12 lights total** — three direction-anchored "key/fill/rim" plus
8–10 small practicals at visible fixtures.

### The three-light foundation

Every scene starts with three `DirectionalLight3D` nodes acting as
**KEY · FILL · BACK**:

| Light | Direction       | Color (typical night)   | Energy |
|-------|-----------------|--------------------------|--------|
| KEY   | upper-side, down 35–55° | Cool moonlight (0.66, 0.74, 0.95) | 0.45–0.6 |
| FILL  | opposite side, low angle | Warm bounce (0.98, 0.82, 0.62) | 0.15–0.25 |
| BACK  | behind subject, down 25° | Cool cyan rim (0.58, 0.78, 0.92) | 0.25–0.35 |

KEY shapes form. FILL recovers the shadow side from going pure
black. BACK pops the subject's edge against the background. Without
any one of them, the scene looks wrong:

- No FILL → high-contrast amateur look (security-camera vibe).
- No BACK → subject merges with background, no depth.
- No KEY → flat ambient, no shape.

For a day scene, KEY becomes the sun (warm, energy 1.0–1.4), FILL
is the sky bounce (cool, energy 0.3), BACK is still the rim. The
ratio matters more than absolute values: keep KEY:FILL:BACK roughly
**4 : 1 : 2** in energy for night, **5 : 2 : 1** for day.

### Practicals — every visible fixture is also a light

If you can SEE a lamp post / window / neon sign / lantern in the
scene, there must be a `Light3D` at that fixture's position
emitting the appropriate color. Each practical sells the believability
of the world ten times more than turning up the ambient.

Naming convention so the .tscn stays grep-able to its source
geometry:
- `Sodium_S` / `Sodium_N` / `Sodium_W` — parking-lot lamp head
- `DockLamp_S` / `DockLamp_N` — tall pier lamps at dock corners
- `DockBollard_0..3` — short bollard lanterns spaced along dock
- `DiningRoomGlow` — boat interior dining room window spill
- `PilothouseGlow` — boat pilothouse interior light
- `SignSpot` — spot pointing at signage

A practical's `omni_range` must be physically plausible — a 6m
sodium lamp lights ~14m around it, not 30m. Use range = 2× the
height of the fixture as a starting heuristic. `light_energy`:
2–5 for street lamps, 1–2.5 for lanterns, 0.8–1.5 for window
spills.

### Color gels for character

Light colour does enormous work. **Choose intentionally**:

| Source                | Kelvin     | Color (Color(r,g,b,1))        |
|-----------------------|------------|--------------------------------|
| High-pressure sodium  | 2100K      | (1.0, 0.62, 0.26)              |
| Tungsten interior     | 2800K      | (0.95, 0.78, 0.50)             |
| Halogen porch         | 3000K      | (0.94, 0.84, 0.66)             |
| Fluorescent shop      | 4000K      | (0.92, 0.92, 0.85) (slight green) |
| Daylight / sun midday | 5500K      | (1.0, 0.96, 0.88)              |
| Overcast sky          | 6500K      | (0.85, 0.92, 1.0)              |
| Moonlight             | 4100K *    | (0.66, 0.74, 0.95)             |
| Neon magenta          | n/a        | (1.0, 0.20, 0.85)              |
| Cyan rim              | n/a        | (0.58, 0.78, 0.92)             |

*Moonlight is technically warm (sun-reflected) but our brains
read dim light as cool — cinematographers cheat blue.

**Color contrast = depth**. Cool key + warm practicals (or vice
versa) gives a scene character. All-warm or all-cool tends to read
as monochrome.

### Diffusers and shadows

For now, all locale lights run `shadow_enabled = false` to keep
performance simple. Shadows can be opted in later for hero scenes
(interiors with strong directional spot, e.g. the boat dining room
interior). Until then, treat lights as if diffused — broader range,
softer falloff (linear attenuation curve in Godot 4's
`LightProjector` / `omni_attenuation`).

For ambient soft fill, two tools:
1. `WorldEnvironment.ambient_light_energy` (cheap global lift).
2. A single big-range, low-energy `OmniLight3D` placed high above
   the scene (a "sky-diffuser") — gives non-directional fill that
   biases toward downward.

If a scene reads too flat, the ambient is too high. If it reads
too contrasty (black abysses), ambient is too low. Aim for the
shadow side of objects being NOT pitch-black but clearly darker
than the lit side.

### Spotlights for signage and entries

The two places you want a `SpotLight3D` specifically (not an omni):
1. **Signage** — point a narrow-cone spot at the sign panel so it
   reads bright against an otherwise dark composition. Don't rely
   on the omni from the nearest streetlamp.
2. **Entry door / gangway** — gives the player a visual "this is
   where you go" cue, classic cinematography.

Cone angle 22–32° works for most. `spot_attenuation` 1.3–1.8 gives
a soft falloff that feels like a real fixture rather than a hard
cookie-cutter. Aim by computing direction = (target - position)
and building the basis from that (-Z faces target).

## Active lighting setup · `riverfront.tscn`

Updated 2026-06-14. Total: **14 lights** (3 directional + 11
practicals/spots).

| Node              | Type             | Role                     |
|-------------------|------------------|--------------------------|
| `Moon_Key`        | DirectionalLight | KEY · cool moon          |
| `Fill_Bounce`     | DirectionalLight | FILL · warm ground bounce |
| `Back_Rim`        | DirectionalLight | BACK · cyan from far shore |
| `Sodium_S/N/W`    | OmniLight × 3    | Parking-lot sodium lamps |
| `DockLamp_S/N`    | OmniLight × 2    | Tall pier-lamps at dock corners |
| `DockBollard_0..3`| OmniLight × 4    | Short bollard lanterns along dock edge |
| `PilothouseGlow`  | OmniLight        | Boat pilothouse window spill |
| `DiningRoomGlow`  | OmniLight        | Boat dining-room window spill |
| `SignSpot`        | SpotLight        | D'Ambrosio's pole-sign illumination |

Position note: lamp omnis are placed AT the lamp-head mesh position
(Blender → Godot remapped). If the build script moves a lamp, the
.tscn Light3D must move with it.

## Recent lessons

### 2026-12-26 · shadows that move, and a morning that only gets lighter (Volume 6's prologue)

- **A fan throws one shadow**: blades, arms, motor and rod joined, turning the way the blades turn. Loose blades read as blades
  painted on the ceiling, and a shadow that turns the other way is noticed at once (Andy noticed both).
- **Leaf shadows on a wall rustle a little.** A room with no window has none: the darkroom's door had one.
- **Light goes one way through a morning.** Shot by shot each picture was right, and in a row the sun went down again. Lay
  the shots side by side in story order and look only at the light.
- **One sun**, in one place in the sky, in every shot of a street.

### 2026-12-18 · height fog is a veil, not a distance (pass 747)

- Godot's HEIGHT fog (`fog_height`, `fog_height_density`) does not grow
  with distance. Every fragment below `fog_height` takes
  `1 - exp(-(fog_height - y) * density)` of the fog colour wherever it
  stands. Seven environments had it (6-8 m, 0.04-0.10): 22-39 % of a flat
  grey over everything at eye level, the car two metres from the lens as
  much as the horizon. New Auburn's lot: the darkest 5 % of the frame at
  96/255 under it, 48 without it (21 with every fog off). That was the
  washed-out exterior.
- Use DISTANCE fog (`fog_density`, aerial perspective) to dissolve the
  far edge. A deliberate ground mist keeps `fog_height` below the frame's
  floor. `tools/audit/fog_veil_audit.py` fails a veil over 5 % at 1 m, or
  over 10 % at 3 m from distance fog.
- How it was found: no grade, no bloom, no ambient change moved the black
  level (bloom off: p5 96 → 93). Turning the fog off did. When a frame
  is grey all over, measure the darkest 5 % and switch things off one at
  a time before retuning the lights.

### 2026-12-18 · a style pack moves the lights; a mood name can hide a lighting preset (pass 744)

- `[mood:X]` takes a STYLE_PACKS name first. A pack is a grade AND a
  lighting preset (`"lighting": "candlelight"`: directionals x0.15, a
  brown ambient, a black sky). `memory_warm` read as a colour treatment
  and was written on four memories, two of them outdoors by day; the farm
  in vol 2 ch1 played black in the game. A pack meant as a look over any
  room takes `scene_default` lighting.
- Before writing a pack name on a line, read its `lighting`. Before adding
  a pack, decide whether it is a look (scene_default) or a time of day.
- Pass 735's lesson made this visible: the render tools could not see a
  lighting preset until the mood reached the room's lights.

### 2026-12-17 · a tool must put the room where the game puts it (pass 735)

- `MoodCycler` found its lights from `get_tree().current_scene`. The game
  is a child of Main, so that worked there; the render tools add the game
  to the tree's root and it found none. From 2026-10-27 (pass 188, the day
  VnLineShot was written) every frame rendered on this machine had no mood
  lighting at all: suns on at night, night rigs
  on by day, no style pack's key. The rooms were tuned and judged in that
  state. It collects from its own locale root now.
- How it showed: a night frame where a far picture was lit at 0.78 on
  screen. `ART_EXPO_DEBUG` named the light (the porch's sun, 0.95, at
  10:50 PM); a three-line test scene that loaded the same room under the
  current scene and applied `night` turned it off. Same code, different
  parent: print what the system HOLDS (its light lists were empty), not
  only what it was told.
- A scene-wide lookup (`current_scene`, an absolute path, a group over the
  whole tree) in a script that lives inside a locale is a trap: the locale
  is a room in someone else's tree. Scope to the locale root.
- When a tool exists to show what the game shows, check one thing the
  game does at runtime in it (a mood, a strip, a style pack) before
  trusting a run of frames. A gate for this one is draft work.
- A set with one rig has one time of day. A mood grades the picture and
  switches tagged lights; it does not make a day street a night street
  (Main under `[mood:night]` was a blue-tinted noon). A night needs a
  view with its own env, the day lights stripped or daylight-tagged, and
  something lit that the text names.

### 2026-12-17 · a light with shadows is added ON THE SCREEN (pass 734)

- The game's renderer (gl_compatibility) sums ambient, emission and every
  UNSHADOWED light in linear light, encodes the sum, and then draws each
  light that casts shadows as a pass of its own, encoded on its own and
  added on top. Measured on a 0.5 grey quad: ambient 0.3 alone reads 0.42
  on screen, a shadowed sun alone 0.49, both 0.91; with the sun's shadows
  off, 0.63. Turning the room's glow and colour adjustment on or off does
  not change it.
- What it means for a rig: a shadowed key counts for more than its energy
  on anything bright. A mid-tone flat stays in range (seven rooms A/B'd
  with shadows on and off: mean brightness within 0.05, nothing over 0.9),
  which is why the rooms never showed it. A white page, a sign face, a
  pale wall in a sunbeam goes to white. Before raising a shadowed light's
  energy, or adding a second shadowed light over the same surface, read a
  bright surface under both: their screen values ADD.
- A light's colour and the ambient colour are sRGB and are made linear
  before the sum. Ambient (0.42, 0.39, 0.33) at energy 0.44 is 0.065 of
  light, not 0.18. A model that takes the colour's number as it is written
  over-counts every tinted light.
- `ArtExposure.gd` carries the model (`_shown`): use it, do not re-derive
  it. `ART_EXPO_DEBUG=<part of a picture's name>` prints each light's share
  at that picture and which lights are passes of their own.
- The way it was found: the picture's exposure would not reconcile on an
  exterior, so one quad in the real room was read with one term removed at
  a time (glow, adjustment, fog, emission, every light but the sun, the
  sun, the ambient). Sun alone 0.60, ambient alone 0.24, both 0.84: the
  parts added up on the screen, not in light. Remove terms one at a time
  IN THE ROOM when a clean test scene agrees with the model and the room
  does not — the clean scene had no shadowed light in it.
- A probe that reads "burnt" reads white pixels, not light. Two of this
  pass's burns were a white stand-in bar in front of a sign and a header
  board across the top of a row of covers. Look at the frame before
  changing an exposure.

### 2026-12-18 · a picture is exposed for its own light (the washed-out looks)

- The user: "lighting is a mess, especially on 'look' washed out imagery."
  Measured first: of 492 frames rendered WITHOUT the generated pictures one
  was burnt over 5 %; of the Missing Link's look frames WITH pictures, 7 of
  10. The rooms' lighting was not the mess — the pictures were. A box
  stand-in is a mid-tone flat; a PAGE is 0.9 white, lit like a wall, with
  0.22 of its own light on top, in a room on a linear tonemapper where
  anything past 1.0 is white and past 0.95 blooms.
- `scripts/vn/ArtExposure.gd` (a child of the room, added by HeroArt): a
  few times a second it sums the light at each picture — ambient and every
  Light3D by the renderer's own falloff, live, so a mood's lighting preset
  is followed — and scales the picture's lit share so its bright end (the
  90th percentile of its image) lands at 0.80 linear (0.91 on screen). A
  glowing picture (a screen, neon) is held just under white and gives up
  the room's light before its own.
- LINEAR, and say so in the code. The light sums are linear (checked in
  this renderer with a white quad: directional 0.5 → 0.50, omni 1.0 at 2 m
  of a 5 m range → 0.47, ambient 0.5 → 0.50); an image's values and a
  material's `albedo_color` are sRGB. Writing the lit share 0.30 as a
  plain colour applied 0.07: the first render came out a third too dark
  and the numbers would not reconcile until `--raw` (the room's post off)
  proved the post-process was not the difference.
- `tools/VnArtLookProbe` is the measure: the camera square in front of
  each picture, as a look does, and the burnt share of the picture's own
  pixels. `ART_EXPO_OFF=1` renders the before. Run it after any change to
  a room's lights where pictures hang, or to HeroArt's material.
- Not traced: shadows. The sum is an upper bound, so a picture in shade
  is exposed a touch under, never over.
- THE WHITE VEIL was under it. `StandardMaterial3D`'s emission operator
  defaults to ADD: emission = (emission colour + emission texture) x
  energy. HeroArt set the colour white "so the texture shows", which added
  flat white to every picture: grey blacks at 0.22, a white card at a
  screen's 0.9. Three screens stayed 97-100 % burnt after the exposure
  fix and the numbers would not fit any light sum; a grey quad with no
  lights at all read 0.089 linear instead of 0.047. An emissive PICTURE is
  MULTIPLY. And the renderer converts colour x energy from sRGB AFTER
  multiplying, so an energy of 0.9 arrives as 0.80: write
  `HeroArt.own_light_energy(factor)`.
- When a measurement will not reconcile with the model, build the smallest
  scene that isolates one term (one quad, one light, no post) and read the
  pixel. Three such scenes settled this pass: the light sums, the sRGB
  albedo, the emission operator.

### 2026-12-17 · a dark thing at night needs the street's light brought to it (pass 720)

- Club #'s facade is black and the first frame square on to it at night was a
  field of darkness with the door lamp as one dot: a 0.9-energy practical 5 m
  in range cannot draw a wall whose albedo is 0.12. The fix is not ambient
  (the far side of the street was already bright) but a WASH tied to a fixture
  the street has: the nearest streetlight's sodium colour, placed between it
  and the door, tagged to the one view, no shadow, short range (perf: a tagged
  light is live in every view's count).
- "Unlit" is a part, not a light setting: the sign's tubes are vertex-coloured
  pink in every view. The view that needs them dead strips the lit parts and
  shows grey twins tagged to it.
- (pass 724) A night frame that looks INTO a lit room through glass from
  outside renders black here: the truck's dome light never showed through the
  windshield, and a conversation played on a dark fender. At night put the
  frame on the lit side of the glass.

### 2026-12-16 · a night mood on a day view is still a day room (passes 708, 714)

`[mood:night]` grades the picture; it does not turn off the sun, light a lamp
or change the sky in the window. Sam's bedroom played four night chapters in
the day rig (lamps and sun on, a bright window) and read as an odd-coloured
afternoon. A room needs a night VIEW: the sun and overheads stripped, a night
`env`, the practicals the line names left on (`sam_bedroom_night`: her lamps;
`sam_bedroom_asleep`: nothing). To find them: list every `[mood:night]` /
`candlelight_low` cue whose view has no `env` and no night word in its name,
then judge by render — most hits are rooms that are dark by design.
(pass 717) The same holds inside a scene: "He turns off the lamp. / The room is
dark." needs the lamp-off view cued ON that line (`[view:<room>_late|_dark]`),
or the next five lines play lit. Scan for lights-out lines with no `[view:]`
on them or just after. And a dark view must still read: Ben's at ambient 0.34
rendered its lamp insert and the cat black; 0.80 with a cool ambient is dark
and legible.

### 2026-12-11 · a view's own lights are live in every other view's perf count (pass 701)

The Kwik Stop's first exterior view (`kwik_stop_lot_night`) brought its own
rig, tagged to the view: two canopy downlights, a sodium lot lamp, and an
omni outside the glass for "the store's glow". In the game the tags strip
them from every other view, but `perf_gate` (tools/PerfProbe.gd) loads the
set with EVERY tagged node live, from the player camera inside the store.
The lot lamp's omni shadow drew every caster six times, and the glow omni
reached 9 m into the aisles' hundreds of parts: 884 → 6,005 draw calls (cap
2,000). Without the shadow and the glow omni, and with the canopy omnis'
range at 7.5 m, it fell to 920. For a view-tagged light: no omni shadow
unless the frame needs that shadow; keep the range to the area the view
shows; and let a lit interior seen through glass glow with its own tubes
rather than adding a "spill" light. Run `perf_gate.py <room>` after adding
lights, before the full suite.

### 2026-12-08 · a night twin made from a day view inherits the day's light groups (pass 635)

`view_twin.py` copies a view into every VIEW_GROUPS group the source belongs
to, light groups included. Twinning `lena_apartment_bedroom_tem` (Monday at
six) into a night view put the twin in `la_day`, whose only members are
lights: the sun and the bedroom window's daylight practical. With the
chapter's `candlelight_low` mood carried over (pass 611), "She lay in the
dark" rendered warm and bright. When the twin changes the time of day:
(1) take it out of the source's light groups; (2) give it the night rig
of the view that already is that room at night, by turning that light's tag
into a group both share (`lb_night`); (3) put the time's `[mood:]` on the
cut line, because a mood set earlier in the chapter carries into the new view.
`rig_twin_audit` then asks for a directional when the day twin has one. A
dim moon through the window is the honest answer.

### 2026-12-07 · weather is a time of day too (pass 607)

**What happened.** A 6:45 PM June dinner is daylight by the clock, so the
chapter sat in the kitchen's day group — but the text has "the window ...
dark and full of rain". The sun came through the panes for ninety lines.

**The rules.**
- Read the chapter for what the WINDOW shows ("dark", "rain", "the lamp
  was lit against the rain-darkened light"), not only the hour. A storm
  evening takes the night recipe with a storm-dusk sky (top ~0.10, horizon
  ~0.22) instead of a black one.
- In a room with windows, every directional also lights the ground
  outside them. A night or storm state strips ALL of them and lets the
  practicals (pendants, hood, under-cabinet) carry the room; ambient
  0.30-0.35, cool.

### 2026-12-07 · a mood cannot dim a sun that is not tagged, and it never changes the sky (pass 593)

**What happened.** El Rancho's two chapters are at 4 AM and 10 PM and both
were cued `mood:night`. The set rendered at noon: its three directionals
had no `metadata/daylight`, and its sky is the scene's own.

**The rules.**
- A set that is ever used at night: every directional sun carries
  `metadata/daylight = true` (MoodCycler scales it by `DAYLIGHT_BY_MOOD`;
  0 under night moods), and a lot or moon light may carry
  `metadata/nightlight`.
- The SKY and the ambient are the preset's: a night use needs `"env"` on
  the preset (or a night twin). Check the cut windows of an interior too.
- A DIRECTIONAL has no walls. An "overhead fill" authored as a
  DirectionalLight3D lights the yard past the window exactly as it lights
  the room: at night the window went pale with it (the Henderson kitchen,
  pass 595). A night preset strips every directional and carries the room
  on omnis at its fixtures.
- For each locale, list the clock times its chapters state ("at
  four-oh-six AM") and compare with the frame. A render batch is how this
  one was found; three batches in a row showed it before it was read as a
  finding rather than as the set's look.

### 2026-12-06 · a rig's weather is a claim; and a mood cannot recolour a room (pass 577)

**What happened.** Lena's apartment had one day rig for seven views: a
golden key, a violet back, an orange glow at the kitchen window — a sunny
morning. Every day scene in that apartment that names the weather names
rain ("gray with the rain-light, the same gray it had been every morning of
the last week"), and none names the sun. The first fix tried was a style
pack (`[mood:]` with the storm-front lighting): four packs rendered almost
alike, because the room's colour came from its own tagged rig and the
kitchen-window practical, which a mood's lighting preset barely moves.

**The rules.**
- Before keeping (or authoring) a daylight key, collect every line in the
  view's scenes that names the weather or the light — rain, sun, gray,
  fog, "the light through the window" — and light THAT. A golden key is a
  claim that the sun is out. `godot/tools/audit/weather_light_scan.py`
  (a report: rain-named segments against their view's key colour) lists
  the candidates.
- Rain-light is not a dim golden hour: a cool, soft key (about 0.78, 0.84,
  0.92) at lower energy, neutral fill and back, a gray-blue glow at the
  windows, an overcast `env` on the preset (gray sky, cool ambient) — and
  the room's lamps left warm. The warm pools in cool light are what make
  the room read as lived-in on a wet morning.
- To change what colour a room IS, change the rig and the preset's `env`.
  A `[mood:]` changes the post (and, through a style pack, the generic
  sun), not a set's own tagged lights.

### 2026-11-30 · light the faces the camera sees, and light the line's light (passes 486-487)

**What happened.** Three sets were lit for something other than the
line. The Montreal flat was a snowy winter room under "a shaft of
late-morning Montreal sunlight". The Graustark wall on the Star's night
had the moon's light and no moon in the sky. The New Auburn courtroom
gallery read black under a bright ceiling. West-window suns added in
pass 487 lit the pew tops and the floor between the rows. The gallery
camera looks up the aisle, though, and sees the pews' BACKS, which face
away from both the windows and the pendants.

**The rules.**
- When a line names a light (a shaft, a moon, a square of yellow, the
  way the light hits a drainpipe), the light is a fixture of the set:
  a shadowed spot through the window, so the frame cuts it; a patch on
  the named thing; the moon itself as a disc, lit from in front. A
  distant sky object needs a small omni just in front of it, or it
  shows its dark side.
- Check which faces the lens sees before adding light. A side light
  never reaches faces turned toward the camera. Light those with a
  bounce behind the lens (the back wall's plaster) or cut to a reverse
  frame that sees the lit side.
- A daylight-tagged light (metadata/daylight) follows the mood's time of
  day (MoodCycler DAYLIGHT_BY_MOOD), so a sun through a window goes down
  with a night mood.

### 2026-11-15 · a copied view carries the rig of the view it was copied from (pass 399)

**What happened.** Pass 397 made `finn_apartment_stick` and
`finn_apartment_night_stick` — the same cameras as `finn_apartment` and
`finn_apartment_night`, with ch18's stick on the table. The room's lights
were named for the originals (`Key__finn_apartment`,
`Moon_Window__finn_apartment_night`), and Background3D strips a tagged
light from every view it does not name: the copies ran with no key, fill,
back or moon. The same had happened in pass 168 to two Chau house views,
which kept no light at all.

**The rule.** A light tag names the HOUR, not the view: when a view is
copied to carry chapter state, put the copy in the rig's tag — a
VIEW_GROUPS group (`fa_base`, `fa_day`, `fa_night`, `chau_day`) is the
tidy way. `tools/audit/rig_twin_audit.py` (in the suite) fails a view that
keeps no light while a sibling does, or no directional while its twin
(same camera origin) keeps a tagged one.

### 2026-11-10 · read a set in the mood its lines PLAY in (Board Lords, pass 329)

- **What happened.** Board Lords had been through four drafts of props and
  wear and nobody had looked at a `day_bright` line in it: the ambient was a
  saturated purple at 0.75 under purple fog, two of three ceiling tubes had
  no light, and a shop on Main at ten in the morning played as dusk.
- **Rules.**
  1. Render a set with `VnLineShot` on real lines (their own `[mood:]`),
     not only with `TripPaintTest` — the palette a set was authored in is
     not the mood its scenes ask for.
  2. A set's colour identity lives in its Back light and post tint. The
     AMBIENT is the time of day: keep it near neutral and bright enough
     that a "bright" mood is bright.
  3. One light per visible fixture, AT the fixture (`orphan_practical_audit`
     checks names, not that a fixture has a light at all — count them).
  4. A window or glass door onto daylight gets a daylight spot through it.
  5. "Glass" laid on a solid slab shows the slab. A glazed door is a frame
     with alpha panes and something modelled beyond it.

### 2026-11-09 · a ceiling fixture belongs to the ceiling's grid (pass 316)

- **What happened:** the user: "the lights on the roof need to be arranged
  properly with the tiles on the roof, not haphazard." 151 fixtures in 38
  sets were placed by eye — at ±2.4 m on a 1 m grid, one row on a grid line,
  pendants over tables wherever the tables stood — so troffers straddled the
  T-bars and canopies sat on them.
- **Rule:** a fixture hung from a tiled ceiling sits centred in a tile, or
  (longer than a tile) centred on the bar between the tiles it spans; a row of
  fixtures is spaced in whole tiles. Place lights from the grid, not the
  furniture — or lay the grid from the lights (the Daily Grind's tin moved,
  the tables did not). The helpers snap automatically under a make_ceiling
  grid; a hand-placed fixture uses the grid's own numbers. Move the
  `<Fixture>_Practical` with it (practical_follow.py).
- **One layout, every reader.** The Kwik Stop's tubes moved and their glow
  strips stayed: build_diffuser_strips kept its own copy of the rows
  ([2.5, 5.0, 7.5], i * 2.4), so six strips hung beside their fixtures and
  support_audit caught them floating. A fixture's layout is ONE module
  constant (FLUOR_ROWS_Y, FLUOR_X_PITCH) read by the fixture, its glow, its
  practical; before moving a fixture, grep the builder for its old numbers.
  The two smoke detectors had hung 2 cm under the tile all along, held up by
  the bar / the tube they happened to touch — flush now.
- **Gate:** ceiling_grid_audit.py (position), support_audit (a part left behind).

### 2026-11-04 · an insert at night is lit for the frame, not for the wide

**Context:** the vols 5–7 insert survey (pass 291). The Hendersons' porch
is a one-lit-window night: a kitchen window at 2.2, a porch lamp at 1.2,
one street lamp at 1.0. The wide read. Every insert at the curb rendered
BLACK: the driveway from the sedan's door, Ben's truck from its wheel, the
DJ booth under a 0.8 laptop glow.
- **The night post stack eats most of a practical.** A street lamp that
  reads in the wide at 1.0 needs 8 before a truck 6 m under it has a
  colour; the booth's console lamp needed 5 at 60 cm. Raise the practical
  that would really light the subject (the street lamp, the desk lamp),
  not a fill, and re-render the WIDE afterwards: the window must still be
  the centre.
- **A dark object fills a dark frame.** An insert 50 cm from an unlit car
  door is a black rectangle whatever the lamp does; step the lens back to
  where the lamp's pool and the sky's edge are in the frame too.
- **Build the lamp the practical hangs on** (`DJ_Lamp_Head` over the
  booth): a light with no fixture is the orphan the audit hunts and the
  viewer's eye cannot place.

### 2026-10-30 · a shadowed SpotLight lit nothing under the compatibility renderer

**Context:** Club Sharp's cage (pass 238). A stage spot 5.8 m over the cage
(`shadow_enabled = true`, energy 7, range 8) left the cage and its tiles
black. Stripping the floor-show omnis, in case it was the 8-lights-per-object
cap, changed nothing.
- **The working fix was `shadow_enabled = false` with a much higher energy
  (34, range 12).** The spot then poured a pool on the floor and lit the
  bars. In this project (`gl_compatibility`), test a new spot WITHOUT
  shadow first, then raise its energy: a 5–6 m throw needs 25–40, not the
  1–4 an omni wants. The foxhole and airport spots that work are short
  throws, unshadowed or low.
- **A spot from straight above lights tops, not faces.** Add a low warm
  omni on the camera's side as the floor's bounce (`Stage_Bounce`), or the
  bars are silhouettes in their own pool.
- **A shadowed omni costs six passes.** The Chau billiard lamp drew 1758
  calls shadowed and 152 without. Leave practical omnis unshadowed unless
  the shadow is the shot.

### 2026-10-23 · a night preset with no env is a black frame, however many practicals it has

**Context:** The sweep's sw161 tier (pass 161). The farmhouse's two nights,
the lighthouse gate and base, the sea cave at low tide all rendered
near-black on the sheet — and each of them had its practicals (a lamp, a TV
glow, flashlights, a beacon at 4.0).

**What happened:** The scene envs carry ambient 0.14–0.16 and a fog colour
of 0.06, and the night presets had no `"env"` of their own. Practicals
light their own pool and nothing else; the post stack then darkens the
rest. A sky slab of (0.03, 0.04, 0.06) behind it all read as a hole.

**Rule:** every night preset carries an `"env"` — ambient 0.30–0.50 in the
night's colour, a fog colour a step above the scene's, and for an exterior
the sky keys (`sky_top` / `sky_horizon`) so the roofline silhouettes; the
sky is drawn by the env, never by a slab. Judge a night on the sheet, not
on its light count: the pass-160 club street had four sodium lamps and
rendered black for the same reason.


### 2026-10-19 · on a big region set, a shadowed spot is the most expensive light there is

**Context:** Joanna's chalked wall in Graustark (vol 5 contact sheet). A
flashlight lying on her block, aimed at the verses, with shadows on so the
cat would throw a shadow on the wall.

**What happened:** `perf_gate graustark` went from 1,254 draw calls to
**14,316** (cap 2,000). Turning that one light's shadow off brought it back
to 1,254 exactly. The shadowed directional sun (pass 127) had cost ~1,700;
the spot cost ~13,000 — PerfProbe loads every preset's lights at once, and
a spot's shadow pass draws the region's casters again.

**Rule:** on Graustark-scale sets (a ~1 km region in one scene) every light
is unshadowed; a shadow the frame needs is geometry (a dark decal on the
wall or floor), not a shadow map. Run `perf_gate` the moment a light gets
`shadow_enabled = true`.

**Also:** a practical can be MADE: the flashlight already sat on the
block in the prose ("by the failing light of the flashlight"); turning
the prop to aim at the subject gave the frame its key with a visible source.

### 2026-10-13 · read a light's direction back before trusting its comment

- **The portrait rig's fill and rim were never where their comments
  said.** Portrait3D.tscn's "FILL · warm tungsten from camera-right low"
  shone from below and BEHIND the figure; the "BACK RIM" from below. A
  Transform3D in a .tscn is written row by row; nobody had read the basis
  back. Faces had one light for months, and every "lighting looks bad"
  pass tuned colours and energies on lights that never reached a face.
  Probe it: `str_to_var("Transform3D(...)").basis.z` is where a
  DirectionalLight3D shines FROM. Better: place lights in code from
  (yaw, elev) of where they stand (`Portrait3D._light_basis`), so the
  number says what it does.
- **Portrait rig for painted (Meshy) faces:** short key on the far side
  of the nose, ~20° up (low enough to reach the eyes — 45° up makes
  sockets); fill BESIDE THE LENS a touch under the eye line at ~0.4 of the
  key (it opens the sockets and lip crease the texture paints dark); rim
  behind-above on the camera side. Deep skin needs more key and fill and
  a little specular sheen, or the planes of the face go to mud at night.


### 2026-10-12 · a preset without `env` inherits the scene's sky — a day area needs its own

- **The porch rendered under the night sky for four day chapters.**
  `cabin_porch` had a camera and suffixed lights (`Porch_Sun__cabin_porch`)
  but no `env`, so the cabin .tscn's night WorldEnvironment applied and
  the daylight-tagged sun shone under a black sky. A day preset is
  camera + `env` + `style_pack` + ITS OWN NODES: `find_shot_marker` tries
  `<name>__<preset>` then the plain name, and `_strip_other_preset_lights`
  keeps only the preset's suffix and the unsuffixed — so a new preset on a
  shared scene needs every suffixed node of its area cloned with its own
  suffix (22 for the porch: markers, named closeups, sun, sky fill, window
  spills), or its closeups fall to the interior's plain pair and its sun
  is stripped. Clone by regex over the .tscn; never retype them.
- **Read the chapters' mood tags before choosing a preset's hour.**
  Twelve porch chapters: eight dusk / candlelight / night, four day, one
  dawn. The night env stays the default; the day chapters route to the
  day preset; dawn is its own (draft N+1).

### 2026-10-11 · a night twin for a set that already has per-preset areas

- **A `__preset` suffix is exact, for lights AND markers.** The cab
  scene served four day presets (cab / rear / side / altima) off one
  unsuffixed Sun + Sky_Fill. Adding `vehicle_cab_night` meant the sun
  could no longer be unsuffixed (it would light the night), and a
  light can carry only one suffix — so the pair is written four times,
  once per day preset. Cheap; do it rather than invent a multi-suffix.
- **Markers do not inherit either.** The Altima's closeups/inserts are
  `shot_*__vehicle_cab_altima`; `find_shot_marker` tries
  `<name>__<loaded preset>` then the PLAIN name, so
  `vehicle_cab_altima_night` would have cut to the pickup's plain
  closeups (11 m away — inside wrong_room's 12 m, so no audit catches
  it). The night twin gets its own copies of the area's markers.
  Audit allow-lists keyed on the full marker name
  (`vantage DELIBERATE_MARKERS`, `marker_aim KNOWN_UNRESOLVED`) need
  the twin's entry too.
- **A night room's practicals are sized for the day.** Lena's floor lamp
  (1.4 at 3.2 m) lit a sofa, not a room, once the three daylight
  directionals were gone: the night render was black past the lamp.
  Pair every night preset with one wide, dim omni at the main
  practical (0.7 at 7.5 m here) and check the render before the suite.

### 2026-10-10 · a .tscn Transform3D lists basis ROWS: write a light's rotation that way

- A helper that built a directional light from yaw and pitch wrote the
  rotation matrix's COLUMNS into `Transform3D(...)`. Godot serializes
  basis ROWS (`basis.rows[i][j]`), so every light came in transposed:
  the inverse rotation.
- It still aimed down (the down component often survives transposition),
  so it looked plausible. But it came from the wrong side: Erica
  Campbell's sun through her NW glass arrived from the NE. Five scenes
  carried it until `light_direction_audit` caught one whose transposed
  ray pointed up.
- The rule:
  - Write `Transform3D(r00, r01, r02, r10, r11, r12, r20, r21, r22, ox,
    oy, oz)` from rows.
  - The light travels along `-basis.z`, where `basis.z` is column 2:
    `(r02, r12, r22)`.
  - After authoring, print that travel vector and check it against the
    windows the light is meant to come through.

### 2026-10-09 · one set, two times of day: per-preset env + per-preset rigs

- Faust's studio serves a 4 am preset (`faust_bedroom`, night and
  dream_blur scenes) and a painting-morning preset
  (`faust_apartment_day`, day_bright). Moods only change the post-process
  look, so the morning window showed the set's night sky and the room had
  the moonlit rig.
- A preset may now carry `"env": {sky_top, sky_horizon, ground_horizon,
  ground_bottom, ambient_color, ambient_energy, fog_color}`.
  `Background3D._apply_preset_env` applies it to a COPY of the set's
  Environment and its ProceduralSkyMaterial, so the other presets keep
  the authored sky.
- Each time of day gets its own lights through the `__<preset>` suffix:
  - The night rig is `__faust_bedroom`: the nightstand lamp, the moon
    spill, a sodium street lamp two floors down lighting the ceiling, and
    the blue key.
  - The morning is `__faust_apartment_day`: the sun through the E window
    (shadowed, `metadata/daylight`), a shadowless skylight fill, and a
    floor bounce.
  - Lights with no suffix (the bathroom vanity, the warm fill) serve both.
- A practical with a shadowed omni must sit OUT from the fixture's
  housing. The vanity light 20 cm in front of the mirror cabinet threw
  the cabinet's shadow down the whole wall below it. 50 cm out, it lights
  the basin and spills a wedge through the bathroom door.
- `orphan_practical_audit` strips a `__preset` suffix before it reads a
  `_Practical` stem.
- (2026-10-10) Used again in the other direction: a NIGHT-only set gained
  a day area. `caldwell_porch_night` grew a side lawn for ch23's 3:45 PM
  party. Its four unsuffixed night lights became `__caldwell_porch_night`
  (unsuffixed lights serve EVERY preset, so the day would have had the
  porch lamp and the blue night key on). The new `caldwell_yard_afternoon`
  brings a suffixed sun and an `env` override. Before you add a second
  time of day to a set, suffix its existing rig first.

### 2026-10-08 · an OUTSIDE area of a shared set gets its own sun, and the sun follows the mood

- The cabin's porch (`cabin_porch` preset, on cabin_interior.tscn) was lit
  by the room's rig: a cool 0.45 key with no shadow. It read as dusk under
  every look. Two mechanisms now:
  - A Light3D named `<name>__<preset_id>` is dropped by Background3D for
    every other preset of the set, before it enters the tree, the way the
    `__preset` markers are. Only a suffix that names a real preset counts:
    `Prac_PorchScreen_W__2` is a numbered copy and stays.
  - A light carrying `metadata/daylight` stays out of the lighting-preset
    rig. MoodCycler scales it by the mood's time of day
    (`DAYLIGHT_BY_MOOD`: full by day, 0.35 at dusk, off under night and
    candlelight_low). `[mood:]` is a post-process look and never touched
    the lights, so a sun would otherwise shine through the porch's night
    scenes.
- One orthogonal shadow map (`directional_shadow_mode = 0`, 40 m) suits a
  small exterior set.


### 2026-09-24 · the rooms with no key

- **Fill + practicals is not a lighting rig.** Three rooms (equipment
  shed, centro stockroom, nightmare cell) had only a 0.06–0.14 fill and
  their practicals; every insert more than ~3 m from a practical
  rendered pure black. Each has a KEY now, modelled on the practical
  that motivates it (the bare bulb, the tube rows, the caged tube),
  steep, in the practical's colour, low energy — the room keeps its
  mood and the inserts read.
- **Judge light on true colour.** The white-albedo weeks made every
  exposure call meaningless; after VertexColorGuard the night beach at
  Moon_Key 0.4 was black again. Stay in the published bands.

### 2026-09-24 · keys that shone sideways, rims that shone up

- **An identity transform is a light pointing SIDEWAYS.** 22 key-named
  lights (hospital room, cabin, foxhole, pit stop, school field,
  the miller porch…) sat at `Transform3D(1,0,0, 0,1,0, 0,0,1, …)` —
  Godot's default pose, which shines along −Z, level with the floor.
  They lit walls edge-on and no floor, no table, no face from above.
  Now 45° down (the repo's standard key matrix), or 60° for overhead
  / pendant / bare-bulb keys.
- **39 BACK / rim lights shared one copied matrix aimed 45° UP.** The
  foundation table says BACK is "behind subject, down 25°". Mirrored
  (D·M·D with D = diag(1,−1,1): same heading, Y travel flipped).
- **FILL may travel up** — the table's FILL is "opposite side, low
  angle", a warm ground bounce — and is not judged.
- `light_direction_audit.py` gates it: key Y travel < −0.10, back ≤
  +0.05; the portrait rig's BackRim (vn/Portrait3D.tscn) is the one
  named exception — a look call across every character.
- **MoodCycler re-aims only the KEY, and only in moods that set
  `sun_pitch_deg`** (all downward). In every other mood the .tscn
  matrix is what renders. A scene with no light whose name ends in
  "Key" hands the sun rotation to its FIRST directional — even a fill.

### 2026-09-11 · 158 fixtures that gave no light, and the tool that lights them

- **The 2026-08-19 lesson had not held.** A repo count found 205
  fixtures standing in rooms and emitting nothing: bulbs in pendants,
  tubes in fluorescent frames, porch fixtures on twenty houses, the
  candles on the Mixing Glass booths, the Magician's dock lamps.
  `tools/audit/practical_author.py` authors the missing ones straight
  from the tables above — colour by source, `omni_range` ≈ 2× the
  fixture's height (clamped per source), energy in the published band,
  `shadow_enabled = false`, named `<Fixture>_Practical` so the .tscn
  stays grep-able to its geometry.
- **The budget is what the camera sees.** 8–10 per locale is the rule,
  so a room with twenty dark fixtures gets ten — the ones NEAREST A
  PRESET CAMERA, because the rule was always about what is in frame.
- **The emitter is not the housing.** `FluorFrame`, `Lamp_Canopy`,
  `Sconce_Back`, the shade and the cord are geometry around a light,
  not the light; matching them would put an omni inside an opaque box.
  Same for a fixture the fiction says is broken, burnt or unlit.
- **First pass: 158 practicals across 48 locales.** Deck read pending —
  the numbers are the playbook's, but only the screen can say whether
  the Kwik Stop's three tubes at 1.3 energy are one too many.

### 2026-08-19 · practicals ship WITH the fixture, not after

- The gauntlet-FP builds shipped a week of new fixtures (work
  light, door lamps, streetlight, candles, kitchen pass, flood)
  with zero practicals — every one got its Light3D in a follow-up
  pass. Cheaper rule going forward: **when a builder adds a
  fixture with a lit face (a _Head, _Lamp, _Glow, _Flame name),
  the same commit adds the practical** to the locale tscn. The
  aim-audit pattern applies: name the light Prac_<FixtureName> so
  the pair greps together.
- The warehouse taught the interior-dark rule: a "towering
  ceilings lost in shadow" look still needs two low-energy cool
  seams (clerestory spill) — unlit dark reads as VOID; lit dark
  reads as SHAPED dark.
- The flood-aimed-away pattern (louisiana strip mall): lighting
  the WRONG end of a set is a storytelling practical — the
  tracked unit stays dark because the flood points elsewhere,
  and the player reads intent in the aim.



### 2026-08-11 · park jog-path practicals (riverfront.tscn)

- **Three ParkLamp omnis added at the real Park_Lamp_0..2 heads**
  (blender (-52.5,18) (-47.5,30) (-44.5,24), head z 3.95 → godot
  (bx, 3.95, -by)). Warm lantern (1.0, 0.85, 0.58), energy 2.2,
  range 9 (3.8m posts × the 2x-height heuristic). The Hierophant
  §IV and the vol1 jog stage on this arc and had no practicals —
  the path read flat against the sodium lot glow behind it.
- Budget note: riverfront.tscn now carries 18 lights (3 foundation
  + 15 practicals) against the ~12 guideline — accepted because
  the scene serves five presets spread across dock/lot/park zones
  and each practical is at a fixture visible from at least one
  preset. If a future pass needs headroom, the bollards are the
  first candidates to consolidate.


### 2026-08-04 · rig pass x13 · practicals from the builder's coordinates

- **Lighting is the love that lands on pull.** Lights live in the
  .tscn, not the GLB — a lighting wave needs no Blender rebuild.
  When the user says the 3D backgrounds need work and the Deck
  can't rebuild yet, lighting is the highest-leverage lever.
- **Extract fixture positions from the build scripts; never place
  practicals by guesswork.** The geometry-audit stub records every
  make_box/make_cyl — regex the names (lamp/tube/window/sconce/
  neon) and the practical lands AT the visible fixture, converted
  blender→godot (x, z, -y). A light with no visible source is a
  fault; a light glued to its fixture sells the room.
- **Dedupe emitted practicals by ground distance (~1.5m), not by
  name.** WindowBay_0_Frame and WindowBar_0_V_0 are the same
  window; both matching the fixture regex doubled the spill until
  a distance pass caught it.
- **13 scenes were below the foundation (1 directional, 2
  practicals each): asylum_ward_c, ben_bedroom, christian_ice_co,
  coach_k_bedroom, daigles_roadhouse, ember_ash_office,
  frog_knows_best, graciela_bedroom, gym_weight_room,
  miller_garage, miller_office, mixing_glass, roberts_house.**
  All now carry KEY (salty_tome's hand-tuned D6 matrix) + FILL +
  BACK plus fixture practicals where the builders declare
  fixtures. audit_locale_lighting: 100 locales at full
  foundation, 0 candidates. Draft 2: per-scene mood color on the
  KEY (a bedroom at night is not an office at noon) — this pass
  used one house rig.



### 2026-09-18 · ORPHAN PRACTICALS — the class, gated

- **The two hand-finds were a class of forty-one.** `orphan_practical_
  audit.py` asks the builder about every named practical: is there a
  fixture standing where the light is? A first pass on the NAME alone
  flagged 76 of 289; restricting the claim to fixture words (lamp,
  bulb, pendant, chandelier, fluor, tube…) and accepting any fixture
  of any name within 1.5 m of the light — the name is how a fixture
  is found, not the question — left nine: lights with nothing under
  them. Spills and glows (`Practical_Overhead`, `JukeboxGlow`,
  `Forecourt`) are lighting decisions, not claims, and pass.
- **Four bedrooms shared one light.** diego, jesse, kai and sam all
  carried `Practical_DeskLamp` at blender (0.80, 1.70, 1.16) — the
  dorm-room template's desk, in rooms that each have their own lamp
  1.5–3 m away. Moved onto those lamps (and renamed for the geometry:
  `Bedside_Lamp_Shade_Practical`), with Natalie's floor lamp onto her
  scarf lamp and two fluorescents onto their tubes. Only the cafe had
  no fixture at all — two pendants built (`furniture.make_pendant`:
  canopy, cord, shade, bulb) with the bulbs where the lights were.
- **The nearby fixture must be of the light's own class.** The comics
  back office — "a single overhead with a pull chain" — kept two
  fluorescent practicals because the bulb hung within 1.5 m of them.
  The gate now matches families (tube vs point source); they were the
  last two of the class and are gone.
- **The rule, now a gate:** when a light is named for a fixture, the
  fixture must exist and be there; when a fixture is built, its light
  moves with it. `orphan_practical_audit` runs in the suite at zero.

### 2026-09-17 · the cabin's fluorescents — derived practicals outlive the builder they came from

- **The 08-02 derived practicals were right for the builder of that
  day and wrong for this one.** cabin_interior shipped two
  `Fluor*_Practical` omnis at 4000K because its builder THEN carried
  fluorescent tube fixtures; the builder was rebuilt from the prose
  a day later ("no electricity: kerosene and candlelight only") and
  the lights stayed. The room's own bed-alcove scene had the lamp
  and lantern authored on 09-11 while the main scene — 31
  placements — kept the tubes. A practical is a claim about a
  fixture; when the fixture goes, so must the light. Check
  `<Fixture>_Practical` names against the builder's object names in
  every rig pass.
- **Cool key over warm practicals, even indoors.** Key and Fill were
  both 2100K orange — the room was monochrome by construction. The
  Key is the window now (overcast 0.70, 0.76, 0.86 at 0.45), the Fill
  a warm bounce, and the three kerosene practicals (lamp 5 m, lantern
  2 m, the stove door's ember at 1.0, 0.45, 0.15) carry the warmth.
  The mood presets still lerp from these as scene_default.
- **The same class in Lena's apartment: `Practical_DeskLamp` at the
  dorm-era desk.** The builder was rebuilt from the prose on 08-03;
  the light stayed at blender (1.05, 1.70, 1.16), which is now air
  beside the window chair. Replaced by the three sources the room
  actually has: the floor lamp's bulb (tungsten 1.4), the fairy
  string as one warm wash mid-wall (0.9), and the laundromat's sodium
  through the sink window (1.0). Rule, now twice-earned: a practical
  is a claim about a fixture — grep the builder for the fixture before
  trusting the light.
- **`practical_author.py --dry cabin_interior` planned 0 — because it
  had already lit the lamp and the lantern on 09-11, at the FILE'S
  TAIL, below the markers.** The fluorescents were the visible lights;
  the kerosene ones were there all along, and the hand-authored copies
  duplicated them (caught the next day by the DUPLICATE check in
  `orphan_practical_audit`). Read the whole .tscn's light list, not
  the first screen of it, before authoring a practical.

### 2026-08-02 · practicals-from-build-scripts · the zero-practical four

The visual audit found four rooms with NO practicals at all despite
visible fixtures (cabin_interior, cosmic_comics_back_office,
pit_stop_interior each ship fluorescent tube fixtures in their
builders; kowalski_backyard has a kitchen window). Without the GLBs
on this machine, fixture positions were derived from the BUILD
SCRIPTS (blender (bx,by,bz) → godot (bx, bz, −by)) and the omnis
hung 0.2 m below each tube — the same read-the-builder method as the
camera-preset sweep. Fluorescents got the cool 4000K-ish tint
(0.86, 0.92, 0.88) at 1.1-1.2 energy; the kitchen window spills
2700K warm. Kowalski also gained its missing third directional
(Back_Rim, the standard cool-blue back). audit_locale_lighting now
reports 71 locales at the full foundation and none of the four in
the rig-pass list. VERIFY ON DECK: positions are derived, not
eyeballed against the GLB — if a tube moved since its builder was
last run, the light floats; re-run the builders if so.

### 2026-07-20 · lighting-coverage audit + the ambient/practical caveat

New tool `godot/tools/audit_locale_lighting.py` reports the three-
light foundation across all 94 locales: 70 carry >=3 directional
lights; 24 do not. It tiers the 24 into 10 intentionally LOW-KEY (a
darkroom's safelight, the nightmare cell, night porches, the god's-eye
diner with 29 practicals — leave the rig, verify practicals only) and
14 "normal" rig candidates.

- **BUT "directional < 3" is a proxy, not a verdict.** Reading the
  flagged rooms (e.g. ember_ash_office) shows many already have a
  CONSIDERED look via KEY directional + WorldEnvironment ambient +
  fill/back OmniLight practicals — a valid alternative to three
  directionals. Baking two more directional lights into those would
  over-light them.
- **So the audit is a MAP, not a fix-list.** The actual rig work per
  locale is eyes-on: energies, colours, and whether a room wants the
  textbook three-light or a mood-driven single-key look are calls you
  make looking at the render. Don't bulk-bake rigs blind — that ships
  a visual change you can't verify (same rule as the gauntlet camera
  vantages). Run the audit, then rig on-device.

### 2026-07-13 · stray practicals at +Z is a recurring bug — audit every rig

During the scene-standard sweep, FOUR hand-authored locale rigs
(`le_roulant_casino`, `roberts_kitchen`, `elicia_apartment`,
`simon_apartment`) shipped with practical OmniLights placed at
**positive godot Z** — i.e. OUTSIDE the room, which sits at NEGATIVE
godot Z after the Blender→godot -Y flip. The lights did nothing
visible (they hung in the void behind the wall), which is exactly why
the bug survived: a broken practical looks the same as a missing one
at a glance.

- **Root cause.** Author eyeballed a godot coord from a blender
  fixture position and forgot the `gz = -by` sign flip. `(x, y, +z)`
  should almost always have been `(x, y, -z)`.
- **Audit rule (do this on EVERY lighting-only pass).** Before
  editing, grep the .tscn for the Z component of every `Practical_*`
  / fixture OmniLight `transform`. If any practical has a positive Z
  while the room geometry lives at negative Z, it's outside the room
  — move it to the mirrored negative Z over the real fixture. A
  practical that "isn't doing anything" is usually mis-signed, not
  under-powered — check position before you crank energy.
- **Smell test.** Room walls at negative Z + a light at positive Z =
  bug, 95% of the time. The rare legitimate +Z light is a
  through-a-doorway spill from an adjacent space; those should be
  named to say so (e.g. `Hall_Spill`).

### 2026-07-13 · corrective +Z audit sweep across 20 flagged locales

Followed the audit rule above against the 20 locales a repo-wide scan
flagged for practicals at positive godot Z. Verified each light
against the actual build-script geometry before touching anything.
Two distinct mis-sign patterns turned up, plus a large set of
false positives.

- **The two bug shapes.** (1) *Raw-blender paste* — author dropped
  blender `(bx, by, bz)` straight into the godot transform slots, so
  the correct fix is the deterministic re-map `(x, y, z) → (x, z, -y)`
  (un-transpose y/z and negate the new z). Tell it apart by an
  implausible height in the y-slot (a depth value like 5.8, 7.0,
  13.2 sitting where a <ceiling height belongs). (2) *Sign-only* —
  y is already a valid height, only the z sign was forgotten; fix is
  just `z → -z` (natalie_apartment's floor + bedside lamps). Don't
  apply the full re-map to a sign-only bug — it would swap a good
  height out.
- **FIXED (10 locales, interior rooms at negative Z):** asylum_ward_c
  (CorridorFluor, CupolaBlue), bayou_lighthouse (LensTopGlow only —
  its lens sits high up, y/z transposed), christian_ice_co
  (FreezerCool interior; IceLetterGlow re-mapped but stays +Z since
  the "ICE" letters are an exterior parapet fixture at blender
  y=-1.4), daigles_roadhouse (SchlitzNeon, PoolLight),
  ember_ash_office + roberts_house (the copy-paste VotiveLight/
  FillBack chapel rig — placed over each room's REAL fixture: the
  desk at (-0.5,3.2) and the kitchen table at (2.5,2.2), NOT a blind
  coord copy), frog_knows_best (TankAqua interior; PorchGreen
  re-mapped but stays +Z — it's a screened porch south of the front
  wall), lacombe_service_garage (BayWorkLight interior; PoleSignNeon
  re-mapped, stays +Z as an exterior pole sign), mixing_glass
  (BarPendantHot, BoothCandleFill), natalie_apartment (sign-only).
- **VERIFIED-LEGIT, LEFT ALONE (10 locales).** The +Z was correct
  because the geometry itself lives at/through +Z: bungalow
  (Practical_Porch over the porch deck at blender y=-1.2), carnival_lot
  (origin-centered open lot ±9), harmony_commercial (outdoor district;
  CosmicComics/DAmbrosios interiors at z=+42/+52), hierophant_circuit
  (OUTDOOR multi-stop — the devotional church is at blender y=-7 i.e.
  godot z=+7, so mirroring the VotiveLight rig to -Z would strand it
  at the park bandstand; the copy-paste rig doesn't map cleanly onto
  this GLB, flagged for a human pass but a -Z "fix" would be wrong),
  kwik_stop (Practical_StreetlampSpill = named exterior spill),
  parish_cemetery (origin-centered), riverboat_interior (large boat
  spanning blender y ±12; ALL flagged lights verified against room
  centers in the southern +Z half — dining/T17/card/back/catering/
  lockers/helm), riverfront (documented outdoor dock ±Z), diner
  (origin-centered + east annex whose south rooms — bathroom,
  hostess, L-bend, annex hall, priv/west-formal dining — legitimately
  sit at +Z; every flagged light matched a real fixture).
- **Biggest takeaway.** The scan's +Z flag is a *lead*, not a verdict.
  Half the flagged locales were outdoor / origin-centered / multi-room
  sets where +Z is a real half of the world. Always resolve the light
  against the build script's actual fixture coords before moving it —
  a -Z "fix" on a correctly-placed exterior/southern light is worse
  than the original.

### 2026-06-14 · spinning up this playbook

The user's verdict on the prior single-spotlight setup: "this
camera spotlight is not professional. there's usually a whole
bunch of lights." They asked for "diffuse lights, strong lights,
back lights, gels and diffusers" — the language of a real DP, not
a programmer. Three lessons came out of the redesign:

- **Three-point lighting is non-negotiable.** Replaced the single
  Sun with KEY (cool moon) + FILL (warm bounce) + BACK (cyan rim).
  Ratio ≈ 4 : 1 : 2 for night. The picture got 80% of the way to
  "looks pro" from that alone.
- **Practicals tied to visible geometry sell the world.** Every
  visible lamp post / window / lantern in the build script now has
  a corresponding Light3D in the runtime scene at the same world
  coords (Blender → Godot remapped). The .tscn has explicit naming
  (Sodium_S, DockLamp_N, etc.) so you can grep one and find the
  other.
- **Economical, not crazy.** User: "don't go light crazy, economical
  but impactful." 14 lights for the riverfront — three direction-
  anchored + a handful of practicals at visible fixtures — beats
  thirty random omnis sprinkled around. Each light has a job; if
  you can delete one and not notice, it shouldn't have been there.

### 2026-06-14 · runtime time-of-day cycle requires directional/practical split

- **Lesson.** A scene's Light3Ds aren't all the same kind. The
  three-light foundation (key + fill + back) are
  `DirectionalLight3D` representing the sun/moon — they need to
  scale up *massively* for daytime (8-18× their night base).
  Practicals (sodium lamps, dock bollards, interior bulbs) are
  `OmniLight3D` / `SpotLight3D` representing visible fixtures —
  they need to scale to *zero* for noon and bump UP at night.
  Treating all lights with a single `energy_mult` produces
  "barely-less-dark midday" with daytime lamps still blazing.
- **Pattern.** Sort cached lights into two parallel arrays at
  collect time:
  ```
  if node is DirectionalLight3D: _directional_lights.append(node)
  elif node is Light3D:           _practical_lights.append(node)
  ```
  Then per-preset:
  - `dir_mult` ∈ [0.3 .. 18] · directional energy multiplier
  - `practical_mult` ∈ [0 .. 1.4] · practical energy multiplier
- **Sun rotation belongs on the KEY directional only.** Fill and
  back keep their cinematography rotation so the three-light
  geometry isn't disrupted. Match the key by `_Key` name suffix
  (vol5's is `Moon_Key`; HCE will likely use `Sun_Key`). Pitch
  reference points:
    high noon       -82°
    overcast        -55° / -65°
    golden hour     -12° to -8°  (yaw ±75° east/west)
    blue hour       -3°  (just below horizon)
    midnight moon   -28°
- **Ambient: absolute, never multiplied.** Don't scale ambient by
  the same factor you scale directionals — a night base of 0.50
  caps daytime ambient at ~1.0 even with a 2.0× multiplier. Per
  preset: `ambient_color` (Color) and `ambient_energy` (float,
  absolute; sentinel `< 0` means "keep the scene's cached base").
  Sky-blue daytime ambient hits 2.4 unencumbered.
- **Smooth cross-fade.** Lerp source → target preset over ~1.2 s
  with `smoothstep` ease. Lerp every animatable field (dir_mult,
  practical_mult, dir_tint, tint_mix, sun pitch/yaw, ambient
  color/energy, fog color, sky_top, sky_horizon, sky_energy).
  Never snap on a frame — the eye reads snaps as "broken."
- **Defer to mood-owned lights.** If a mood already drives lights
  (`lightshow_extreme` audio-pulses every Light3D), the lighting
  cycle must early-return when that mood is active. When the user
  exits that mood, re-apply the lighting selection so the
  visualizer doesn't strand the lights at their pumped-strobe
  state.

### 2026-06-17 · Per-arcana accent lights for the cathedral floor

- **The 22 gauntlet stations need accent lights paired by
  temperature (warm vs cool) to read as a tarot pattern.** Devil
  empty stool (cold drift) ↔ Sun sodium lamp (warm attractor);
  Star LED ring (cold cyan) ↔ Hierophant altar candles (warm
  amber); Moon pool (cold blue from below) ↔ Temperance still
  catch-jar (amber glint). Tower neon (pink + cyan together)
  reads as nightlife regardless of mood.

- **Lights MUST be at the visible fixture position.** Per the
  three-light foundation rule plus the practicals rule: every
  candle, every CRT, every neon strip, every pendant gets its
  own Light3D at the fixture position. The cathedral gauntlet
  floor now has ~10 station-specific accent lights on top of the
  3-light foundation + 3 pendants + 2 thresholds (river-window +
  bay-door spill) + workbench lamp + BBS phosphor + solder tip.
  That's ~22 light sources for a 24×18 m room. **Rule:** room
  area in m² ÷ 8 ≈ a healthy upper bound for total OmniLight3D
  count. The cathedral at 432 m² supports ~54; we're well under.

- **Light positions must move when rooms relocate.** When the
  bar moved from the diner's NE annex to a new north annex, the
  3 BarPendant lights stayed in the OLD location and now lit the
  formal-dining room from below. **Rule:** when a tscn-level
  scene restructure moves a room, search the tscn for that
  room's old position string and verify each light still points
  at the right space; rename + retune any orphans.

- **Cool-warm pairing of accent lights at opposite ends of a
  room creates depth.** The Devil (cold) and Sun (warm) are on
  opposite ends of the cathedral's south wall; the eye is drawn
  back and forth. Star (cold) ↔ Hierophant (warm) at the river-
  window create a similar push-pull on the west wall. **Rule:**
  in any room with ≥4 accent lights, alternate warm/cool around
  the perimeter; don't cluster temperatures.

### TEMPLATE for next session

```markdown
### YYYY-MM-DD · <session focus>

- **<headline lesson>.** <one-sentence summary of what went wrong /
  what we learned, plus the rule that came out of it>.
- ...
```
